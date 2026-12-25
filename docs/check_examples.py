"""Compare the tables and code blocks of the pages with the source files.

Standard library only: the package is read as text, never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "ovos_media_provider_youtube"
SOURCE = (PACKAGE / "__init__.py").read_text(encoding="utf-8")
TREE = ast.parse(SOURCE)
PYPROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK",
           "kab", "hi-IN", "bn-IN", "mwr"]
# the closest file of a language that has none
FALLBACK = {"pt-BR": "pt-PT", "es-CO": "es-ES", "kab": "en-US", "hi-IN": "en-US",
            "bn-IN": "en-US", "mwr": "en-US"}
# read by ovos-plugin-manager, not by this package
LOADER_KEYS = {"enabled"}
NOT_RUN = {
    "README.md install command": "needs a package index",
    "README.md python example": "needs YouTube",
}

errors = []
compared = []


def check(label, got, want):
    compared.append(label)
    if got != want:
        errors.append(f"{label}: pages give {got!r}, source gives {want!r}")


def text(page):
    return (ROOT / page).read_text(encoding="utf-8")


def blocks(page, language):
    return re.findall(rf"^```{language}\n(.*?)^```", text(page), re.S | re.M)


def rows(page, header):
    """The cells of each body row of the table whose first header cells are ``header``."""
    lines = text(page).splitlines()
    for i, line in enumerate(lines):
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and cells[:len(header)] == header:
            body = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                body.append([c.strip() for c in row.strip("|").split("|")])
            return body
    errors.append(f"{page}: no table with the header {header}")
    return []


def node(kind, name):
    return next(n for n in ast.walk(TREE) if isinstance(n, kind) and n.name == name)


# configuration keys and defaults
keys = {
    call.args[0].value: call.args[1].value
    for call in ast.walk(TREE)
    if isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute)
    and call.func.attr == "get" and ast.unparse(call.func.value) == "self.config"
}
for page in ("README.md", "docs/configuration.md"):
    table = {r[0].strip("`"): r[1].strip("`") for r in rows(page, ["Key", "Default"])}
    check(f"{page} keys", sorted(set(table) - LOADER_KEYS), sorted(keys))
    for key, default in keys.items():
        check(f"{page} default of {key}", table.get(key), json.dumps(default))

# entry point name in the mycroft.conf blocks
entry_points = PYPROJECT["project"]["entry-points"]["opm.media.provider"]
for page in PAGES:
    name = str(page.relative_to(ROOT))
    for number, block in enumerate(blocks(name, "json"), 1):
        providers = json.loads(block)["intents"]["ovos-ocp-pipeline-plugin"]["media_providers"]
        check(f"{name} json {number} provider", list(providers), list(entry_points))
        for settings in providers.values():
            check(f"{name} json {number} unknown keys",
                  sorted(set(settings) - set(keys) - LOADER_KEYS), [])
            if name == "README.md":
                check(f"{name} json {number} values", settings, keys)

# words of each language
words = {}
for path in sorted(PACKAGE.glob("locale/*/youtube.voc")):
    lines = path.read_text(encoding="utf-8").splitlines()
    match = re.fullmatch(r"\((.+)\) \(youtube\|you tube\)", lines[0])
    words[path.parent.name] = ", ".join(match.group(1).split("|"))
    check(f"{path.parent.name} other lines", lines[1:], ["youtube"])
table = rows("docs/search.md", ["Language", "File used", "Words before the name"])
tags = [r[0].removesuffix(" (no file)") for r in table]
check("language order", tags, LEADERS + sorted(set(words) - set(LEADERS)))
for tag, row in zip(tags, table):
    used = tag if tag in words else FALLBACK.get(tag)
    check(f"language {tag} file", row[1], used)
    check(f"language {tag} words", row[2], words.get(used))

# search texts: the rows that a test or the docstring of _queries states
spoken = ast.parse(text("test/test_spoken_requests.py"))
function = next(n for n in spoken.body if isinstance(n, ast.FunctionDef)
                and n.name == "test_the_name_of_the_service_is_not_searched")
asserted = {title: query for lang, title, query in
            ast.literal_eval(function.decorator_list[0].args[1]) if lang == "en-US"}
docstring = " ".join(ast.get_docstring(node(ast.FunctionDef, "_queries")).split())
for request, texts in rows("docs/search.md", ["Request", "Search texts"]):
    request = request.strip("`")
    found = re.findall(r"`([^`]*)`", texts)
    if request in asserted:
        check(f"search text of {request!r}", found,
              [asserted[request]] if asserted[request] else [])
    else:
        check(f"search texts of {request!r} in the docstring",
              f'"{request}" gives itself and "{found[-1]}"' in docstring, True)

# score constants
score = ast.unparse(node(ast.FunctionDef, "_confidence"))
search = node(ast.FunctionDef, "search")
constants = [
    1 / int(re.search(r"position / (\d+)", score).group(1)),
    1 / int(re.search(r"- i / (\d+)", ast.unparse(search)).group(1)),
    float(re.search(r"min\(([\d.]+), score\)", score).group(1)),
    float(re.search(r"score \+= ([\d.]+)", score).group(1)),
]
check("score table", [float(r[1].strip("`")) for r in rows("docs/search.md", ["Rule", "Value"])],
      constants)

# signature of search()
documented = ast.parse(f"def {blocks('docs/python.md', 'python')[0].strip()}: pass").body[0]


def signature(function):
    args = function.args
    names = [a.arg for a in args.args if a.arg != "self"]
    return (names, [ast.literal_eval(d) for d in args.defaults],
            [a.arg for a in args.kwonlyargs], [ast.literal_eval(d) for d in args.kw_defaults])


check("search() signature", signature(documented), signature(search))
check("SERVED_MEDIA", "SERVED_MEDIA: ClassVar[Set[OCPMediaType]] = set(OCPMediaType)" in SOURCE, True)

# names that the README example imports and sets
classes = {n.name for n in TREE.body if isinstance(n, ast.ClassDef)}
for block in blocks("README.md", "python"):
    example = ast.parse(block)
    for imported in ast.walk(example):
        if isinstance(imported, ast.ImportFrom) and imported.module == PACKAGE.name:
            check("example imports", sorted({a.name for a in imported.names} - classes), [])
        if isinstance(imported, ast.keyword) and imported.arg == "config":
            check("example config keys",
                  sorted(set(ast.literal_eval(imported.value)) - set(keys)), [])

# dependency floor that the README states
floor = next(d for d in PYPROJECT["project"]["dependencies"] if d.startswith("tutubo"))
check("README.md tutubo floor", re.findall(r"`(tutubo>=[^`]+)`", text("README.md")), [floor])

print(f"compared {len(compared)} items: " + "; ".join(compared))
for what, why in NOT_RUN.items():
    print(f"not run: {what} ({why})")
for error in errors:
    print(f"DIFF {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
