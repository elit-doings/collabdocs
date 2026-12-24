# CollabDocs — Assessment Submission

## 1. Project Summary

CollabDocs is a lightweight collaborative document editor built with Python, Flask, SQLite, HTML, CSS, and JavaScript.

It supports authenticated document management, rich-text editing, document sharing, role-based permissions, file import, and persistent document storage.

## 2. Implemented Features

- User login and authentication.
- Document creation and renaming.
- Rich-text document editing.
- Document saving and reopening.
- TXT and Markdown file import.
- Document sharing with registered users.
- Owner, editor, and viewer access roles.
- Server-side authorization.
- HTML sanitization.
- Automatic SQLite schema initialization.

## 3. Technology Stack

- Python
- Flask
- SQLite
- HTML, CSS, JavaScript
- Bleach
- Werkzeug
- Pytest
- Gunicorn

## 4. Installation

Install dependencies:

    pip install -r requirements.txt

Set the Flask secret key:

    export SECRET_KEY="your-long-random-secret"

Start the application:

    python app.py

Open:

    http://127.0.0.1:5000

## 5. Automated Testing

Command:

    pytest -v

Verified tests:

1. Viewer cannot edit a document.
2. Unshared user cannot access a document.
3. Document content persists after saving and reopening.
4. User can create a document.
5. Owner can rename a document.
6. Owner can share a document.
7. Viewer cannot share a document.
8. Malicious HTML is sanitized.

Latest recorded result: 8 passed.

## 6. Architecture and AI Disclosure

See:

- ARCHITECTURE.md
- AI_WORKFLOW.md

## 7. Deployment

Live application URL: PENDING

Production database: PENDING

Deployment status: NOT YET VERIFIED

## 8. Walkthrough Video

Video URL: PENDING

## 9. Known Limitations

- Markdown imports are treated as text rather than rendered Markdown.
- Real-time simultaneous editing is not implemented.
- CSRF protection still needs implementation.
- Production database persistence needs configuration.
- Real-browser testing and hosted deployment remain outstanding.

## 10. Final Notes

The current implementation has passed eight automated tests in the Google Colab development environment.

Deployment, hosted database persistence, and the walkthrough video must be completed and verified before final submission.
