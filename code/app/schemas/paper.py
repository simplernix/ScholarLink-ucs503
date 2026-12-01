import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.core.enums import PaperStatus


class UserSummary(BaseModel):
    id: uuid.UUID
    full_name: str
    email: str

    model_config = {"from_attributes": True}


class PaperSummary(BaseModel):
    id: uuid.UUID
    title: str
    abstract: str
    status: PaperStatus
    uploaded_by_id: uuid.UUID
    authors: list[UserSummary]
    created_at: datetime
    topics: list[str]


class PaperOut(PaperSummary):
    file_storage_key: str | None
    extracted_text: str | None
    tagging_error: str | None = None

    model_config = {"from_attributes": True}


def paper_to_summary(paper) -> PaperSummary:
    sorted_links = sorted(paper.authors, key=lambda link: link.author_order)
    return PaperSummary(
        id=paper.id,
        title=paper.title,
        abstract=paper.abstract,
        status=paper.status,
        uploaded_by_id=paper.uploaded_by_id,
        authors=[UserSummary.model_validate(link.user) for link in sorted_links],
        created_at=paper.created_at,
        topics=sorted((link.topic.name for link in paper.topic_links), key=str.casefold),
    )


def paper_to_out(paper, tagging_error: str | None = None) -> PaperOut:
    return PaperOut(
        **paper_to_summary(paper).model_dump(),
        file_storage_key=paper.file_storage_key,
        extracted_text=paper.extracted_text,
        tagging_error=tagging_error,
    )


class PaperCreateForm(BaseModel):
    """Not used directly as a FastAPI body (the endpoint takes multipart
    form fields since a file is involved) -- documents the shape for
    reference and for any future JSON-only client."""

    title: str = Field(min_length=1, max_length=500)
    abstract: str = Field(min_length=1)
    co_author_ids: list[uuid.UUID] = Field(default_factory=list)
