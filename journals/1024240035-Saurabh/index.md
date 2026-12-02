# Vidya’s Journal

Roll No. 1024030xxx
Name: Vidya Vaidyanathan

**Project:** ScholarLink : backend for paper upload, AI topic
tagging and messaging (FastAPI, PostgreSQL, Groq).

## Weekly Summary

### Week 1 – Backend Foundation and PostgreSQL Setup
- Set up the FastAPI backend with a Route → Service → Repository layout.
- Configured PostgreSQL with Docker Compose, SQLAlchemy and Alembic migrations.
- Modelled the core entities (users, papers, authors, topics) in the database.
- Resolved two common PostgreSQL setup problems (connection refused, enum type already exists).

### Week 2 – Research Paper Upload API
- Developed the `POST /papers` endpoint accepting title, abstract, PDF and co-author ids.
- Stored uploaded PDFs under UUID-based filenames so uploads never collide.
- Linked the uploader and existing co-authors to each paper.
- Added server-side duplicate submission prevention for repeated uploads.

### Week 3 – PDF Text Extraction and Groq Topic Scanning
- Extracted text from uploaded PDFs using PyMuPDF.
- Integrated the Groq API to scan paper text and generate research topics.
- Normalised and de-duplicated topics before saving them against the paper.
- Moved papers from `Processing` to `Published` once tagging succeeded.

### Week 4 – Messaging Backend
- Created the `messages` table with a new Alembic migration and composite indexes.
- Developed endpoints to list contacts, read a conversation and send a message.
- Added validation for empty or oversized messages, self-messaging and inactive recipients.
- Protected all messaging routes with JWT authentication.

### Week 5 – Error Handling and Final Integration
- Made Groq failures non-fatal: the paper still uploads and a tagging error is returned.
- Added clear errors for missing API key, unreadable PDFs and PDFs without text.
- Kept secrets in `.env` and configuration in one `settings` object.
- Prepared the backend for integration with the frontend and final testing.

## Detailed Entries

+  [W1 : Order of flags in compilation
   command](./w1-ticket-resolution.md)
+  [W1 : Two common problems setting up PostgreSQL](./w1-postgresql-setup-issues.md)
+  [W2 : Paper upload backend](./w2-paper-upload-backend.md)
+  [W3 : Scanning papers for topics with Groq](./w3-groq-topic-extraction.md)
+  [W4 : Messaging backend](./w4-messaging-backend.md)
