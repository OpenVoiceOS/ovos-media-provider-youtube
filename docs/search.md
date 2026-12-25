# Search and scores
<!-- agent-hint
covers: the search texts, the score of a video and the words of each language
source: ovos_media_provider_youtube/__init__.py, ovos_media_provider_youtube/locale, test/test_spoken_requests.py
generated: no
verify: python3 docs/check_examples.py
see: docs/configuration.md
-->

This page tells what the plugin searches for and how it scores each video.
Use it to find why a result from YouTube did or did not play.

## Which requests get an answer

The plugin answers requests of every media type.
It reads only `title` and `medium` from the request.
It returns no result when the title is empty, or when it holds only words that the plugin removes.

## Search texts

The plugin removes the name of the service from the request.

| Request | Search texts |
|---------|--------------|
| `queen` | `queen` |
| `queen on youtube` | `queen` |
| `queen on you tube` | `queen` |
| `you tube poop` | `you tube poop` |
| `youtube` | none |
| `youtube sessions` | `youtube sessions`, `sessions` |

A request that ends with a preposition and the name gives one search text, without those words.

The name can also be a part of a title.
When the request has the name in another place, the plugin searches two texts: the full request, and the request without the name.
The plugin also removes a preposition that comes before the name.
For example, `queen on youtube live` gives `queen on youtube live` and `queen live`.
The words "you tube" without a preposition stay in the search text.

## Score

Each result has a `match_confidence` from 0.0 to 1.0.

1. The plugin compares each word of a search text with the words of the video title.
   Some parts of the YouTube title do not usually count, for example text in brackets, text after a `|` and a year.
2. It takes the best match of each word, then the average.
3. It subtracts points for the position of the video among the videos of the search. The first video loses none.
4. It subtracts points for the second search text.
5. It keeps the best score of the search texts.

A video title can have more words than the request. The extra words do not lower the score.
The channel name does not change the score.

| Rule | Value |
|------|-------|
| Subtracted for each video before it in the search | `0.01` |
| Subtracted for the second search text | `0.1` |
| Highest score when the request does not name YouTube | `0.5` |
| Added when such a request has no media type | `0.25` |

The request names YouTube when the plugin removed the name from at least one search text.
The limit of 0.5 lets a provider of the song, film or station win with a higher score.
A request for a plain video has no media type, so it gets the added value.
The limit of 0.5 applies after the added value.

The OCP pipeline changes the score to a number from 0 to 100.
It drops a result below its `min_score` setting.

In a language that writes no spaces, the text between two spaces or punctuation marks counts as one word.
The score of a long title can be low, and the pipeline can then drop it
([issue #10](https://github.com/OpenVoiceOS/ovos-media-provider-youtube/issues/10)).

## Languages

The words that name the service are in `ovos_media_provider_youtube/locale/<language>/youtube.voc`.
A language with no file of its own uses the closest language that has a file.
When no file is close, the plugin uses the `en-US` file.
Each file has the word "youtube" alone, and these words before "youtube" or "you tube".

| Language | File used | Words before the name |
|----------|-----------|-----------------------|
| pt-PT | pt-PT | em, no |
| pt-BR | pt-PT | em, no |
| es-CO | es-ES | en |
| fr-FR | fr-FR | sur, avec, dans, au, à, depuis |
| it-IT | it-IT | su, in, a, con |
| de-DE | de-DE | mit, auf, per, in |
| nl-NL | nl-NL | in, op, bij |
| da-DK | da-DK | på, i |
| kab (no file) | en-US | on, in, at, from |
| hi-IN (no file) | en-US | on, in, at, from |
| bn-IN (no file) | en-US | on, in, at, from |
| mwr (no file) | en-US | on, in, at, from |
| ca-ES | ca-ES | en |
| en-US | en-US | on, in, at, from |
| es-ES | es-ES | en |
| gl-ES | gl-ES | en, de |
| pl-PL | pl-PL | na, w, przy |
| ru-RU | ru-RU | на, в |

## Errors

When a search fails, the plugin logs the error and keeps the results of the other search text.
When it cannot convert one video, it logs the error and skips that video.

---
[← Prev](configuration.md) · [Home](index.md) · [Next →](python.md)
