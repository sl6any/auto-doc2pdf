import os
import shutil
import tempfile
import uuid
import subprocess
from pathlib import Path
from flask import Flask, request, send_file, jsonify, send_from_directory, after_this_request
from werkzeug.utils import secure_filename
from flask_cors import CORS

ALLOWED_EXT = {'.doc','.docx','.rtf','.odt','.ppt','.pptx','.odp'}
MAX_MB = int(os.getenv("MAX_UPLOAD_MB", "25"))
MAX_CONTENT_LENGTH = MAX_MB * 1024 * 1024

# Serve frontend from ../frontend when running from backend folder
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"

app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH
CORS(app, resources={r"/api/*": {"origins": "*"}})

def convert_to_pdf(src_path: Path, out_dir: Path) -> Path:
    """Use LibreOffice headless (soffice) to convert the document to PDF."""
    # LibreOffice must be installed in the environment.
    cmd = [
        "soffice",
        "--headless",
        "--norestore",
        "--invisible",
        "--nolockcheck",
        "--nodefault",
        "--convert-to", "pdf",
        "--outdir", str(out_dir),
        str(src_path),
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.decode('utf-8', errors='ignore') or res.stdout.decode('utf-8', errors='ignore'))
        # Output file should share the same base name with .pdf
        pdf_path = out_dir / (src_path.stem + ".pdf")
        if not pdf_path.exists():
            # LibreOffice sometimes normalizes names; find any pdf in out_dir
            candidates = list(out_dir.glob("*.pdf"))
            if candidates:
                return candidates[0]
            raise FileNotFoundError("Converted PDF not found.")
        return pdf_path
    except Exception as e:
        raise

@app.route("/")
def index():
    # Serve frontend index
    return send_from_directory(app.static_folder, "index.html")

@app.post("/api/convert")
def api_convert():
    if "file" not in request.files:
        return jsonify({"error": "No file part in request."}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file."}), 400

    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXT:
        return jsonify({"error": f"Unsupported file type: {ext}"}), 400

    # Prepare temp workspace
    tmpdir = Path(tempfile.mkdtemp(prefix="doc2pdf_"))
    src_name = secure_filename(file.filename)
    src_path = tmpdir / src_name
    file.save(src_path)

    out_dir = tmpdir / "out"
    out_dir.mkdir(parents=True, exist_ok=True)

    @after_this_request
    def cleanup(response):
        try:
            shutil.rmtree(tmpdir, ignore_errors=True)
        except Exception:
            pass
        return response

    try:
        pdf_path = convert_to_pdf(src_path, out_dir)
        return send_file(
            pdf_path,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=pdf_path.name
        )
    except subprocess.TimeoutExpired:
        return jsonify({"error": "Conversion timed out. Try a smaller file."}), 504
    except Exception as e:
        return jsonify({"error": f"Conversion failed: {str(e)}"}), 500

if __name__ == "__main__":
    # For local dev only; use gunicorn in production
    port = int(os.getenv("PORT", "8080"))
    app.run(host="0.0.0.0", port=port, debug=True)
