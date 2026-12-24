"""Requests as people say them, with a stand-in for the YouTube client."""
from unittest.mock import MagicMock, patch

import pytest
from mediavocab import MediaType, Release, Signals, Work

from ovos_media_provider_youtube import YouTubeMediaProvider


def search(title, lang="en-US", medium=MediaType.MUSIC, found=(), asked=None):
    videos = [MagicMock(to_release=lambda name=name: Release(
        work=Work(title=name, media_type=MediaType.MUSIC), uri=f"https://youtu.be/{name}")) for name in found]
    with patch("tutubo.YoutubeSearch") as client:
        client.return_value.iterate_videos.return_value = videos
        results = YouTubeMediaProvider().search(Signals(title=title, medium=medium), lang)
    if asked is not None:
        asked += [c.args[0] for c in client.call_args_list]
    return results


def sent(title, lang):
    asked = []
    search(title, lang, asked=asked)
    return asked[0] if asked else None



@pytest.mark.parametrize("lang,title,query", [
    ("en-US", "queen on youtube", "queen"),
    ("pt-PT", "queen no youtube", "queen"),
    ("es-ES", "queen en youtube", "queen"),
    ("fr-FR", "queen sur youtube", "queen"),
    ("de-DE", "queen auf youtube", "queen"),
    ("it-IT", "queen su youtube", "queen"),
    ("nl-NL", "queen op youtube", "queen"),
    ("ca-ES", "queen en youtube", "queen"),
    ("gl-ES", "queen en youtube", "queen"),
    ("da-DK", "queen på youtube", "queen"),
    ("pl-PL", "queen na youtube", "queen"),
    ("ru-RU", "queen на youtube", "queen"),
    ("en-US", "youtube", None),
    ("en-US", "queen", "queen"),
    ("en-US", "queen on you tube", "queen"),
    ("en-US", "you tube poop", "you tube poop"),
])
def test_the_name_of_the_service_is_not_searched(lang, title, query):
    assert sent(title, lang) == query


VIDEOS = ["Queen - Bohemian Rhapsody (Official Video)", "Bohemian Rhapsody (piano)", "Cooking rice"]


def test_a_request_that_names_youtube_gets_a_good_score():
    scores = [r.match_confidence for r in search("bohemian rhapsody on youtube", found=VIDEOS)]
    assert scores[0] == 1.0
    assert scores[0] > scores[1] > 0.9
    assert scores[2] < 0.5


@pytest.mark.parametrize("medium", [MediaType.MUSIC, MediaType.MOVIE, None])
def test_another_request_leaves_the_place_to_the_provider_of_the_song_or_film(medium):
    scores = [r.match_confidence for r in search("bohemian rhapsody", medium=medium, found=VIDEOS)]
    assert max(scores) == 0.5


def test_a_request_with_an_apostrophe_or_without_a_word():
    found = ["4 Non Blondes - What's Up (Official Video)"]
    assert search("what's up on youtube", found=found)[0].match_confidence == 1.0
    assert search("!!!", found=found)[0].match_confidence < 0.5


@pytest.mark.parametrize("title,video", [
    ("um vídeo de gatos", "Videos Engraçados de Gatos - Tente Não Rir"),
    ("une vidéo de chats", "Essayer De Ne Pas Rire Meilleurs Chiens et Chats Drôles Partie 36"),
    ("ein video von katzen", "Die Lustigsten Katzenvideos Aller Zeiten"),
])
def test_a_request_for_a_plain_video_is_not_dropped(title, video):
    """Recorded from YouTube. The pipeline drops a result below 0.5."""
    assert search(title, medium=None, found=[video])[0].match_confidence >= 0.5


@pytest.mark.parametrize("title,best", [
    ("youtube sessions", "Youtube Sessions"),
    ("sessions on youtube", "Sessions"),
    ("sessions", "Sessions"),
    ("youtube cooking rice", "Cooking rice"),
    ("youtube rewind", "YouTube Rewind"),
    ("youtube kids", "YouTube Kids"),
])
def test_a_title_can_contain_the_name_of_the_service(title, best):
    found = ["Sessions", "Youtube Sessions", "Cooking rice", "Rewind", "YouTube Rewind",
             "Kids", "YouTube Kids"]
    results = search(title, found=found)
    assert max(results, key=lambda r: r.match_confidence).work.title == best
