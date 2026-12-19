# Packs the assistant and LaneSure's data into one container for Google Cloud Run or any container host.
FROM python:3.12-slim
# Tesseract and RapidOCR read scans and images, ffmpeg feeds the WAV to speech-to-text. They run only when a file in
# data/ is new or changed: everything already read is in app/ingest_cache, keyed by file hash.
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr ffmpeg libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt
COPY . .
# No key is needed. To turn on Groq Whisper or answer polishing, set GROQ_API_KEY, LLM_CHAIN and POLISH=1 as
# secrets or environment variables on the host, never in this file.
CMD ["python", "app/app.py"]
