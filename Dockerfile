# ---- Build a minimal image with Python + LibreOffice ----
FROM python:3.11-slim

# Install LibreOffice and fonts
RUN apt-get update &&     DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends       libreoffice       libreoffice-writer       libreoffice-impress       fonts-dejavu-core       fonts-liberation &&     apt-get clean && rm -rf /var/lib/apt/lists/*

# App setup
WORKDIR /app/backend
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy app code and frontend (served statically by Flask)
COPY backend /app/backend
COPY frontend /app/frontend

ENV PORT=8080
ENV MAX_UPLOAD_MB=25

EXPOSE 8080
CMD ["gunicorn", "-c", "gunicorn_conf.py", "app:app"]
