
import pytest
from pydantic import ValidationError

from app.domains.video.editing.schemas import (
    EditingInstruction,
)


def test_highlight_instruction_validates_parameters():
    instruction = EditingInstruction(
        instruction_type="highlight",
        description="Emphasize key event",
        start_seconds=1,
        end_seconds=5,
        parameters={
            "importance": 5,
            "intensity": 0.8,
            "style": "strong",
        },
    )

    assert instruction.instruction_type == "highlight"


def test_caption_instruction_validates_density():
    instruction = EditingInstruction(
        instruction_type="caption",
        description="Add captions",
        start_seconds=1,
        end_seconds=5,
        parameters={
            "density": "high",
            "position": "bottom",
        },
    )

    assert instruction.parameters["density"] == "high"


def test_highlight_instruction_rejects_invalid_importance():
    with pytest.raises(ValidationError):
        EditingInstruction(
            instruction_type="highlight",
            description="Invalid highlight",
            start_seconds=1,
            end_seconds=5,
            parameters={
                "importance": 10,
            },
        )


def test_caption_instruction_rejects_invalid_density():
    with pytest.raises(ValidationError):
        EditingInstruction(
            instruction_type="caption",
            description="Invalid caption",
            start_seconds=1,
            end_seconds=5,
            parameters={
                "density": "extreme",
            },
        )


def test_instruction_rejects_invalid_time_range():
    with pytest.raises(ValidationError):
        EditingInstruction(
            instruction_type="highlight",
            description="Invalid time range",
            start_seconds=5,
            end_seconds=3,
            parameters={
                "importance": 3,
            },
        )
