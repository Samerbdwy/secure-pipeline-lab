# FIX: pin the base image (best: by digest), run as a non-root user, add a healthcheck
FROM python:3.12-slim

RUN useradd --create-home --uid 10001 appuser
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=appuser:appuser app/ app/

USER appuser
EXPOSE 5000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/')" || exit 1
CMD ["python", "app/app.py"]
