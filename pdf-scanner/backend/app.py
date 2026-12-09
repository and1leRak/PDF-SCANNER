import os
import uuid
import flet as ft

def main(page: ft.Page):
    page.title = "PDF Scanner"

ft.run(main)
from flask import Flask, request, jsonify
from flask import send_file, send_from_directory
from flask_cors import CORS

from scanner import create_pdf

# =====================================
# 1. APPLICATION CONFIGURATION
# =====================================

app = Flask(__name__)
CORS(app)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_DIR = os.path.dirname(BASE_DIR)

FRONTEND_FOLDER = os.path.join(
    PROJECT_DIR,
    "frontend"
)

UPLOAD_FOLDER = os.path.join(
    PROJECT_DIR,
    "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =====================================
# 2. FRONTEND ROUTES
# =====================================

@app.route("/")
def home():

    return send_from_directory(
        FRONTEND_FOLDER,
        "index.html"
    )


@app.route("/style.css")
def styles():

    return send_from_directory(
        FRONTEND_FOLDER,
        "style.css"
    )


@app.route("/script.js")
def scripts():

    return send_from_directory(
        FRONTEND_FOLDER,
        "script.js"
    )


# =====================================
# 3. SCANNER API
# =====================================

@app.route("/api/scan", methods=["POST"])
def scan_document():

    # Check if file exists
    if "file" not in request.files:

        return jsonify({
            "success": False,
            "message": "No document uploaded."
        }), 400

    file = request.files["file"]

    if not file.filename:

        return jsonify({
            "success": False,
            "message": "Please select a document."
        }), 400

    # Validate file extension
    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in [".jpg", ".jpeg", ".png"]:

        return jsonify({
            "success": False,
            "message": "Only JPG and PNG files are accepted."
        }), 400

    # Generate unique document ID
    document_id = str(uuid.uuid4())

    image_path = os.path.join(
        UPLOAD_FOLDER,
        document_id + extension
    )

    pdf_path = os.path.join(
        UPLOAD_FOLDER,
        document_id + ".pdf"
    )

    try:

        # Save uploaded image
        file.save(image_path)

        # Process and create PDF
        create_pdf(
            image_path,
            pdf_path
        )

        # Delete temporary uploaded image
        os.remove(image_path)

        # Send response to frontend
        return jsonify({

            "success": True,

            "message": "PDF created successfully!",

            "document_id": document_id,

            "download_url": f"/api/download/{document_id}"

        }), 200

    except ValueError as error:

        return jsonify({
            "success": False,
            "message": str(error)
        }), 400

    except Exception as error:

        print("Scanner error:", error)

        return jsonify({
            "success": False,
            "message": "Something went wrong while processing."
        }), 500

    finally:

        # Remove temporary image if it still exists
        if os.path.exists(image_path):
            os.remove(image_path)


# =====================================
# 4. PDF DOWNLOAD API
# =====================================

@app.route("/api/download/<document_id>", methods=["GET"])
def download_pdf(document_id):

    # Validate document ID
    try:
        uuid.UUID(document_id)
    except ValueError:

        return jsonify({
            "success": False,
            "message": "Invalid document ID."
        }), 400

    pdf_path = os.path.join(
        UPLOAD_FOLDER,
        document_id + ".pdf"
    )

    if not os.path.isfile(pdf_path):

        return jsonify({
            "success": False,
            "message": "PDF document not found."
        }), 404

    return send_file(
        pdf_path,
        as_attachment=True,
        download_name="scanned_document.pdf",
        mimetype="application/pdf"
    )


# =====================================
# 5. APPLICATION START
# =====================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
