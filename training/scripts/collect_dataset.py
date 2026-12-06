
import argparse
import json
import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = PROJECT_ROOT.parent

# Backend analysis output directory
ANALYSIS_DIR = REPOSITORY_ROOT / "storage" / "analysis"

# Training raw dataset directory
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a JSON object")

    return data


def load_analysis_file(
    analysis_dir: Path,
    filename: str,
) -> dict[str, Any]:
    path = analysis_dir / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing analysis file: {path}")

    return load_json(path)


def normalize_video_id(video_id: str) -> str:
    normalized = re.sub(r"[^a-zA-Z0-9_-]", "_", video_id)

    if not normalized:
        raise ValueError("Invalid video ID")

    return normalized


def build_input(
    metadata: dict[str, Any],
    scenes: dict[str, Any],
    visual_analysis: dict[str, Any],
    transcription: dict[str, Any],
    intelligence: dict[str, Any],
) -> dict[str, Any]:
    """
    Build the training input from backend analysis artifacts.

    Keep the backend output structure intact where possible.
    """

    context = intelligence.get("context")

    if not isinstance(context, dict):
        context = {}

    timeline = context.get("timeline")

    if not isinstance(timeline, list) or not timeline:
        raise ValueError("intelligence.json does not contain context.timeline")

    return {
        "metadata": metadata,
        "scenes": scenes,
        "visual_analysis": visual_analysis,
        "transcription": transcription,
        "intelligence": intelligence,
        "context": context,
    }


def build_record(
    video_id: str,
    analysis_dir: Path,
) -> dict[str, Any]:
    metadata = load_analysis_file(analysis_dir, "metadata.json")
    scenes = load_analysis_file(analysis_dir, "scenes.json")
    visual_analysis = load_analysis_file(
        analysis_dir,
        "visual_analysis.json",
    )
    transcription = load_analysis_file(
        analysis_dir,
        "transcription.json",
    )
    intelligence = load_analysis_file(
        analysis_dir,
        "intelligence.json",
    )

    return {
        "source_video_id": video_id,
        "source_type": "real",
        "input": build_input(
            metadata=metadata,
            scenes=scenes,
            visual_analysis=visual_analysis,
            transcription=transcription,
            intelligence=intelligence,
        ),
        "annotation": {
            "status": "pending",
            "target": {},
            "notes": "",
        },
    }


def collect_video(
    video_id: str,
    overwrite: bool = False,
) -> Path:
    analysis_dir = ANALYSIS_DIR / video_id

    if not analysis_dir.exists():
        raise FileNotFoundError(
            f"Analysis directory not found: {analysis_dir}"
        )

    output_path = RAW_DIR / f"{normalize_video_id(video_id)}.json"

    if output_path.exists() and not overwrite:
        raise FileExistsError(
            f"Dataset already exists: {output_path}. "
            "Use --overwrite to replace it."
        )

    record = build_record(video_id, analysis_dir)

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            record,
            file,
            ensure_ascii=False,
            indent=2,
        )

    return output_path


def collect_all(overwrite: bool = False) -> None:
    if not ANALYSIS_DIR.exists():
        raise FileNotFoundError(
            f"Analysis directory not found: {ANALYSIS_DIR}"
        )

    analysis_dirs = sorted(
        path for path in ANALYSIS_DIR.iterdir()
        if path.is_dir()
    )

    collected = 0
    skipped = 0
    failed = 0

    for analysis_dir in analysis_dirs:
        try:
            output_path = collect_video(
                analysis_dir.name,
                overwrite=overwrite,
            )
            print(f"[COLLECTED] {analysis_dir.name} -> {output_path.name}")
            collected += 1

        except FileExistsError as exc:
            print(f"[SKIPPED] {exc}")
            skipped += 1

        except Exception as exc:
            print(f"[FAILED] {analysis_dir.name}: {exc}")
            failed += 1

    print("\nCollection summary")
    print(f"Collected: {collected}")
    print(f"Skipped:   {skipped}")
    print(f"Failed:    {failed}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Collect backend video analysis outputs for training."
    )

    parser.add_argument(
        "--video-id",
        type=str,
        help="Collect one video by its analysis directory ID.",
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Collect all available analysis directories.",
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing raw dataset records.",
    )

    args = parser.parse_args()

    if args.video_id:
        output_path = collect_video(
            args.video_id,
            overwrite=args.overwrite,
        )
        print(f"Collected: {output_path}")

    elif args.all:
        collect_all(overwrite=args.overwrite)

    else:
        parser.error("Specify either --video-id or --all.")


if __name__ == "__main__":
    main()
