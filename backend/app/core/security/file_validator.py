import re
import unicodedata
import mimetypes

from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core.config import settings


class FileValidator:
    
    ALLOWED_MIME_TYPES = {
        "mp4": {"video/mp4"},
        "mov": {"video/quicktime"},
        "webm": {"video/webm"},
    }
    
    SIGNATURES = {
        "mp4": (0, b"ftyp"),
        "mov": (0, b"ftyp"),
        "webm": (0, b"\x1a\x45\xdf\xa3"),
    }

    def __init__(
        self,
        allowed_extensions: set[str],
        max_file_size: int,
    ) -> None:
        self.allowed_extensions = {
            ext.lower().lstrip(".")
            for ext in allowed_extensions
        }
        self.max_file_size = max_file_size

    def validate_extension(self, filename: str) -> None:
        extension = Path(filename).suffix.lower().lstrip(".")

        if extension not in self.allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail=f"Unsupported file extension: {extension}",
            )

    async def validate_size(self, file: UploadFile) -> None:
        total_size = 0

        while chunk := await file.read(1024 * 1024):
            total_size += len(chunk)

            if total_size > self.max_file_size:
                await file.seek(0)

                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail="File size exceeds the allowed limit",
                )

        await file.seek(0)
    
    def sanitize_filename(self, filename: str) -> str:
        filename = unicodedata.normalize("NFKC", filename)

        filename = Path(filename).name

        filename = re.sub(
            r"[^a-zA-Z0-9._-]",
            "_",
            filename,
        )

        filename = filename.strip("._")

        if not filename:
            raise HTTPException(
                status_code=400,
                detail="Invalid filename",
            )
        
        return filename
    
    async def validate_content_type(self, file: UploadFile) -> None:
        extension = Path(file.filename).suffix.lower().lstrip(".")

        expected_types = self.ALLOWED_MIME_TYPES.get(extension, set())

        if file.content_type not in expected_types:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Unsupported media type",
            )
    
    async def validate_signature(self, file: UploadFile) -> None:
        extension = Path(file.filename).suffix.lower().lstrip(".")
        signature = self.SIGNATURES.get(extension)

        if signature is None:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Unsupported file signature",
            )

        offset, expected = signature

        await file.seek(offset)
        actual = await file.read(len(expected))
        await file.seek(0)

        if actual != expected:
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="File signature does not match extension",
            )

    async def validate(self, file: UploadFile) -> None:
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required",
            )

        self.validate_extension(file.filename)
        await self.validate_content_type(file)
        await self.validate_signature(file)
        await self.validate_size(file)
