import os
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from models import db, PDFFile
from utils.pdf_utils import extract_text, chunk_text
from utils.embedding_utils import store_embeddings_for_pdf
from config import Config
import jwt

upload_bp = Blueprint('upload', __name__)
print("Upload SECRET_KEY:", Config.SECRET_KEY)

@upload_bp.route('/upload', methods=['POST', 'OPTIONS'])
def upload_pdf():
    if request.method == 'OPTIONS':
        return ('', 200)

    # Get JWT token from header
    auth_header = request.headers.get('Authorization')
    if not auth_header or not auth_header.startswith('Bearer '):
        return jsonify({"message": "Missing or invalid token format"}), 401

    token = auth_header.split(" ")[1]

    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
    except jwt.ExpiredSignatureError:
        return jsonify({"message": "Token expired"}), 403
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 403

    if 'file' not in request.files:
        return jsonify({"message": "No file uploaded"}), 400

    file = request.files['file']
    filename = secure_filename(file.filename)

    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
    file.save(save_path)

    # Save file record in DB
    pdf = PDFFile(filename=filename, filepath=save_path, user_id=user_id)
    db.session.add(pdf)
    db.session.commit()

    # Extract → Chunk → Embed
    text = extract_text(save_path)
    chunks = chunk_text(text)
    store_embeddings_for_pdf(pdf.id, chunks)

    return jsonify({
        "message": "File uploaded and processed",
        "pdf_id": str(pdf.id)
    })

@upload_bp.route('/list', methods=['GET', 'OPTIONS'])
def list_pdfs():
    if request.method == 'OPTIONS':
        return ('', 200)

    token = request.headers.get('Authorization')
    if not token or not token.startswith("Bearer "):
        return jsonify({"message": "Missing or invalid token"}), 401
    token = token.split(" ")[1]

    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
    except jwt.ExpiredSignatureError:
        return jsonify({"message": "Token expired"}), 403
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 403

    pdfs = PDFFile.query.filter_by(user_id=user_id).all()
    pdf_list = [{
        "id": pdf.id,
        "filename": pdf.filename,
        "uploaded_at": pdf.uploaded_at.isoformat()
    } for pdf in pdfs]

    return jsonify({"pdfs": pdf_list})
@upload_bp.route('/<int:pdf_id>', methods=['DELETE', 'OPTIONS'])
def delete_pdf(pdf_id):
    if request.method == 'OPTIONS':
        return ('', 200)

    # Get JWT token
    token = request.headers.get('Authorization')
    if not token or not token.startswith("Bearer "):
        return jsonify({"message": "Missing or invalid token"}), 401

    token = token.split(" ")[1]

    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=["HS256"])
        user_id = payload['user_id']
    except jwt.ExpiredSignatureError:
        return jsonify({"message": "Token expired"}), 403
    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 403

    # Fetch the PDF file
    pdf = PDFFile.query.filter_by(id=pdf_id, user_id=user_id).first()
    if not pdf:
        return jsonify({"message": "PDF not found"}), 404

    # Delete the file from disk
    if os.path.exists(pdf.filepath):
        os.remove(pdf.filepath)

    # Remove the record from the database
    db.session.delete(pdf)
    db.session.commit()

    return jsonify({"message": f"PDF '{pdf.filename}' deleted successfully"})


