# Use from Python
<!-- agent-hint
covers: the search() signature of the provider and the fields of a result
source: ovos_media_provider_youtube/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

This page is for code that calls the provider directly.
The [README](../README.md#example) has an example.

## Class

`YouTubeMediaProvider(config=None)` is a subclass of `MediaProvider` from `ovos-plugin-manager`.
The `config` dictionary holds the [keys](configuration.md#keys) of the provider.
The class attribute `name` is `youtube`.
The class attribute `SERVED_MEDIA` holds every `MediaType` of `ovos_utils.ocp`.

## Search

```python
search(signals, lang="en-us", *, supported_playback_types=None,
       blocked_genres=None, region=None, session_id=None)
```

`signals` is a `mediavocab.Signals` object. `lang` is the language of the request.
The method accepts the other four arguments and does not read them.
It returns a list of `mediavocab.Release` objects with one entry for each video address.
The list is not sorted by score.

## Fields of a result

The `tutubo` client makes each `Release`, and the plugin sets its score.

| Field | Content |
|-------|---------|
| `uri` | The address of the watch page, `https://www.youtube.com/watch?v=<id>` |
| `image` | The address of the thumbnail |
| `platform` | `youtube` |
| `work.title` | The title of the video, as `mediavocab` parses it |
| `work.media_type` | The type that `tutubo` finds. It is `EPISODIC_SERIES` when `tutubo` finds none. |
| `match_confidence` | The [score](search.md#score) from 0.0 to 1.0 |

---
[← Prev](search.md) · [Home](index.md)
