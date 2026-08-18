"""
Pydantic request schemas for the AquaLink dataset ingestion pipeline.

These models define the shape of incoming request payloads consumed by
the API layer and passed to services. Binary file uploads are handled
separately via FastAPI ``UploadFile`` and are not included here.
"""

from fastapi import Form
from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Dataset ingestion request schemas
# ---------------------------------------------------------------------------


class DatasetUploadMetadata(BaseModel):
    """
    Optional metadata submitted alongside a dataset file during upload.

    Intended for use with multipart form fields in the API layer, where
    the dataset file is received as ``UploadFile`` and these fields are
    parsed into this schema before being forwarded to services.
    """

    model_config = ConfigDict(extra="forbid")

    researcher_id: str | None = Field(
        default=None,
        description="Identifier of the researcher submitting the dataset.",
        examples=["researcher-001"],
    )
    dataset_name: str | None = Field(
        default=None,
        description="Human-readable name assigned to the uploaded dataset.",
        examples=["Coral Reef Survey 2026"],
    )
    description: str | None = Field(
        default=None,
        description="Optional summary describing the dataset contents or purpose.",
        examples=["Water temperature and species count samples from Site A."],
    )

    @classmethod
    def as_form(
        cls,
        researcher_id: str | None = Form(
            default=None,
            description="Identifier of the researcher submitting the dataset.",
        ),
        dataset_name: str | None = Form(
            default=None,
            description="Human-readable name assigned to the uploaded dataset.",
        ),
        description: str | None = Form(
            default=None,
            description="Optional summary describing the dataset contents or purpose.",
        ),
    ) -> "DatasetUploadMetadata":
        """
        Construct a ``DatasetUploadMetadata`` instance from multipart/form-data.

        Enables this schema to be used as a FastAPI dependency for endpoints
        that accept the dataset file and its metadata as separate multipart
        form fields, e.g.:
            metadata: DatasetUploadMetadata = Depends(DatasetUploadMetadata.as_form)
        """
        return cls(
            researcher_id=researcher_id,
            dataset_name=dataset_name,
            description=description,
        )