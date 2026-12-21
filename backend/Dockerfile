FROM python:3.12-slim

WORKDIR /app

# Copy requirements first so Docker caches the install layer.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

# Run as a non-root user (good security practice).
RUN useradd -m appuser
USER appuser

EXPOSE 5000

# gunicorn = production web server (not Flask's dev server).
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--preload", "app:app"]
