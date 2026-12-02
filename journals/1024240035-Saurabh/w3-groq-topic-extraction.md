# Week 3 : Scanning Papers for Topics with Groq

# Goal

After a paper is uploaded, read its text and tag it with
3 to 8 research topics so other researchers can find it.

## Relevant Context

Flow inside `PaperService.extract_text()`:

``` text
stored PDF → extract_pdf_text() → GroqService.extract_topics()
           → normalise names → TopicRepository.add_paper_topics()
           → paper.status = PUBLISHED
```

The API key is read from `.env` (`GROQ_API_KEY`) through the
central `settings` object, never hardcoded.

## What I Built

- **Structured output.** The Groq request uses a strict JSON
  schema (`{"topics": [string, ...]}`), so the reply can be
  parsed directly instead of scraping free text.
- **Prompt-injection guard.** The system prompt tells the model
  to treat the paper as document content and ignore any
  instructions inside it, since uploaded PDFs are untrusted
  input.
- **Input limit.** Only the first 24,000 characters are sent
  (`MAX_PAPER_CHARACTERS`), with a 20 second timeout and no
  automatic retries.
- **Clean-up of results.** Topics are trimmed, empty or overly
  long ones are dropped, and at most 8 are kept. Names are
  de-duplicated case-insensitively.
- **Safe saving.** `add_paper_topics()` locks the paper row
  (`with_for_update`), reuses an existing topic when the
  normalised name matches, and handles two uploads creating
  the same new topic at the same time by catching
  `IntegrityError` inside a nested transaction.

## Key Observation

Groq can fail (no key, timeout, bad output), and that should
not make the upload fail. The PDF is already saved, so the
paper is returned with a `tagging_error` message and tagging
can be retried through `POST /papers/{id}/extract-text`.

## Solution

``` python
try:
    return paper_to_out(paper_service.extract_text(paper.id))
except (PaperTaggingError, PaperFileMissingError) as exc:
    return paper_to_out(paper, tagging_error=str(exc))
```

**Because**

Tagging is an enhancement, not part of saving the paper.
Separating the two means a Groq outage never loses a user's
upload, and re-running tagging only updates links that are
missing, so it does not create duplicate topics.
