
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.path.join(
    BASE_DIR, "instance", "collabdocs.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def create_document(owner_id, title="Untitled document"):
    title = title.strip()

    if not title:
        raise ValueError("Document title cannot be empty.")

    connection = get_connection()

    cursor = connection.execute("""
        INSERT INTO documents (title, content, owner_id)
        VALUES (?, '', ?)
    """, (title, owner_id))

    document_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return document_id


def get_document_for_user(document_id, user_id):
    connection = get_connection()

    document = connection.execute("""
        SELECT
            d.*,
            CASE
                WHEN d.owner_id = ? THEN 'owner'
                ELSE s.permission
            END AS access_role
        FROM documents d
        LEFT JOIN document_shares s
            ON d.id = s.document_id
            AND s.user_id = ?
        WHERE d.id = ?
          AND (d.owner_id = ? OR s.user_id = ?)
    """, (
        user_id, user_id, document_id,
        user_id, user_id
    )).fetchone()

    connection.close()

    return dict(document) if document else None


def list_documents_for_user(user_id):
    connection = get_connection()

    documents = connection.execute("""
        SELECT
            d.id,
            d.title,
            d.owner_id,
            d.updated_at,
            CASE
                WHEN d.owner_id = ? THEN 'owned'
                ELSE 'shared'
            END AS document_type
        FROM documents d
        LEFT JOIN document_shares s
            ON d.id = s.document_id
            AND s.user_id = ?
        WHERE d.owner_id = ? OR s.user_id = ?
        ORDER BY d.updated_at DESC
    """, (
        user_id, user_id, user_id, user_id
    )).fetchall()

    connection.close()

    return [dict(document) for document in documents]


def rename_document(document_id, user_id, new_title):
    new_title = new_title.strip()

    if not new_title:
        raise ValueError("Document title cannot be empty.")

    connection = get_connection()

    cursor = connection.execute("""
        UPDATE documents
        SET title = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
          AND owner_id = ?
    """, (new_title, document_id, user_id))

    connection.commit()
    updated = cursor.rowcount == 1
    connection.close()

    return updated


def save_document(document_id, user_id, content):
    connection = get_connection()

    cursor = connection.execute("""
        UPDATE documents
        SET content = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
          AND (
              owner_id = ?
              OR EXISTS (
                  SELECT 1
                  FROM document_shares
                  WHERE document_id = ?
                    AND user_id = ?
                    AND permission = 'editor'
              )
          )
    """, (
        content, document_id, user_id,
        document_id, user_id
    ))

    connection.commit()
    saved = cursor.rowcount == 1
    connection.close()

    return saved


print("CollabDocs database module created.")

def share_document(document_id, owner_id, recipient_email, permission="viewer"):
    if permission not in ("viewer", "editor"):
        raise ValueError("Permission must be viewer or editor.")

    connection = get_connection()

    document = connection.execute(
        "SELECT owner_id FROM documents WHERE id = ?",
        (document_id,)
    ).fetchone()

    if not document or document["owner_id"] != owner_id:
        connection.close()
        return False

    recipient = connection.execute(
        "SELECT id FROM users WHERE email = ?",
        (recipient_email.strip().lower(),)
    ).fetchone()

    if not recipient or recipient["id"] == owner_id:
        connection.close()
        return False

    connection.execute("""
        INSERT INTO document_shares (document_id, user_id, permission)
        VALUES (?, ?, ?)
        ON CONFLICT(document_id, user_id)
        DO UPDATE SET permission = excluded.permission
    """, (document_id, recipient["id"], permission))

    connection.commit()
    connection.close()

    return True


def list_document_shares(document_id, owner_id):
    connection = get_connection()

    document = connection.execute("""
        SELECT id FROM documents
        WHERE id = ? AND owner_id = ?
    """, (document_id, owner_id)).fetchone()

    if not document:
        connection.close()
        return []

    shares = connection.execute("""
        SELECT u.name, u.email, s.permission
        FROM document_shares s
        JOIN users u ON u.id = s.user_id
        WHERE s.document_id = ?
    """, (document_id,)).fetchall()

    connection.close()

    return [dict(share) for share in shares]

from werkzeug.security import generate_password_hash, check_password_hash


def create_user(name, email, password):
    name = name.strip()
    email = email.strip().lower()

    if not name or not email or len(password) < 8:
        raise ValueError("Name, email and a password of at least 8 characters are required.")

    connection = get_connection()

    try:
        cursor = connection.execute("""
            INSERT INTO users (name, email, password_hash)
            VALUES (?, ?, ?)
        """, (
            name,
            email,
            generate_password_hash(password)
        ))

        connection.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        return None

    finally:
        connection.close()


def authenticate_user(email, password):
    connection = get_connection()

    user = connection.execute("""
        SELECT id, name, email, password_hash
        FROM users
        WHERE email = ?
    """, (email.strip().lower(),)).fetchone()

    connection.close()

    if user and check_password_hash(user["password_hash"], password):
        return {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }

    return None

def init_db():
    """Create the database tables if they do not already exist."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    connection = get_connection()

    connection.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT DEFAULT '',
            owner_id INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (owner_id) REFERENCES users(id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS document_shares (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            permission TEXT NOT NULL
                CHECK (permission IN ('viewer', 'editor')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(document_id, user_id),
            FOREIGN KEY (document_id) REFERENCES documents(id)
                ON DELETE CASCADE,
            FOREIGN KEY (user_id) REFERENCES users(id)
                ON DELETE CASCADE
        );
    """)

    connection.commit()
    connection.close()
