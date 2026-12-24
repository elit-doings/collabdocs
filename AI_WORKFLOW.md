# AI Workflow Disclosure

## 1. AI Assistance

ChatGPT was used as an engineering assistant during development of CollabDocs.

Assistance included:
- Breaking the assessment into manageable implementation stages.
- Explaining Flask routes and database operations.
- Suggesting SQLite schema structures.
- Helping design authentication and document-sharing workflows.
- Reviewing authorization and security test ideas.
- Helping prepare project documentation.

## 2. Human Engineering Decisions

The implementation was developed and tested incrementally.

I reviewed suggested code, ran it in Google Colab, inspected errors, and corrected issues before proceeding.

Examples of engineering decisions and corrections:

- Corrected a sharing test that referenced a user who did not exist in that test's isolated database fixture.
- Added database initialization so the application can create its tables at startup.
- Replaced the predictable development secret fallback with environment-based configuration.
- Added automated tests for unauthorized access, viewer restrictions, document persistence, creation, renaming, sharing, and HTML sanitization.

## 3. Verification

The application was tested using:
- Flask's test client.
- SQLite database queries.
- Pytest automated tests.
- Manual checks of document creation, saving, reopening, sharing, and file import.

At the time of writing, eight automated tests passed.

## 4. AI Limitations

AI-generated suggestions were not treated as proof that a feature worked.

Code was executed and checked in the development environment. Failed tests were investigated rather than reported as successful.

## 5. Remaining Work

Further work is required for:
- Production deployment.
- Persistent hosted database configuration.
- CSRF protection.
- Real-browser validation.
- Additional tests for registration, uploads, and formatting.
