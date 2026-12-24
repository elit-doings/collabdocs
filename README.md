# CollabDocs

A lightweight collaborative document editor built with Python, Flask, and SQLite.

## Project Overview

CollabDocs allows users to create, edit, save, rename, import, and share documents with other registered users.

The application includes role-based document permissions, authenticated sessions, and HTML sanitization.

## Features
- User registration and login with hashed passwords
- Duplicate email protection

- User registration and login.
- Create and rename documents.
- Rich-text editing with formatting controls.
- Save and reopen documents.
- Import TXT and Markdown files (Markdown is currently imported as text).
- Share documents with registered users.
- Owner, editor, and viewer permissions.
- Document access authorization.
- HTML sanitization using Bleach.
- SQLite data persistence.

## Technology Stack

- Python
- Flask
- SQLite
- HTML and CSS
- JavaScript
- Bleach
- Pytest
- Gunicorn

## Project Structure

```text
collabdocs/
├── app.py
├── config.py
├── database.py
├── requirements.txt
├── Procfile
├── README.md
├── ARCHITECTURE.md
├── AI_WORKFLOW.md
├── SUBMISSION.md
├── tests/
├── templates/
└── static/
