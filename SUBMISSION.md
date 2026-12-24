# CollabDocs — Assessment Submission

## 1. Project Summary

CollabDocs is a lightweight collaborative document editor built with Python, Flask, SQLite, HTML, CSS, and JavaScript.

It supports authenticated document management, rich-text editing, document sharing, role-based permissions, file import, and document storage.

## 2. Implemented Features

- User registration, login, and authentication.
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

    python -m pytest -v

Verified automated tests:

1. Viewer cannot edit a document.
2. Unshared user cannot access a document.
3. Document content persists after saving and reopening.
4. User can create a document.
5. Owner can rename a document.
6. Owner can share a document.
7. Viewer cannot share a document.
8. Malicious HTML is sanitized.
9. User can register.
10. Duplicate registration is rejected.

Latest recorded result: 10 passed.

## 6. Architecture and AI Disclosure

See:

- ARCHITECTURE.md
- AI_WORKFLOW.md

## 7. Deployment

Live application URL:

https://collabdocs-v9md.onrender.com

GitHub repository:

https://github.com/elit-doings/collabdocs

Deployment status: LIVE — manually verified.

Live checks completed:

- User registration and login.
- Document creation and editing.
- Saving and reopening documents.
- Document sharing.
- Viewer read-only restriction.
- TXT file upload.

Database: SQLite.

Hosting note: The current Render deployment uses SQLite on the service filesystem. Render's free service filesystem is ephemeral, so database contents are not guaranteed to survive service restarts or redeployments. A persistent hosted database is a future improvement.

## 8. Walkthrough Video

Video URL: PENDING — to be added after recording.

## 9. Known Limitations

- Markdown imports are treated as text rather than rendered Markdown.
- Real-time simultaneous editing is not implemented.
- CSRF protection has not yet been implemented.
- SQLite on the current Render free service does not provide guaranteed durable storage.
- The application has been manually tested in a browser, but broader browser compatibility testing remains outstanding.

## 10. Final Notes

The project passed 10 automated tests in the Google Colab development environment.

The live Render deployment was also manually tested for registration, login, document creation, saving, reopening, sharing, viewer restrictions, and TXT file upload.

The walkthrough video remains pending.
