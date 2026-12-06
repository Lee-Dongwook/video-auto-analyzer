from pathlib import Path


def validate_storage_path(
    storage_dir: Path,
    filename: str,
) -> Path:
    root = storage_dir.resolve()
    target = (root / filename).resolve()

    if not target.is_relative_to(root):
        raise ValueError("Invalid storage path")

    return target
