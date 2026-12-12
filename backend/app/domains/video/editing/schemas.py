from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

EditingFormat = Literal[
    "shorts",
    "long_form",
    "highlight",
]

InstructionType = Literal[
    "cut",
    "caption",
    "highlight",
    "transition",
    "audio",
    "effect",
]

class CutParameters(BaseModel):
    operation: Literal["keep", "remove"] = "keep"
    reason: str | None = None

class CaptionParameters(BaseModel):
    text: str | None = None
    density: Literal["low","medium","high"] = "medium"
    position: Literal["top", "center", "bottom"] = "bottom"
    font_size: int = Field(default=32, gt=0)
    style: Literal["default", "bold", "outline"] = "default"

class HighlightParameters(BaseModel):
    importance: int = Field(ge=1, le=5)
    intensity: float = Field(default=1.0, ge=0.0, le=1.0)
    style: Literal["subtle", "normal", "strong"] = "normal"

class TransitionParameters(BaseModel):
    transition_type: Literal[
        "cut",
        "fade",
        "dissolve",
        "wipe",
    ] = "cut"
    duration_seconds: float = Field(default=0.0, ge=0.0)


class AudioParameters(BaseModel):
    operation: Literal[
        "volume",
        "fade_in",
        "fade_out",
        "mute",
    ] = "volume"
    volume: float = Field(default=1.0, ge=0.0, le=2.0)
    duration_seconds: float = Field(default=0.0, ge=0.0)

class EffectParameters(BaseModel):
    effect_type: Literal[
        "speed",
        "zoom",
        "blur",
    ]
    speed: float = Field(default=1.0, gt=0.0, le=4.0)
    intensity: float = Field(default=1.0, ge=0.0, le=1.0)


PARAMETER_SCHEMAS = {
    "cut": CutParameters,
    "caption": CaptionParameters,
    "highlight": HighlightParameters,
    "transition": TransitionParameters,
    "audio": AudioParameters,
    "effect": EffectParameters,
}

class CaptionCue(BaseModel):
    text: str

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "Caption end time must be grater than start time."
            )
        
        if not self.text.strip():
            raise ValueError("Caption text must not be empty.")
        
        return self

class EditingInstruction(BaseModel):
    instruction_type: InstructionType
    description: str

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(gt=0)

    parameters: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.end_seconds <= self.start_seconds:
            raise ValueError(
                "Instruction end time must be grater than start time."
            )
        
        parameter_schema = PARAMETER_SCHEMAS[self.instruction_type]

        parameter_schema.model_validate(self.parameters)
        
        return self

class EditingSegment(BaseModel):
    segment_id: str

    source_start_seconds: float = Field(ge=0)
    source_end_seconds: float = Field(gt=0)

    sequence_order: int = Field(ge=0)

    title: str
    description: str

    related_event_titles: list[str] = Field(
        default_factory=list
    )

    selection_reason: str

    instructions: list[EditingInstruction] = Field(
        default_factory=list
    )

    captions: list[CaptionCue] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.source_end_seconds <= self.source_start_seconds:
            raise ValueError(
                "Source end time must be greater than source start time"
            )
        
        for instruction in self.instructions:
            if (
                instruction.start_seconds < self.source_start_seconds
                or instruction.end_seconds > self.source_end_seconds
            ):
                raise ValueError(
                    "Instruction must stay within its segment boundaries."
                )
        
        for caption in self.captions:
            if (
                caption.start_seconds < self.source_start_seconds
                or caption.end_seconds > self.source_end_seconds
            ):
                raise ValueError(
                    "Caption must stay within its segment boundaries."
                )

        
        return self

class EditingPlan(BaseModel):
    video_id: str

    editing_format: EditingFormat

    title: str
    overall_strategy: str

    target_duration_seconds: float = Field(ge=0)

    segments: list[EditingSegment] = Field(
        default_factory=list
    )

    @model_validator(mode="after")
    def validate_sequence_order(self):
        orders = [
            segment.sequence_order
            for segment in self.segments
        ]

        if len(orders) != len(set(orders)):
            raise ValueError(
                "Editing segment sequence orders must be unique."
            )
        
        actual_duration = sum(
            segment.source_end_seconds - segment.source_start_seconds
            for segment in self.segments
        )

        if abs(actual_duration - self.target_duration_seconds) > 0.001:
            raise ValueError(
                "Target duration must match the total segment duration."
            )
            
        return self

class CreateProductionRequest(BaseModel):
    editing_format: EditingFormat
    project_id: UUID
