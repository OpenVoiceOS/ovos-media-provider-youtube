# ovos-media-provider-youtube
<!-- agent-hint
covers: what the plugin does, install, limits, configuration and one Python example
source: ovos_media_provider_youtube/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This plugin is a YouTube MediaProvider for [OpenVoiceOS](https://github.com/OpenVoiceOS).
It searches YouTube when a person asks OpenVoiceOS to play something.
It replaces the archived [`ovos-skill-youtube`](https://github.com/OpenVoiceOS/ovos-skill-youtube) skill.

## Install

Every release of this package is a prerelease, so the command allows prereleases.

```bash
uv pip install --prerelease=allow ovos-media-provider-youtube "ovos-ocp-pipeline-plugin>=1.3.0a1"
```

The OCP pipeline plugin loads the provider.
Its stable release 1.1.18 does not load providers, so the command asks for 1.3.0a1 or later.
Run the command in the environment that runs `ovos-core`, then restart `ovos-core`.
The search needs internet access. The plugin has no API key setting.

## What to say

A request can name the service, for example "play Queen on YouTube".
The plugin then searches for "queen", and the score of a result can be higher than 0.5.
The same part of a request is "queen no youtube" in pt-PT, "queen sur youtube" in fr-FR and "queen auf youtube" in de-DE.
[Search and scores](docs/search.md) lists the words for each language.

## Limits

- A result holds the address of the YouTube watch page, not a media stream.
  A player or a stream extractor plugin must turn the address into a stream.
- `ovos-ocp-youtube-plugin` 0.0.12a2 requires `tutubo<3.0.0`, and so does each release from 0.0.3 to it.
  This plugin requires `tutubo>=4.3.1a1`, so one Python environment cannot hold this plugin with any of those releases.
- A title in a language that writes no spaces can get a low score
  ([issue #10](https://github.com/OpenVoiceOS/ovos-media-provider-youtube/issues/10)).

## Configuration

The settings are optional. Put them in `mycroft.conf`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "youtube": {
          "max_results": 10
        }
      }
    }
  }
}
```

| Key | Default | Effect |
|-----|---------|--------|
| `max_results` | `10` | The number of search results that the plugin reads for each search text. |

[Configuration](docs/configuration.md) tells how to turn the plugin off.

## Example

This code calls the provider without OpenVoiceOS. It needs internet access.

```python
from mediavocab import Signals
from ovos_media_provider_youtube import YouTubeMediaProvider

provider = YouTubeMediaProvider(config={"max_results": 5})
signals = Signals(title="bohemian rhapsody on youtube")
for release in provider.search(signals, lang="en-US"):
    print(release.match_confidence, release.work.title, release.uri)
```

## Documentation

| Page | What you get there |
|------|--------------------|
| [Configuration](docs/configuration.md) | Where the settings go, and how to turn the provider off |
| [Search and scores](docs/search.md) | What the plugin searches for, how it scores a video, and the languages |
| [Use from Python](docs/python.md) | The `search()` call and the fields of a result |
| [OVOS technical manual: ovos-media](https://openvoiceos.github.io/beta-technical-manual/ovos-media/) | How media providers fit into media playback in OVOS |

## Related projects

- [`ovos-skill-youtube`](https://github.com/OpenVoiceOS/ovos-skill-youtube): the archived skill that this plugin replaces.
- [`tutubo`](https://github.com/LeMetadatarr/tutubo): the YouTube client that this plugin uses.
- [`mediavocab`](https://github.com/TigreGotico/mediavocab): the media vocabulary of the results.

## License

[Apache-2.0](LICENSE)
