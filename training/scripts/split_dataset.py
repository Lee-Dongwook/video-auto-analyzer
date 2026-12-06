
import argparse
import json
import random

from collections import defaultdict
from pathlib import Path
from typing import Any

from prepare_dataset import (
    RAW_DIR,
    DATASET_DIR,
    load_json,
    build_messages,
)

from validate_dataset import validate_record


DEFAULT_SEED = 42
DEFAULT_MIN_VIDEOS = 10

SPLIT_RATIOS = {
    "train": 0.8,
    "valid": 0.1,
    "test": 0.1,
}


def load_eligible_records() -> dict[str, list[dict[str, Any]]]:
    if not RAW_DIR.exists():
        raise FileNotFoundError(
            f"Raw data directory not found: {RAW_DIR}"
        )

    raw_files = sorted(RAW_DIR.glob("*.json"))

    if not raw_files:
        raise ValueError(
            f"No JSON files found in: {RAW_DIR}"
        )

    video_groups = defaultdict(list)
    skipped_count = 0

    for path in raw_files:
        print(f"[CHECK] {path.name}")

        data = load_json(path)

        errors = validate_record(data)

        if errors:
            formatted_errors = "\n".join(
                f"  - {error}" for error in errors
            )
            raise ValueError(
                f"Invalid dataset record: {path.name}\n"
                f"{formatted_errors}"
            )

        source_type = data["source_type"]
        annotation_status = data["annotation"]["status"]

        # Only real, completed annotations are eligible.
        if (
            source_type != "real"
            or annotation_status != "completed"
        ):
            skipped_count += 1
            print("  [SKIP] Not eligible for training")
            continue

        video_id = data["source_video_id"]

        video_groups[video_id].append(
            build_messages(data)
        )

        print(f"  [PASS] Eligible: {video_id}")

    print()
    print(f"Raw files: {len(raw_files)}")
    print(f"Skipped: {skipped_count}")
    print(f"Eligible videos: {len(video_groups)}")

    return dict(video_groups)


def calculate_split_counts(
    total_videos: int,
) -> dict[str, int]:
    valid_count = round(
        total_videos * SPLIT_RATIOS["valid"]
    )

    test_count = round(
        total_videos * SPLIT_RATIOS["test"]
    )

    train_count = (
        total_videos - valid_count - test_count
    )

    return {
        "train": train_count,
        "valid": valid_count,
        "test": test_count,
    }


def split_video_ids(
    video_ids: list[str],
    seed: int,
) -> dict[str, list[str]]:
    shuffled_ids = sorted(video_ids)

    random.Random(seed).shuffle(shuffled_ids)

    counts = calculate_split_counts(
        len(shuffled_ids)
    )

    train_end = counts["train"]
    valid_end = train_end + counts["valid"]

    return {
        "train": shuffled_ids[:train_end],
        "valid": shuffled_ids[train_end:valid_end],
        "test": shuffled_ids[valid_end:],
    }


def write_jsonl(
    records: list[dict[str, Any]],
    output_path: Path,
) -> None:
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        encoding="utf-8",
    ) as file:
        for record in records:
            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                ) + "\n"
            )


def split_dataset(
    seed: int = DEFAULT_SEED,
    min_videos: int = DEFAULT_MIN_VIDEOS,
    output_dir: Path | None = None,
) -> None:
    video_groups = load_eligible_records()

    total_videos = len(video_groups)

    if total_videos < min_videos:
        raise ValueError(
            "\nNot enough eligible videos to split.\n"
            f"Required: {min_videos}\n"
            f"Available: {total_videos}\n"
            "Add more real, completed annotations first."
        )

    output_dir = output_dir or DATASET_DIR / "splits"

    split_ids = split_video_ids(
        list(video_groups.keys()),
        seed,
    )

    print()
    print("Split distribution")
    print("-" * 40)

    for split_name, ids in split_ids.items():
        records = []

        for video_id in ids:
            records.extend(video_groups[video_id])

        output_path = output_dir / f"{split_name}.jsonl"

        write_jsonl(
            records,
            output_path,
        )

        print(
            f"{split_name:>5}: "
            f"{len(ids):>4} videos, "
            f"{len(records):>4} samples"
        )

        print(f"       {output_path}")

    print("-" * 40)
    print(f"Seed: {seed}")
    print(f"Total videos: {total_videos}")
    print("Dataset split completed.")


def main():
    parser = argparse.ArgumentParser(
        description="Split video understanding dataset"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help="Random seed for reproducible splitting",
    )

    parser.add_argument(
        "--min-videos",
        type=int,
        default=DEFAULT_MIN_VIDEOS,
        help="Minimum number of real videos required",
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="Output directory for split datasets",
    )

    args = parser.parse_args()

    if args.min_videos < 3:
        parser.error("--min-videos must be at least 3")

    split_dataset(
        seed=args.seed,
        min_videos=args.min_videos,
        output_dir=args.output_dir,
    )


if __name__ == "__main__":
    main()
