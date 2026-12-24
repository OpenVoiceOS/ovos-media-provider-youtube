# ovos-media-provider-youtube

A YouTube MediaProvider plugin for OpenVoiceOS. The OCP pipeline loads it and calls `search()`.

## Map

| Path | Content |
|------|---------|
| `ovos_media_provider_youtube/__init__.py` | `YouTubeMediaProvider`, the search texts and the score |
| `ovos_media_provider_youtube/locale/<lang>/youtube.voc` | The words that name the service |
| `ovos_media_provider_youtube/version.py` | The version. The release workflow writes it. |
| `pyproject.toml` | Metadata, dependency floors and the `opm.media.provider` entry point |
| `test/test_provider.py` | Calls to `tutubo` and errors, with no network |
| `test/test_spoken_requests.py` | Spoken requests, search texts and scores |
| `test/test_dependency_floors.py` | Dependency floors |
| `docs/` | User pages and `check_examples.py` |
| `.github/workflows/` | Calls to the reusable workflows of `OpenVoiceOS/gh-automations` |

## Commands

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test/     # build_tests.yml and coverage.yml run test/
ruff check .                         # lint.yml
python3 docs/check_examples.py       # pages against source, no workflow runs it
```

`license_tests.yml`, `pip_audit.yml` and `repo-health.yml` also run on each pull request.
`release_workflow.yml` publishes an alpha when a pull request merges into `dev`.
It publishes none when the pull request changes only documentation, or when the
`allcontributors` or `pre-commit-ci` bot opened it.

## Rules

- Tests replace `tutubo.YoutubeSearch` with a stand-in. A test needs no network.
- The `tutubo` floor must exclude 4.3.0a1, and the `mediavocab` floor must exclude 1.0.1a1
  (`test/test_dependency_floors.py`).
- `ovos-utils` stays in the dependencies (`test/test_dependency_floors.py`).
- `YouTubeMediaProvider` imports `tutubo` inside `search()`. The tests patch `tutubo.YoutubeSearch`.
- A request that does not name YouTube scores 0.5 at most (`test/test_spoken_requests.py`).
- The recorded requests for a plain video score at least 0.5 (`test/test_spoken_requests.py`).
- A title can contain the name of the service, so such a request searches the full text too.
- A locale file has two lines: prepositions with the name, then the name alone.
  `docs/check_examples.py` reads this shape.
- When you change a key, a score constant, a locale file or the `search()` signature,
  change the page too, then run `python3 docs/check_examples.py`.
