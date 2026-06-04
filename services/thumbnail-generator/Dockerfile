FROM python:3.12-slim

RUN apt-get update && apt-get install -y fonts-liberation && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY shared/ /app/shared/
COPY services/thumbnail-generator/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/thumbnail-generator/app/ /app/app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
