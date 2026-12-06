import argparse
import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
DATASET_DIR = PROJECT_ROOT / "data" / "datasets"

SYSTEM_PROMPT = """
당신은 영상 분석 데이터를 기반으로 영상의 의미와 시간적 흐름을 이해하는 AI입니다.

입력에는 영상 메타데이터와 시간순으로 정렬된 장면별 시각 정보 및 음성 전사가 포함됩니다.

다음 항목을 분석하세요.
1. 영상 전체 요약
2. 핵심 주제
3. 시간순 내러티브 흐름
4. 중요한 사건과 발생 시간
5. 전체적인 분위기
6. 주요 시청 대상
7. 음성과 시각 정보의 관계
8. 입력만으로 확인할 수 없는 불확실성

반드시 입력에 존재하는 근거를 바탕으로 분석하세요.
확인할 수 없는 인물, 장소, 사물의 세부 정보는 추측하지 마세요.
관찰된 사실과 추론을 구분하세요.
결과는 한국어 JSON으로만 반환하세요.
"""

def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    
    if not isinstance(data, dict):
        raise ValueError(f"{path.name}: root must be a JSON object")
    
    return data

def validate_record(data: dict[str, Any], path: Path) -> None:
    required_fields = (
        "source_video_id",
        "source_type",
        "input",
        "annotation",
    )

    for field in required_fields:
        if field not in data:
            raise ValueError(f"{path.name}: missing field '{field}'")
    
    input_data = data["input"]
    annotation = data["annotation"]

    if not isinstance(input_data, dict):
        raise ValueError(f"{path.name}: input must be an object")

    if not isinstance(input_data.get("metadata"), dict):
        raise ValueError(f"{path.name}: input.metadata must be an object")
    
    context = input_data.get("context")

    if not isinstance(context, dict):
        raise ValueError(f"{path.name}: input.context must be an object")
    
    timeline = context.get("timeline")

    if not isinstance(timeline, list) or not timeline:
        raise ValueError(f"{path.name}: context.timeline must be a non-empty list")

    if not isinstance(annotation, dict):
        raise ValueError(f"{path.name}: annotation must be an object")

    target = annotation.get("target")

    if not isinstance(target, dict) or not target:
        raise ValueError(f"{path.name}: annotation.target must be a non-empty object")

def build_messages(data: dict[str, Any]) -> dict[str, Any]:
    input_content = json.dumps(
        data["input"],
        ensure_ascii=False,
        separators=(",", ":"),
    )

    target_content = json.dumps(
        data["annotation"]["target"],
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return {
        "messages": [
            {
                "role": "system",
                "content": SYSTEM_PROMPT.strip(),
            },
            {
                "role": "user",
                "content": (
                    "다음은 분석 대상 영상의 메타데이터와 "
                    "시청각 분석 결과입니다.\n\n"
                    f"{input_content}"
                ),
            },
            {
                "role": "assistant",
                "content": target_content,
            },
        ]
    }


def convert_dataset(
    include_synthetic: bool = False,
    output_path: Path | None = None,
) -> None:
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"Raw data directory not found: {RAW_DIR}")

    raw_files = sorted(RAW_DIR.glob("*.json"))

    if not raw_files:
        raise ValueError(f"No JSON files found in {RAW_DIR}")

    converted = []
    skipped = []

    for path in raw_files:
        try:
            data = load_json(path)
            validate_record(data, path)

            source_type = data["source_type"]
            annotation_status = data["annotation"]["status"]

            is_real_completed = (
                source_type == "real"
                and annotation_status == "completed"
            )

            is_synthetic_preview = (
                include_synthetic
                and source_type == "synthetic"
                and annotation_status == "synthetic"
            )

            if not is_real_completed and not is_synthetic_preview:
                skipped.append(
                    f"{path.name}: "
                    f"source_type={source_type}, "
                    f"status={annotation_status}"
                )
                continue

            converted.append(build_messages(data))

        except (ValueError, json.JSONDecodeError) as exc:
            raise ValueError(f"Invalid dataset record: {exc}") from exc

    if output_path is None:
        filename = "preview.jsonl" if include_synthetic else "train.jsonl"
        output_path = DATASET_DIR / filename

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for record in converted:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print(f"Scanned: {len(raw_files)}")
    print(f"Converted: {len(converted)}")
    print(f"Skipped: {len(skipped)}")
    print(f"Output: {output_path}")

    for item in skipped:
        print(f"  Skipped - {item}")

    if not converted:
        print("No eligible records were found.")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert raw video annotations to MLX-LM JSONL."
    )

    parser.add_argument(
        "--include-synthetic",
        action="store_true",
        help="Include synthetic samples for pipeline preview only.",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Optional output JSONL path.",
    )

    args = parser.parse_args()

    convert_dataset(
        include_synthetic=args.include_synthetic,
        output_path=args.output,
    )


if __name__ == "__main__":
    main()


