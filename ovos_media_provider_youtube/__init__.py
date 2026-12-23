"""OVOS MediaProvider plugin for YouTube.

Replaces the deprecated OCP search skill ``ovos-skill-youtube``. Instead of
answering ``ovos.common_play.query`` over the bus, this provider is loaded
in-process by the OCP pipeline, gated by the three-axis routing test, and its
:meth:`search` is called directly.

All YouTube access (and all ``mediavocab.Release`` mapping) is delegated to the
``tutubo`` client library, whose ``YoutubeSearch`` previews already expose a
``to_release()`` method backed by ``tutubo/mediavocab_bridge.py``.
"""
from os.path import dirname, join
from typing import ClassVar, List, Optional, Set

from ovos_spec_tools.resources import LocaleResources
from ovos_utils.log import LOG
from ovos_utils.ocp import MediaType as OCPMediaType

from mediavocab import Release, Signals
from mediavocab.text import fuzzy_ratio, normalize
from ovos_plugin_manager.templates.media_provider import MediaProvider

from ovos_media_provider_youtube.version import __version__  # noqa: F401


def _confidence(query: str, title: str, position: int, named: bool, medium) -> float:
    """How well a video fits the request, 0.0-1.0, one point less for each position.

    A title has more words than the name of the song or film ("Queen - Bohemian Rhapsody
    (Official Video)"), so only the words of the request count. When the request does not
    name YouTube, 0.5 is the maximum: nearly every name has a video, and the provider of
    the song, film or station must win.
    """
    # word by word, so that "vídeo" also fits "vídeos"
    words, found = normalize(query).split(), normalize(title).split()
    fits = [max((fuzzy_ratio(w, x) for x in found), default=0) for w in words]
    score = sum(fits) / max(1, len(fits))
    score -= position / 100
    if named:
        return max(0.0, score)
    if medium is None:  # a video request has no type here
        score += 0.25
    return max(0.0, min(0.5, score))


class YouTubeMediaProvider(MediaProvider):
    """Search YouTube and return ``mediavocab.Release`` playables."""

    name: ClassVar[str] = "youtube"

    # Every type has videos. The pipeline ranks a provider that declares nothing last,
    # also when the request names YouTube; mediavocab has no type for a plain video.
    SERVED_MEDIA: ClassVar[Set[OCPMediaType]] = set(OCPMediaType)

    def __init__(self, config: Optional[dict] = None):
        super().__init__(config)
        self._locale = LocaleResources(join(dirname(__file__), "locale"))
        # max results per search, overridable via plugin config
        self.max_results: int = int(self.config.get("max_results", 10))

    def _without_service(self, title: str, lang: str) -> str:
        """``title`` without the name of the service: "queen on youtube" -> "queen"."""
        # a language without the file uses the English one: it is a brand name
        voc_lang = lang if self._locale.voc_list("youtube", lang) else "en-US"
        return " ".join(self._locale.remove_voc(title, "youtube", voc_lang).split())

    def search(self, signals: Signals, lang: str = "en-us", *,
               supported_playback_types: Optional[Set[str]] = None,
               blocked_genres: Optional[Set[str]] = None,
               region: Optional[str] = None,
               session_id: Optional[str] = None) -> List[Release]:
        """Search YouTube for ``signals.title`` and return candidate Releases.

        Delegates to ``tutubo.YoutubeSearch``: each ``VideoPreview`` it yields
        carries a ``to_release()`` that maps through tutubo's
        ``mediavocab_bridge`` into a ``mediavocab.Release``.
        """
        title = " ".join((signals.title or "").split())
        query = self._without_service(title, lang)
        if not query:
            return []

        from tutubo import YoutubeSearch

        releases: List[Release] = []
        try:
            search = YoutubeSearch(query)
            for position, preview in enumerate(
                    search.iterate_videos(max_res=self.max_results)):
                try:
                    release = preview.to_release()
                    release.match_confidence = _confidence(
                        query, release.work.title, position, query != title, signals.medium)
                    releases.append(release)
                except Exception:
                    LOG.exception("Failed to convert YouTube result to Release")
        except Exception:
            LOG.exception(f"YouTube search failed for query: {query!r}")
        return releases
