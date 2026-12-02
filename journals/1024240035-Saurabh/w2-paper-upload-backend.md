# Week 2 : Paper Upload Backend

# Goal

Allow a logged-in user to upload a research paper (title,
abstract, PDF) with optional co-authors, without losing data
or creating duplicates.

## Relevant Context

The backend follows a Route → Service → Repository split:

``` text
paper_routes.py  →  PaperService  →  PaperRepository / UserRepository
   (HTTP only)      (business logic)      (database only)
```

The endpoint is `POST /papers` and takes
`multipart/form-data`, because it carries a file.

## What I Built

- **UUID-based storage.** `UploadStorage.save()` writes each
  file as `<uuid4>.pdf` and throws away the original filename,
  so two files with the same name can never overwrite each
  other.
- **Authors.** The uploader is always linked as author `#0`.
  Co-authors (sent as a comma-separated `co_author_ids` field)
  are linked only if they already exist as users; unknown or
  malformed ids are skipped instead of failing the upload.
- **Duplicate prevention.** If the same user uploads the same
  title within 10 seconds, the existing paper is returned and
  the file is not saved again.
- **PDF text extraction.** `extract_pdf_text()` uses PyMuPDF
  (`fitz`) and raises a clear `ValueError` for unreadable or
  password-protected files.

## Key Observation

The frontend disables the submit button while a request is in
flight, but that alone is not enough: a slow network can still
let a second request through. The check has to exist on the
server too, and it has to run *before* the file is written, or
a double click leaves an orphaned file on disk.

## Solution

``` python
existing = self.papers.find_recent_by_uploader_and_title(
    uploader.id, title, dedupe_window_seconds
)
if existing is not None:
    return existing

storage_key = self.storage.save(file_bytes, filename)
```

**Because**

Returning the existing record makes the endpoint safe to
repeat: sending the same request twice gives the same result
as sending it once.
