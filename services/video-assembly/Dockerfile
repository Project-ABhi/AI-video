FROM python:3.12-slim

RUN apt-get update && apt-get install -y ffmpeg imagemagick fonts-liberation && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY shared/ /app/shared/
COPY services/video-assembly/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/video-assembly/app/ /app/app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
