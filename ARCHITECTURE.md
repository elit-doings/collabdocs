# CollabDocs Architecture

## 1. Overview

CollabDocs uses a lightweight client-server architecture built with Flask and SQLite.

## 2. Main Components

### Presentation Layer
- HTML templates render the dashboard, login page, and document editor.
- CSS provides application styling.
- JavaScript handles rich-text editing and asynchronous document saving.

### Application Layer
- `app.py` defines HTTP routes and coordinates application behavior.
- Flask sessions identify authenticated users.
- Authorization checks control access to documents.

### Data Layer
- `database.py` contains SQLite database operations.
- `users` stores account information and password hashes.
- `documents` stores document titles and content.
- `document_shares` stores collaborator permissions.

## 3. Document Access Model

Three access roles are supported:

| Role | Read | Edit | Rename | Share |
|---|---|---|---|---|
| Owner | Yes | Yes | Yes | Yes |
| Editor | Yes | Yes | No | No |
| Viewer | Yes | No | No | No |

The application checks permissions on the server, not only in the user interface.

## 4. Document Save Flow

1. The user edits document content in the browser.
2. JavaScript sends the content to the Flask save endpoint.
3. Flask identifies the authenticated user.
4. The database layer checks ownership or editor permission.
5. Bleach sanitizes submitted HTML.
6. Approved content is saved to SQLite.
7. The server returns a success or error response.

## 5. Security Controls

- Werkzeug password hashing.
- Authenticated user sessions.
- Server-side authorization.
- HTML allowlist sanitization with Bleach.
- Environment-based Flask secret configuration.
- Foreign-key relationships and database constraints.

## 6. Current Design Limitations

- SQLite is suitable for this lightweight assessment but is not a distributed collaboration database.
- Simultaneous live editing and real-time cursor synchronization are not implemented.
- Markdown files are imported as text.
- A production deployment requires appropriate persistent database storage.
- CSRF protection and additional production security hardening remain necessary.

## 7. Future Improvements

- PostgreSQL for hosted multi-user persistence.
- WebSocket-based live collaboration.
- Document version history.
- CSRF protection.
- Richer file import and export.
- Expanded integration and browser tests.
