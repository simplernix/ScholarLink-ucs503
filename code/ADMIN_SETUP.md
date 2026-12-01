# ScholarLink admin portal — local testing

From the extracted project, open a terminal in `code` (Windows PowerShell).

1. `Copy-Item .env.example .env` (only if .env does not already exist). Set a unique JWT secret in .env. Groq is only needed for AI paper processing.
2. Start Docker Desktop, then run `docker compose up -d --build`. Wait for the API at http://localhost:8000/docs.
3. Run `docker compose exec api python -m scripts.create_admin` and enter your own email, name and password. If the email already exists, choose another. No default admin credentials are shipped.
4. In another terminal, run `cd code/frontend` from the project root, then `npm ci` and `npm run dev`.
5. Open http://localhost:5173 and sign in with the admin account. Normal students and professors still use the existing login/registration page.

## Acceptance checklist
- Register a student and professor through the normal registration page; sign in as admin.
- Confirm real account totals and role counts; search and filter accounts.
- Open Verification Requests, review email affiliation, verify a student and check the count changes.
- Deactivate a test account, confirm its login fails, then reactivate and confirm login works.
- Check refresh, empty search, pagination (with >10 users), sign out, and narrow browser width.
- Verify a student token cannot access GET /admin/users and public registration cannot create admins.

## Scope and limitations
Admin portal includes live account management, verification, deactivation, reactivation and profile. Pending means active unverified non-admin accounts, not a separate request entity. Verification is a manual admin decision, not automated proof of affiliation. Admin accounts are protected from mutations in the UI; existing backend admin-to-admin actions are unchanged. User lists are loaded in full and paginated client-side, suitable for the coursework scale. Research paper moderation was optional and is not included. Existing researcher mock pages remain unchanged. No schema migration is needed beyond the original migrations.

Python syntax compilation passed. Full backend tests and frontend build could not be completed in the packaging environment; install dependencies and perform the above checks locally. The original root pyproject.toml is invalid; use `python -m pytest -c /dev/null` on Unix or `python -m pytest -c pytest.ini` from code on Windows (included config).
