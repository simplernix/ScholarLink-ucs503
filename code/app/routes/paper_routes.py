import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.db import get_db
from app.core.deps import get_current_user
from app.core.exceptions import PaperFileMissingError, PaperNotFoundError, PaperTaggingError
from app.core.storage import UploadStorage
from app.models.user import User
from app.repositories.paper_repository import PaperRepository
from app.repositories.topic_repository import TopicRepository
from app.repositories.user_repository import UserRepository
from app.schemas.paper import PaperOut, PaperSummary, paper_to_out, paper_to_summary
from app.services.groq_service import GroqService
from app.services.paper_service import PaperService

router = APIRouter(prefix="/papers", tags=["papers"])


def get_paper_service(db: Session = Depends(get_db)) -> PaperService:
    # Read settings.UPLOAD_DIR at call time so tests can point it
    # at a temporary directory.
    storage = UploadStorage(settings.UPLOAD_DIR)

    return PaperService(
        paper_repository=PaperRepository(db),
        user_repository=UserRepository(db),
        topic_repository=TopicRepository(db),
        storage=storage,
        groq_service=GroqService(),
    )


def _parse_co_author_ids(raw: str | None) -> list[uuid.UUID]:
    if not raw:
        return []
    ids: list[uuid.UUID] = []
    for chunk in raw.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        try:
            ids.append(uuid.UUID(chunk))
        except ValueError:
            continue  # ignore malformed ids rather than failing the whole upload
    return ids


@router.post("", response_model=PaperOut, status_code=status.HTTP_201_CREATED)
def upload_paper(
    title: str = Form(...),
    abstract: str = Form(...),
    co_author_ids: str | None = Form(None, description="Comma-separated user UUIDs"),
    file: UploadFile = File(...),
    generate_topics: bool = Form(True),
    current_user: User = Depends(get_current_user),
    paper_service: PaperService = Depends(get_paper_service),
):
    file_bytes = file.file.read()
    paper = paper_service.create_paper(
        uploader=current_user,
        title=title,
        abstract=abstract,
        filename=file.filename,
        file_bytes=file_bytes,
        co_author_ids=_parse_co_author_ids(co_author_ids),
    )
    if not generate_topics or paper.topic_links:
        return paper_to_out(paper)
    if not paper_service.groq.is_configured:
        return paper_to_out(paper, tagging_error="AI tagging requires a Groq API key.")
    try:
        return paper_to_out(paper_service.extract_text(paper.id))
    except (PaperTaggingError, PaperFileMissingError) as exc:
        return paper_to_out(paper, tagging_error=str(exc))


@router.get("", response_model=list[PaperSummary])
def list_my_papers(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return [paper_to_summary(paper) for paper in PaperRepository(db).list_by_uploader(current_user.id)]


@router.get("/{paper_id}", response_model=PaperOut)
def get_paper(
    paper_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    paper = PaperRepository(db).get_by_id(paper_id)
    if paper is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found")
    return paper_to_out(paper)


@router.post("/{paper_id}/extract-text", response_model=PaperOut)
def extract_text(
    paper_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    paper_service: PaperService = Depends(get_paper_service),
):
    paper = paper_service.papers.get_by_id(paper_id)
    if paper is None or paper.uploaded_by_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paper not found")
    try:
        return paper_to_out(paper_service.extract_text(paper_id))
    except PaperTaggingError as exc:
        return paper_to_out(paper, tagging_error=str(exc))
    except PaperNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except PaperFileMissingError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
