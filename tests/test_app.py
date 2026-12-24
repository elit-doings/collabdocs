
import sys
import sqlite3
import pytest

sys.path.insert(0, "/content/collabdocs")

import app as application
from werkzeug.security import generate_password_hash


@pytest.fixture
def client(tmp_path, monkeypatch):
    database_path = str(tmp_path / "test.db")

    monkeypatch.setattr(
        application.database,
        "DATABASE_PATH",
        database_path
    )

    connection = sqlite3.connect(database_path)

    connection.executescript("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT DEFAULT '',
            owner_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(owner_id) REFERENCES users(id)
        );

        CREATE TABLE document_shares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            permission TEXT CHECK(permission IN ('viewer', 'editor')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(document_id, user_id),
            FOREIGN KEY(document_id) REFERENCES documents(id),
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
    """)

    connection.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (
        "Victor",
        "victor@test.com",
        generate_password_hash("VictorTest2026!")
    ))

    connection.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (
        "Sarah",
        "sarah@test.com",
        generate_password_hash("SarahTest2026!")
    ))

    connection.execute("""
        INSERT INTO documents (title, owner_id)
        VALUES (?, ?)
    """, ("Test Document", 1))

    connection.execute("""
        INSERT INTO document_shares
        (document_id, user_id, permission)
        VALUES (?, ?, ?)
    """, (1, 2, "viewer"))

    connection.commit()
    connection.close()

    application.app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret"
    )

    with application.app.test_client() as test_client:
        yield test_client


def test_viewer_cannot_edit_document(client):
    login = client.post(
        "/login",
        data={
            "email": "sarah@test.com",
            "password": "SarahTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/api/documents/1/save",
        json={"content": "<p>Unauthorized edit</p>"}
    )

    assert response.status_code == 403
    assert "not permitted" in response.json["error"]

def test_unshared_user_cannot_access_document(client):
    connection = application.database.get_connection()

    connection.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (
        "Unauthorized User",
        "outsider@test.com",
        generate_password_hash("OutsiderTest2026!")
    ))

    connection.commit()
    connection.close()

    login = client.post(
        "/login",
        data={
            "email": "outsider@test.com",
            "password": "OutsiderTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.get("/documents/1")

    assert response.status_code == 404

def test_document_content_persists(client):
    login = client.post(
        "/login",
        data={
            "email": "victor@test.com",
            "password": "VictorTest2026!"
        }
    )

    assert login.status_code == 302

    saved_content = "<h1>Persistent Document</h1><p>Saved successfully.</p>"

    save_response = client.post(
        "/api/documents/1/save",
        json={"content": saved_content}
    )

    assert save_response.status_code == 200

    reopen_response = client.get("/documents/1")

    assert reopen_response.status_code == 200
    assert b"Persistent Document" in reopen_response.data
    assert b"Saved successfully." in reopen_response.data

def test_user_can_create_document(client):
    login = client.post(
        "/login",
        data={
            "email": "victor@test.com",
            "password": "VictorTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/documents/new",
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Untitled document" in response.data

    connection = application.database.get_connection()

    document = connection.execute("""
        SELECT title, owner_id
        FROM documents
        WHERE title = 'Untitled document'
    """).fetchone()

    connection.close()

    assert document is not None
    assert document["owner_id"] == 1

def test_owner_can_rename_document(client):
    login = client.post(
        "/login",
        data={
            "email": "victor@test.com",
            "password": "VictorTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/documents/1/rename",
        data={"title": "Engineering Assessment"},
        follow_redirects=True
    )

    assert response.status_code == 200

    connection = application.database.get_connection()

    document = connection.execute(
        "SELECT title FROM documents WHERE id = 1"
    ).fetchone()

    connection.close()

    assert document["title"] == "Engineering Assessment"

def test_owner_can_share_document(client):
    login = client.post(
        "/login",
        data={
            "email": "victor@test.com",
            "password": "VictorTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/documents/1/share",
        data={
            "email": "sarah@test.com",
            "permission": "editor"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    connection = application.database.get_connection()

    share = connection.execute("""
        SELECT permission
        FROM document_shares
        WHERE document_id = 1 AND user_id = 2
    """).fetchone()

    connection.close()

    assert share is not None
    assert share["permission"] == "editor"

def test_viewer_cannot_share_document(client):
    login = client.post(
        "/login",
        data={
            "email": "sarah@test.com",
            "password": "SarahTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/documents/1/share",
        data={
            "email": "victor@test.com",
            "permission": "editor"
        }
    )

    assert response.status_code == 403

def test_malicious_html_is_sanitized(client):
    login = client.post(
        "/login",
        data={
            "email": "victor@test.com",
            "password": "VictorTest2026!"
        }
    )

    assert login.status_code == 302

    response = client.post(
        "/api/documents/1/save",
        json={
            "content": (
                "<h1>Safe heading</h1>"
                "<script>alert('attack')</script>"
                "<p>Safe paragraph</p>"
            )
        }
    )

    assert response.status_code == 200

    connection = application.database.get_connection()

    document = connection.execute(
        "SELECT content FROM documents WHERE id = 1"
    ).fetchone()

    connection.close()

    assert "<script>" not in document["content"]
    assert "Safe heading" in document["content"]
    assert "Safe paragraph" in document["content"]


def test_user_can_register(client):
    response = client.post(
        "/register",
        data={
            "name": "New User",
            "email": "newuser@example.com",
            "password": "SecurePass2026!"
        },
        follow_redirects=True
    )

    assert response.status_code == 200
    assert b"Sign in" in response.data


def test_duplicate_registration_is_rejected(client):
    client.post(
        "/register",
        data={
            "name": "New User",
            "email": "newuser@example.com",
            "password": "SecurePass2026!"
        }
    )

    response = client.post(
        "/register",
        data={
            "name": "Another User",
            "email": "newuser@example.com",
            "password": "AnotherPass2026!"
        },
        follow_redirects=True
    )

    assert b"already exists" in response.data
