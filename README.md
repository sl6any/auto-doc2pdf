# Auto Doc2PDF

Convert Word / PowerPoint files to PDF via a simple web UI and a Flask API powered by LibreOffice (headless).

## Features
- Drag & drop upload, progress bar, and instant PDF download
- Supports **.doc, .docx, .rtf, .odt, .ppt, .pptx, .odp**
- Temporary processing (files are deleted after each request)
- Configurable upload limit (default **25 MB**)
- Docker image for one-click deploy to Render / Railway / Fly.io / your VPS
- MIT licensed

---

## Quick Start (Docker)

> **Prereq:** Docker installed.

```bash
# Clone
git clone https://github.com/your-username/auto-doc2pdf.git
cd auto-doc2pdf

# Build
docker build -t auto-doc2pdf .

# Run
docker run --rm -p 8080:8080 -e MAX_UPLOAD_MB=25 auto-doc2pdf
```

Open **http://localhost:8080**

---

## Local Dev (no Docker)

> You must install LibreOffice locally:  
> macOS: `brew install --cask libreoffice`  
> Ubuntu/Debian: `sudo apt-get install -y libreoffice`

```bash
cd backend
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export MAX_UPLOAD_MB=25
python app.py
```
Frontend is served by Flask at `/`.

---

## Deploy Options

- **Render / Railway / Fly.io / VPS**: Use the included `Dockerfile`. Deploy as a web service exposing port `8080`.
- **Heroku**: Use a container deployment (`heroku container:push web && heroku container:release web`) because we need LibreOffice.
- **GitHub Pages**: Not supported for the backend (static hosting only). You can host the repo on GitHub and deploy the container to a platform above.

---

## API

**POST** `/api/convert`  
Form-Data: `file` (the document)  
Response: PDF file (binary).

Errors are returned as JSON: `{ "error": "message" }` with appropriate status codes.

---

## Configuration

- `MAX_UPLOAD_MB` – max upload size in MB (default **25**).

---

## Security / Privacy

- No files are stored. Each request uses a temp folder deleted after completion.
- Limit upload size via `MAX_UPLOAD_MB`.
- Consider putting this behind auth or rate limiting if you open it to the public internet.

---

## License

MIT © 2025
