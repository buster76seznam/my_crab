import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import youtube_scraper as y


class _El:
    def __init__(self, text):
        self._text = text

    def inner_text(self):
        return self._text

    def query_selector(self, selector):
        return None

    def query_selector_all(self, selector):
        return []


class _MetaLine:
    def __init__(self, spans):
        self._spans = spans

    def query_selector_all(self, selector):
        return self._spans


class _Video:
    def __init__(self, meta):
        self._meta = meta

    def query_selector(self, selector):
        return self._meta


class _Page:
    def __init__(self, name_text, desc_text, videos):
        self._name = name_text
        self._desc = desc_text
        self._videos = videos
        self.closed = False

    def goto(self, *args, **kwargs):
        return None

    def query_selector(self, selector):
        if selector == "ytd-channel-name #text":
            return _El(self._name) if self._name is not None else None
        if selector in ("#description-container", "#description", "yt-formatted-string#description"):
            return _El(self._desc) if self._desc is not None else None
        return None

    def query_selector_all(self, selector):
        if selector in ("ytd-rich-grid-media", "ytd-grid-video-renderer"):
            return self._videos
        return []

    def close(self):
        self.closed = True


class _Context:
    def __init__(self, page):
        self._page = page

    def new_page(self):
        return self._page


def _ctx(name, desc, views, date):
    meta = _MetaLine([_El(views), _El(date)])
    video = _Video(meta)
    return _Context(_Page(name, desc, [video]))


def test_parse_subscribers():
    assert y.parse_subscribers("1.2K subscribers") == 1200.0
    assert y.parse_subscribers("1,234 subscribers") == 1234.0
    assert y.parse_subscribers("3.5M subscribers") == 3500000.0
    assert y.parse_subscribers("999 subscribers") == 999.0
    assert y.parse_subscribers("") == 0
    assert y.parse_subscribers("No data") == 0


def test_parse_views():
    assert y.parse_views("1.5K views") == 1500.0
    assert y.parse_views("250 views") == 250.0
    assert y.parse_views("2M views") == 2000000.0
    assert y.parse_views("") == 0


def test_is_recent_enough():
    assert y.is_recent_enough("2 days ago") is True
    assert y.is_recent_enough("1 week ago") is True
    assert y.is_recent_enough("2 months ago") is True
    assert y.is_recent_enough("3 months ago") is False
    assert y.is_recent_enough("1 year ago") is False
    assert y.is_recent_enough("") is False


def test_check_activity_qualified():
    ctx = _ctx("Fitness Pro", "a fitness channel", "1.5K views", "2 days ago")
    ok, reason = y.check_activity(ctx, "https://www.youtube.com/@fitnesspro/videos", "fitness")
    assert ok is True
    assert reason == "OK"


def test_check_activity_low_views():
    ctx = _ctx("Fitness Pro", "a fitness channel", "100 views", "2 days ago")
    ok, reason = y.check_activity(ctx, "https://www.youtube.com/@fitnesspro/videos", "fitness")
    assert ok is False
    assert reason.startswith("Málo views")


def test_check_activity_old_video():
    ctx = _ctx("Fitness Pro", "a fitness channel", "5K views", "8 months ago")
    ok, reason = y.check_activity(ctx, "https://www.youtube.com/@fitnesspro/videos", "fitness")
    assert ok is False
    assert reason.startswith("Staré video")


def test_check_activity_irrelevant():
    ctx = _ctx("Cooking Now", "recipes and food", "5K views", "1 day ago")
    ok, reason = y.check_activity(ctx, "https://www.youtube.com/@cookingnow/videos", "fitness")
    assert ok is False
    assert "Nerelevantní" in reason


def test_check_activity_no_videos():
    ctx = _Context(_Page("Fitness Pro", "a fitness channel", []))
    ok, reason = y.check_activity(ctx, "https://www.youtube.com/@fitnesspro/videos", "fitness")
    assert ok is False
    assert reason == "Žádná videa"