
import json
import argparse

from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


REQUIRED_TARGET_FIELDS = {
    "video_summary",
    "main_topic",
    "narrative_flow",
    "key_events",
    "overall_mood",
    "target_audience",
    "audio_visual_relationship",
    "uncertainties",
}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("Root must be a JSON object")

    return data


def validate_metadata(metadata: dict[str, Any]) -> list[str]:
    errors = []

    duration = metadata.get("duration_seconds")
    if not isinstance(duration, (int, float)) or duration <= 0:
        errors.append("metadata.duration_seconds must be positive")

    for field in ("width", "height", "fps", "frame_count"):
        value = metadata.get(field)

        if not isinstance(value, (int, float)) or value <= 0:
            errors.append(f"metadata.{field} must be positive")

    if not isinstance(metadata.get("has_audio"), bool):
        errors.append("metadata.has_audio must be boolean")

    return errors


def validate_timeline(
    timeline: list[dict[str, Any]],
    duration: float,
) -> list[str]:
    errors = []
    previous_start = -1.0
    previous_end = 0.0

    for index, scene in enumerate(timeline):
        prefix = f"timeline[{index}]"

        start = scene.get("start_seconds")
        end = scene.get("end_seconds")

        if not isinstance(start, (int, float)):
            errors.append(f"{prefix}.start_seconds must be numeric")
            continue

        if not isinstance(end, (int, float)):
            errors.append(f"{prefix}.end_seconds must be numeric")
            continue

        if start < 0:
            errors.append(f"{prefix}.start_seconds cannot be negative")

        if end <= start:
            errors.append(f"{prefix}.end_seconds must be greater than start")

        if start < previous_start:
            errors.append(f"{prefix} is not sorted by start_seconds")

        if start < previous_end:
            errors.append(f"{prefix} overlaps the previous scene")

        if end > duration:
            errors.append(f"{prefix}.end_seconds exceeds video duration")

        previous_start = start
        previous_end = end

        for field in ("visual_description", "objects", "actions", "mood"):
            if field not in scene:
                errors.append(f"{prefix}.{field} is missing")

        for field in ("objects", "actions", "mood"):
            if field in scene and not isinstance(scene[field], list):
                errors.append(f"{prefix}.{field} must be a list")

        segments = scene.get("transcript_segments", [])

        if not isinstance(segments, list):
            errors.append(f"{prefix}.transcript_segments must be a list")
            continue

        previous_segment_start = -1.0

        for segment_index, segment in enumerate(segments):
            segment_prefix = (
                f"{prefix}.transcript_segments[{segment_index}]"
            )

            segment_start = segment.get("start_seconds")
            segment_end = segment.get("end_seconds")
            text = segment.get("text")

            if not isinstance(segment_start, (int, float)):
                errors.append(f"{segment_prefix}.start_seconds must be numeric")
                continue

            if not isinstance(segment_end, (int, float)):
                errors.append(f"{segment_prefix}.end_seconds must be numeric")
                continue

            if segment_start < 0 or segment_end <= segment_start:
                errors.append(f"{segment_prefix} has an invalid time range")

            if segment_start < start or segment_end > end:
                errors.append(f"{segment_prefix} is outside its scene range")

            if segment_end > duration:
                errors.append(f"{segment_prefix} exceeds video duration")

            if segment_start < previous_segment_start:
                errors.append(f"{segment_prefix} is not sorted")

            if not isinstance(text, str) or not text.strip():
                errors.append(f"{segment_prefix}.text must be non-empty")

            previous_segment_start = segment_start

    return errors


def validate_annotation(target: dict[str, Any]) -> list[str]:
    errors = []

    missing_fields = REQUIRED_TARGET_FIELDS - target.keys()

    for field in sorted(missing_fields):
        errors.append(f"annotation.target.{field} is missing")

    for field in ("video_summary", "main_topic", "audio_visual_relationship"):
        value = target.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"annotation.target.{field} must be non-empty")

    for field in ("narrative_flow", "key_events", "overall_mood",
                  "target_audience", "uncertainties"):
        if not isinstance(target.get(field), list):
            errors.append(f"annotation.target.{field} must be a list")

    return errors


def validate_record(data: dict[str, Any]) -> list[str]:
    errors = []

    source_video_id = data.get("source_video_id")
    source_type = data.get("source_type")

    if not isinstance(source_video_id, str) or not source_video_id.strip():
        errors.append("source_video_id must be non-empty")

    if source_type not in ("real", "synthetic"):
        errors.append("source_type must be 'real' or 'synthetic'")

    input_data = data.get("input")
    annotation = data.get("annotation")

    if not isinstance(input_data, dict):
        return errors + ["input must be an object"]

    if not isinstance(annotation, dict):
        return errors + ["annotation must be an object"]

    metadata = input_data.get("metadata")
    context = input_data.get("context")
    target = annotation.get("target")

    if not isinstance(metadata, dict):
        errors.append("input.metadata must be an object")
    else:
        errors.extend(validate_metadata(metadata))

    if not isinstance(context, dict):
        errors.append("input.context must be an object")
    else:
        timeline = context.get("timeline")

        if not isinstance(timeline, list) or not timeline:
            errors.append("input.context.timeline must be a non-empty list")
        elif isinstance(metadata, dict):
            duration = metadata.get("duration_seconds")

            if isinstance(duration, (int, float)):
                errors.extend(validate_timeline(timeline, duration))

    status = annotation.get("status")

    allowed_statuses = {
        "real": {"pending", "in_progress", "completed"},
        "synthetic": {"synthetic"},
    }

    if source_type in allowed_statuses:
        if status not in allowed_statuses[source_type]:
            errors.append(
                f"invalid annotation.status '{status}' "
                f"for source_type '{source_type}'"
            )

    if not isinstance(target, dict):
        errors.append("annotation.target must be an object")
    elif status == "completed":
        errors.extend(validate_annotation(target))

    return errors


def validate_dataset() -> int:
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"Raw data directory not found: {RAW_DIR}")

    raw_files = sorted(RAW_DIR.glob("*.json"))

    if not raw_files:
        raise ValueError(f"No JSON files found in: {RAW_DIR}")

    seen_video_ids = set()
    valid_count = 0
    invalid_count = 0

    print(f"Scanning {len(raw_files)} files...\n")

    for path in raw_files:
        print(f"[CHECK] {path.name}")

        try:
            data = load_json(path)
            errors = validate_record(data)

            video_id = data.get("source_video_id")

            if isinstance(video_id, str) and video_id:
                if video_id in seen_video_ids:
                    errors.append(
                        f"duplicate source_video_id: {video_id}"
                    )
                else:
                    seen_video_ids.add(video_id)

            if errors:
                invalid_count += 1

                for error in errors:
                    print(f"  [ERROR] {error}")
            else:
                valid_count += 1
                print("  [PASS] Validation successful")

        except (json.JSONDecodeError, ValueError) as exc:
            invalid_count += 1
            print(f"  [ERROR] {exc}")

        print()

    print("=" * 40)
    print(f"Total:   {len(raw_files)}")
    print(f"Valid:   {valid_count}")
    print(f"Invalid: {invalid_count}")
    print("=" * 40)

    return 1 if invalid_count else 0


def main():
    parser = argparse.ArgumentParser(
        description="Validate raw video understanding dataset"
    )

    parser.parse_args()

    exit_code = validate_dataset()

    raise SystemExit(exit_code)


if __name__ == "__main__":
    main()
