
from sqlalchemy import (
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base


class TimelineModel(Base):
    __tablename__ = "timelines"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    project_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        default="Untitled Timeline",
    )

    tracks: Mapped[list["TimelineTrackModel"]] = relationship(
        back_populates="timeline",
        cascade="all, delete-orphan",
        order_by="TimelineTrackModel.position",
    )


class TimelineTrackModel(Base):
    __tablename__ = "timeline_tracks"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    timeline_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("timelines.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    timeline: Mapped["TimelineModel"] = relationship(
        back_populates="tracks",
    )

    clips: Mapped[list["TimelineClipModel"]] = relationship(
        back_populates="track",
        cascade="all, delete-orphan",
        order_by="TimelineClipModel.position",
    )


class TimelineClipModel(Base):
    __tablename__ = "timeline_clips"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
    )

    track_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("timeline_tracks.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    source_video_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True,
    )

    source_start: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    source_end: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    timeline_start: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    type: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
    )

    position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    track: Mapped["TimelineTrackModel"] = relationship(
        back_populates="clips",
    )
