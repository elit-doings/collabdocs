
import os
import sqlite3
import bleach

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)

import database


app = Flask(__name__)

app.config.from_object("config.Config")

# Allowed formatting tags for document content
ALLOWED_TAGS = [
    "p", "br", "h1", "h2", "h3",
    "strong", "b", "em", "i", "u",
    "ul", "ol", "li", "blockquote"
]


def current_user():
    """Return the logged-in user, or None."""
    user_id = session.get("user_id")

    if not user_id:
        return None

    connection = database.get_connection()

    user = connection.execute(
        "SELECT id, name, email FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    connection.close()

    return dict(user) if user else None


@app.route("/")
def home():
    if current_user():
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))




@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")

        try:
            user_id = database.create_user(name, email, password)

            if user_id:
                flash("Account created successfully. Please sign in.")
                return redirect(url_for("login"))

            flash("An account with that email already exists.")

        except ValueError as error:
            flash(str(error))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = database.authenticate_user(
            request.form.get("email", ""),
            request.form.get("password", "")
        )

        if user:
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
def dashboard():
    user = current_user()

    if not user:
        return redirect(url_for("login"))

    documents = database.list_documents_for_user(user["id"])

    return render_template(
        "index.html",
        user=user,
        documents=documents
    )


@app.route("/documents/new", methods=["POST"])
def new_document():
    user = current_user()

    if not user:
        return redirect(url_for("login"))

    title = request.form.get("title", "Untitled document")

    try:
        document_id = database.create_document(
            user["id"],
            title
        )
    except ValueError as error:
        flash(str(error))
        return redirect(url_for("dashboard"))

    return redirect(url_for("edit_document", document_id=document_id))


@app.route("/documents/<int:document_id>")
def edit_document(document_id):
    user = current_user()

    if not user:
        return redirect(url_for("login"))

    document = database.get_document_for_user(
        document_id,
        user["id"]
    )

    if not document:
        return "Document not found or access denied.", 404

    safe_content = bleach.clean(
        document["content"],
        tags=ALLOWED_TAGS,
        attributes={},
        strip=True
    )

    return render_template(
        "editor.html",
        user=user,
        document=document,
        safe_content=safe_content,
        collaborators=database.list_document_shares(
            document_id, user["id"]
        )
    )


@app.route("/api/documents/<int:document_id>/save", methods=["POST"])
def save_document_route(document_id):
    user = current_user()

    if not user:
        return jsonify({"error": "Authentication required"}), 401

    data = request.get_json(silent=True) or {}

    content = data.get("content", "")

    if not isinstance(content, str):
        return jsonify({"error": "Invalid document content"}), 400

    safe_content = bleach.clean(
        content,
        tags=ALLOWED_TAGS,
        attributes={},
        strip=True
    )

    saved = database.save_document(
        document_id,
        user["id"],
        safe_content
    )

    if not saved:
        return jsonify({
            "error": "Document not found or editing not permitted"
        }), 403

    return jsonify({"message": "Document saved successfully"})


@app.route("/documents/<int:document_id>/rename", methods=["POST"])
def rename_document_route(document_id):
    user = current_user()

    if not user:
        return redirect(url_for("login"))

    title = request.form.get("title", "")

    try:
        renamed = database.rename_document(
            document_id,
            user["id"],
            title
        )
    except ValueError as error:
        flash(str(error))
        return redirect(url_for("edit_document", document_id=document_id))

    if not renamed:
        return "Only the owner can rename this document.", 403

    return redirect(url_for("edit_document", document_id=document_id))

@app.route("/documents/upload", methods=["POST"])
def upload_document():
    from html import escape

    user = current_user()

    if not user:
        return redirect(url_for("login"))

    uploaded_file = request.files.get("file")

    if not uploaded_file or not uploaded_file.filename:
        flash("Please select a file.")
        return redirect(url_for("dashboard"))

    filename = uploaded_file.filename
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension not in ("txt", "md"):
        flash("Only TXT and MD files are supported.")
        return redirect(url_for("dashboard"))

    raw_content = uploaded_file.stream.read(1_000_001)

    if len(raw_content) > 1_000_000:
        flash("File is too large. Maximum size is 1 MB.")
        return redirect(url_for("dashboard"))

    try:
        text_content = raw_content.decode("utf-8")
    except UnicodeDecodeError:
        flash("The file must use UTF-8 text encoding.")
        return redirect(url_for("dashboard"))

    safe_paragraphs = "".join(
        f"<p>{escape(line) if line else '&nbsp;'}</p>"
        for line in text_content.splitlines()
    )

    title = filename.rsplit(".", 1)[0][:150] or "Imported document"

    document_id = database.create_document(user["id"], title)

    database.save_document(
        document_id,
        user["id"],
        safe_paragraphs
    )

    return redirect(url_for("edit_document", document_id=document_id))


@app.route("/documents/<int:document_id>/share", methods=["POST"])
def share_document_route(document_id):
    user = current_user()

    if not user:
        return redirect(url_for("login"))

    document = database.get_document_for_user(
        document_id,
        user["id"]
    )

    if not document or document["access_role"] != "owner":
        return "Only the document owner can share it.", 403

    email = request.form.get("email", "")
    permission = request.form.get("permission", "viewer")

    try:
        shared = database.share_document(
            document_id,
            user["id"],
            email,
            permission
        )
    except ValueError as error:
        flash(str(error))
        return redirect(url_for("edit_document", document_id=document_id))

    if not shared:
        flash("Sharing failed. Check the recipient's email address.")
    else:
        flash("Document access updated successfully.")

    return redirect(url_for("edit_document", document_id=document_id))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

# Initialize database when the application starts.
with app.app_context():
    database.init_db()
