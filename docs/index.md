# YouTube media provider
<!-- agent-hint
covers: the reading order of the documentation and the path of a request
source: ovos_media_provider_youtube/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

This plugin lets OpenVoiceOS search YouTube for a play request.
The [README](../README.md) tells how to install the plugin.

```mermaid
flowchart LR
    A["play Queen on YouTube"] --> B["OCP pipeline"]
    B -->|"title and media type"| C["YouTube provider"]
    C -->|"search text"| D["YouTube search, through tutubo"]
    D -->|"videos"| C
    C -->|"results with a score"| B
    B --> E["The best result of all sources plays"]
```

| Page | What you get there |
|------|--------------------|
| [Configuration](configuration.md) | Where the settings go, and how to turn the provider off |
| [Search and scores](search.md) | What the plugin searches for, how it scores a video, and the languages |
| [Use from Python](python.md) | The `search()` call and the fields of a result |
