"""
Upload service.

Handles everything that must happen to an uploaded dataset file *before*
it enters the ingestion pipeline:

    1. Extension validation
    2. Streaming file-size validation
    3. Unique stored filename generation
    4. Temporary-directory creation
    5. Persistent temporary upload

This service deliberately does NOT perform:

    - dataset parsing
    - dataframe loading
    - schema validation
    - compatibility checking
    - preprocessing
    - summary generation
    - quality scoring
    - visualization generation
    - AI processing

Those responsibilities belong to downstream ingestion services.

Large-dataset safety:

    UploadFile
        ↓
    extension check
        ↓
    streamed write
        ↓
    MAX_UPLOAD_SIZE_MB enforcement
        ↓
    SavedUpload
        ↓
    downstream ingestion pipeline

The upload service must remain independent from dataset contents so that
large files do not get loaded into memory before the validation stage.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import UploadFile
from pydantic import BaseModel

from app.core import constants
from app.core.config import settings
from app.schemas.request import DatasetUploadMetadata


# ============================================================================
# EXCEPTIONS
# ============================================================================


class UploadValidationError(Exception):
    """
    Raised when an uploaded file fails upload-level validation.

    Examples:

        - missing filename
        - missing extension
        - unsupported extension
        - maximum file-size exceeded
    """


class UploadPersistenceError(Exception):
    """
    Raised when the uploaded file cannot be persisted to disk.
    """


# ============================================================================
# RESPONSE MODEL
# ============================================================================


class SavedUpload(BaseModel):
    """
    Structured result of a successfully persisted dataset upload.
    """

    original_filename: str
    stored_filename: str
    stored_path: Path
    size_bytes: int
    content_type: str | None
    metadata: DatasetUploadMetadata | None


# ============================================================================
# EXTENSION VALIDATION
# ============================================================================


def _validate_extension(filename: str) -> str:
    """
    Validate that the uploaded file uses a supported dataset extension.

    Args:
        filename:
            Original filename supplied by the client.

    Returns:
        Lowercase extension including the leading dot.

    Raises:
        UploadValidationError:
            If the filename has no extension or the extension is unsupported.
    """

    extension = Path(filename).suffix.lower()

    if not extension:
        raise UploadValidationError(
            "Uploaded file has no extension."
        )

    if extension not in constants.SUPPORTED_DATASET_EXTENSIONS:

        allowed = ", ".join(
            sorted(
                constants.SUPPORTED_DATASET_EXTENSIONS
            )
        )

        raise UploadValidationError(
            f"Unsupported file extension '{extension}'. "
            f"Allowed: {allowed}."
        )

    return extension


# ============================================================================
# UNIQUE STORAGE NAME
# ============================================================================


def _generate_unique_filename(
    extension: str,
) -> str:
    """
    Generate a unique UUID-based stored filename.

    The original filename is intentionally not used as the storage filename
    to prevent collisions and path-related problems.

    Example:

        3f9c2e1a-....csv
    """

    return (
        f"{uuid.uuid4()}"
        f"{extension}"
    )


# ============================================================================
# UPLOAD DIRECTORY
# ============================================================================


def _ensure_upload_dir() -> Path:
    """
    Ensure the configured temporary upload directory exists.

    Returns:
        Configured upload directory as a Path.

    Raises:
        UploadPersistenceError:
            If the directory cannot be created or accessed.
    """

    upload_dir = Path(
        settings.TEMP_UPLOAD_DIR
    )

    try:
        upload_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    except OSError as exc:

        raise UploadPersistenceError(
            "Failed to prepare the temporary upload directory."
        ) from exc

    return upload_dir


# ============================================================================
# STREAMED FILE PERSISTENCE
# ============================================================================


async def _write_upload_to_disk(
    file: UploadFile,
    destination: Path,
) -> int:
    """
    Stream the incoming upload to disk while enforcing the configured
    maximum file size.

    IMPORTANT:

        The file is never loaded entirely into memory.

    Args:
        file:
            Incoming FastAPI UploadFile.

        destination:
            Full destination path.

    Returns:
        Number of bytes successfully written.

    Raises:
        UploadValidationError:
            If the uploaded file exceeds MAX_UPLOAD_SIZE_MB.

        UploadPersistenceError:
            If the upload cannot be written to disk.
    """

    total_bytes = 0

    # 1 MiB streaming chunks keep memory use bounded.
    chunk_size = 1024 * 1024

    max_size_bytes = (
        int(settings.MAX_UPLOAD_SIZE_MB)
        * 1024
        * 1024
    )

    try:

        with destination.open("wb") as buffer:

            while True:

                chunk = await file.read(
                    chunk_size
                )

                if not chunk:
                    break

                total_bytes += len(
                    chunk
                )

                # Enforce the limit BEFORE writing the oversized chunk.
                if total_bytes > max_size_bytes:

                    raise UploadValidationError(
                        "Uploaded file exceeds the maximum allowed size."
                    )

                buffer.write(
                    chunk
                )

    except UploadValidationError:

        # Remove any partially persisted oversized upload.
        destination.unlink(
            missing_ok=True
        )

        raise

    except OSError as exc:

        # Remove any partial upload after a filesystem failure.
        destination.unlink(
            missing_ok=True
        )

        raise UploadPersistenceError(
            f"Failed to write uploaded file to disk: {exc}"
        ) from exc

    finally:

        # Always release the underlying UploadFile resource.
        await file.close()

    return total_bytes


# ============================================================================
# PUBLIC UPLOAD ENTRY POINT
# ============================================================================


async def save_uploaded_dataset(
    file: UploadFile,
    metadata: DatasetUploadMetadata | None = None,
) -> SavedUpload:
    """
    Validate and persist an uploaded dataset file.

    This is the single upload-service entry point used by the API layer.

    Responsibilities:

        1. Validate filename.
        2. Validate extension.
        3. Generate collision-safe stored filename.
        4. Prepare temporary upload directory.
        5. Stream file to disk.
        6. Enforce MAX_UPLOAD_SIZE_MB.
        7. Return structured upload metadata.

    After this function succeeds, downstream ingestion services may safely
    consume the persisted file.

    This service does NOT inspect dataset contents.
    """

    # ------------------------------------------------------------------------
    # Filename validation
    # ------------------------------------------------------------------------

    if not file.filename:

        raise UploadValidationError(
            "Uploaded file has no filename."
        )

    # ------------------------------------------------------------------------
    # Extension validation
    # ------------------------------------------------------------------------

    extension = _validate_extension(
        file.filename
    )

    # ------------------------------------------------------------------------
    # Unique storage path
    # ------------------------------------------------------------------------

    stored_filename = _generate_unique_filename(
        extension
    )

    upload_dir = _ensure_upload_dir()

    destination = (
        upload_dir
        / stored_filename
    )

    # ------------------------------------------------------------------------
    # Stream + size validation
    # ------------------------------------------------------------------------

    size_bytes = await _write_upload_to_disk(
        file=file,
        destination=destination,
    )

    # ------------------------------------------------------------------------
    # Structured result
    # ------------------------------------------------------------------------

    return SavedUpload(
        original_filename=file.filename,
        stored_filename=stored_filename,
        stored_path=destination,
        size_bytes=size_bytes,
        content_type=file.content_type,
        metadata=metadata,
    )
