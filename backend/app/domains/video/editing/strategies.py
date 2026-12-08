from dataclasses import dataclass
from typing import Literal


EditingFormat = Literal[
    "shorts",
    "long_form",
    "highlight",
]

@dataclass(frozen=True)
class EditingStrategy:
    editing_format: EditingFormat

    target_duration_min: float
    target_duration_max: float

    prioritize_hook: bool
    preserve_narrative: bool
    prioritize_highlights: bool

    allow_reordering: bool
    remove_silence: bool

    max_segment_duration: float | None

    caption_density: Literal[
        "low",
        "medium",
        "high",
    ]

EDITING_STRATEGIES: dict[EditingFormat, EditingStrategy] = {
    "shorts": EditingStrategy(
        editing_format="shorts",
        target_duration_min=15,
        target_duration_max=60,
        prioritize_hook=True,
        preserve_narrative=False,
        prioritize_highlights=True,
        allow_reordering=True,
        remove_silence=True,
        max_segment_duration=8,
        caption_density="high",
    ),
    "long_form": EditingStrategy(
        editing_format="long_form",
        target_duration_min=300,
        target_duration_max=1200,
        prioritize_hook=True,
        preserve_narrative=True,
        prioritize_highlights=False,
        allow_reordering=False,
        remove_silence=False,
        max_segment_duration=None,
        caption_density="medium",
    ),
    "highlight": EditingStrategy(
        editing_format="highlight",
        target_duration_min=30,
        target_duration_max=180,
        prioritize_hook=True,
        preserve_narrative=False,
        prioritize_highlights=True,
        allow_reordering=True,
        remove_silence=True,
        max_segment_duration=15,
        caption_density="medium",
    ),
}

def get_editing_strategy(
    editing_format: EditingFormat,
) -> EditingStrategy:
    return EDITING_STRATEGIES[editing_format]
