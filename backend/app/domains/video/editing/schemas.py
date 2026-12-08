from typing import Literal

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

    @model_validator(mode="after")
    def validate_time_range(self):
        if self.source_end_seconds <= self.source_start_seconds:
            raise ValueError(
                "Source end time must be greater than source start time"
            )
        
        return self

class EditingPlan(BaseModel):
    video_id: str

    editing_format: EditingFormat

    title: str
    overall_strategy: str

    target_duration_seconds: float = Field(gt=0)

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
            
        return self
