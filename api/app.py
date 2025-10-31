# app.py
import os
import uuid
import logging
from flask import Flask, request, render_template, redirect, jsonify
from flask_cors import CORS
from werkzeug.utils import secure_filename

# Import your engine module (must be in PYTHONPATH / same package)
# engine.indexing(path, savepath)
# engine.search(query, savepath) -> returns {"answer": "..."}
import engine.engine as engine

# -------- App & Config --------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

app = Flask(__name__)
CORS(app)  # For development allow all origins. Restrict in production.

UPLOAD_FOLDER = "data"
ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["ALLOWED_EXTENSIONS"] = ALLOWED_EXTENSIONS

# Ensure data folder exists
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

# --------- Helper utilities ----------
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in app.config["ALLOWED_EXTENSIONS"]


# --------- Preload models on startup ----------
# This ensures the heavy models are loaded once before the first request,
# so the first /ask doesn't incur model-loading latency.
try:
    logging.info("🔹 Preloading AI models and FAISS engine...")
    # Access global objects from engine to initialize them
    _ = engine.embedding_model
    _ = engine.llm_pipeline
    logging.info("✅ Models ready and engine initialized.")
except Exception as e:
    logging.exception("Model preloading failed at startup: %s", e)
    # Don't exit; continue so endpoints can still respond with helpful errors.


# --------- Routes ----------

@app.route("/health", methods=["GET"])
def health():
    """
    Simple health check endpoint to verify server & models are up.
    """
    try:
        # You can add more checks here, e.g., small vectorstore load test (optional).
        return jsonify({"status": "ok", "models_loaded": True}), 200
    except Exception as e:
        logging.exception("Health check failed: %s", e)
        return jsonify({"status": "error", "detail": str(e)}), 500


@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    """
    Upload endpoint:
    - Accepts multipart/form-data with key "file"
    - Saves file to: data/{doc_id}/{filename}
    - Calls engine.indexing(path_to_pdf, savepath_for_faiss)
    - Returns JSON: { "message": "...", "doc_id": "<uuid>" }
    """
    if request.method == "POST":
        if "file" not in request.files:
            return jsonify({"error": "No file part in the request"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"error": "No selected file"}), 400

        if file and allowed_file(file.filename):
            # Create unique doc id and folder
            file_id = str(uuid.uuid4())
            filename = secure_filename(file.filename)

            file_id_folder = os.path.join(app.config["UPLOAD_FOLDER"], file_id)
            os.makedirs(file_id_folder, exist_ok=True)

            saved_pdf_path = os.path.join(file_id_folder, filename)
            try:
                file.save(saved_pdf_path)
                logging.info("Saved uploaded file to %s", saved_pdf_path)

                # Build FAISS index directory path
                faiss_save_path = os.path.join(file_id_folder, "faiss_index")

                # Index the PDF (this may take time for large PDFs)
                # Consider offloading to a background worker in production.
                try:
                    engine.indexing(saved_pdf_path, faiss_save_path)
                except Exception as idx_err:
                    logging.exception("Indexing failed for %s: %s", saved_pdf_path, idx_err)
                    return jsonify({"error": "Failed to index uploaded PDF", "detail": str(idx_err)}), 500

                return jsonify({"message": "PDF uploaded and indexed successfully", "doc_id": file_id}), 201

            except Exception as e:
                logging.exception("Failed to save or index file: %s", e)
                return jsonify({"error": "Failed to save or process file", "detail": str(e)}), 500

        return jsonify({"error": "Invalid file type. Only PDF allowed."}), 400

    # For GET, you can render a simple upload page (dev convenience). Remove in API-only deployments.
    try:
        return render_template("index.html")
    except Exception:
        # If no template exists, return a simple instruction JSON
        return jsonify({"message": "Send a POST request with form-data key 'file' (PDF)."}), 200


@app.route("/ask", methods=["POST"])
def ask_question():
    """
    Query endpoint:
    - Expects JSON: { "doc_id": "<uuid>", "query": "Your question" }
    - Loads FAISS index from data/{doc_id}/faiss_index and runs engine.search(...)
    - Returns JSON: { "doc_id": "...", "query": "...", "answer": "..." }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid JSON body"}), 400

    question = data.get("query")
    doc_id = data.get("doc_id")

    if not question or not doc_id:
        return jsonify({"error": "Invalid input. 'doc_id' and 'query' are required."}), 400

    if not isinstance(question, str) or not isinstance(doc_id, str):
        return jsonify({"error": "Invalid types for 'doc_id' or 'query'."}), 400

    if len(question) > 1000:
        # defensive limit; adjust as needed
        return jsonify({"error": "Query too long. Limit to 1000 characters."}), 400

    faiss_path = os.path.join(app.config["UPLOAD_FOLDER"], doc_id, "faiss_index")
    if not os.path.exists(faiss_path):
        return jsonify({"error": f"Document with id '{doc_id}' not found"}), 404

    logging.info("Received query for doc_id=%s: %s", doc_id, question)
    try:
        response = engine.search(question, faiss_path)
        if not isinstance(response, dict) or "answer" not in response:
            logging.warning("Unexpected response format from engine.search: %s", type(response))
            return jsonify({"error": "Unexpected internal response format"}), 500

        logging.info("Answer generated successfully for doc_id=%s", doc_id)
        return jsonify({"doc_id": doc_id, "query": question, "answer": response["answer"]}), 200

    except Exception as e:
        logging.exception("Error processing query for %s: %s", doc_id, e)
        return jsonify({"error": "Failed to search document", "detail": str(e)}), 500


# Optional route to list uploaded documents (dev only)
@app.route("/list_docs", methods=["GET"])
def list_docs():
    """
    Returns a list of available doc_ids (folders under data/).
    In a multi-user system, this should be authenticated and only return the user's docs.
    """
    try:
        docs = []
        for entry in os.listdir(app.config["UPLOAD_FOLDER"]):
            path = os.path.join(app.config["UPLOAD_FOLDER"], entry)
            if os.path.isdir(path):
                docs.append(entry)
        return jsonify({"documents": docs}), 200
    except Exception as e:
        logging.exception("Failed to list docs: %s", e)
        return jsonify({"error": "Failed to list documents", "detail": str(e)}), 500


# -------- Run the app (development) ----------
if __name__ == "__main__":
    # Development server. Use Gunicorn or other WSGI server in production.
    app.run(host="0.0.0.0", port=5000, debug=True)

