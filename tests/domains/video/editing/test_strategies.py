
import pytest

from app.domains.video.editing.strategies import (
    EDITING_STRATEGIES,
    get_editing_strategy,
)


def test_get_shorts_strategy():
    strategy = get_editing_strategy("shorts")

    assert strategy.prioritize_hook is True
    assert strategy.prioritize_highlights is True
    assert strategy.caption_density == "high"


def test_get_long_form_strategy():
    strategy = get_editing_strategy("long_form")

    assert strategy.preserve_narrative is True
    assert strategy.allow_reordering is False
    assert strategy.remove_silence is False


def test_get_highlight_strategy():
    strategy = get_editing_strategy("highlight")

    assert strategy.prioritize_highlights is True
    assert strategy.max_segment_duration == 15


def test_all_strategies_are_immutable():
    strategy = get_editing_strategy("shorts")

    with pytest.raises(AttributeError):
        strategy.remove_silence = False


def test_all_formats_have_strategy():
    assert set(EDITING_STRATEGIES) == {
        "shorts",
        "long_form",
        "highlight",
    }
