# Configuration
<!-- agent-hint
covers: the mycroft.conf block of the provider, its keys and the ways to turn it off
source: ovos_media_provider_youtube/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/search.md
-->

This page tells where the settings of the YouTube provider go.
The provider works with no settings.

## Where the settings go

The OCP pipeline plugin reads the settings of each media provider under `media_providers`.
The key of this provider is `youtube`, which is its `opm.media.provider` entry point name.

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "youtube": {
          "max_results": 20
        }
      }
    }
  }
}
```

A top-level `media_providers` block also works.
It applies only when the pipeline block has no `media_providers` key.
Keep the settings of all providers in one of the two places.

## Keys

| Key | Default | Effect |
|-----|---------|--------|
| `max_results` | `10` | The number of search results that the plugin reads for each search text. |
| `enabled` | `true` | With `false`, `ovos-plugin-manager` does not load the provider. |

YouTube also lists channels, playlists and mixes. The plugin keeps only the videos.
A search can thus return fewer videos than `max_results`.
One request can have two search texts, so it can return more videos than `max_results`.
Use a value of 1 or more. A value of 0 or less removes the limit.

## Turn the provider off

To turn the provider off for the whole installation, set `enabled` to `false`:

```json
{
  "intents": {
    "ovos-ocp-pipeline-plugin": {
      "media_providers": {
        "youtube": {
          "enabled": false
        }
      }
    }
  }
}
```

To turn it off for one session, put `youtube` in `blacklisted_skills` of that session.
The name of the provider is the `skill_id` of its results.

---
[Home](index.md) · [Next →](search.md)
