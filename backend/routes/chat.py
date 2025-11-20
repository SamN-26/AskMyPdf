from flask import Blueprint, request, jsonify
from utils.embedding_utils import retrieve_chunks, generate_answer
from models import PDFFile
import jwt
from config import Config
from models import db, ChatMessage

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/ask', methods=['POST', 'OPTIONS'])
def ask_question():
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

    data = request.get_json(silent=True) or {}
    query = data.get('query')

    if not query:
        return jsonify({"message": "Missing query"}), 400

    pdfs = PDFFile.query.filter_by(user_id=user_id).all()
    if not pdfs:
        return jsonify({"message": "No PDFs found for this user"}), 404

    all_chunks = []
    for pdf in pdfs:
        chunks = retrieve_chunks(query, pdf.id)
        all_chunks.extend(chunks)

    if not all_chunks:
        return jsonify({"message": "No relevant chunks found"}), 404

    answer = generate_answer(query, all_chunks)

    # Save to history
    chat_entry = ChatMessage(
        question=query,
        answer=answer,
        user_id=user_id
    )
    db.session.add(chat_entry)
    db.session.commit()

    return jsonify({"answer": answer})
@chat_bp.route('/history', methods=['GET', 'OPTIONS'])
def get_chat_history():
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

    messages = ChatMessage.query.filter_by(user_id=user_id).order_by(ChatMessage.timestamp).all()
    history = [{
        "question": m.question,
        "answer": m.answer,
        "timestamp": m.timestamp.isoformat()
    } for m in messages]

    return jsonify({"history": history})


