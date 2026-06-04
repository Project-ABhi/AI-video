FROM python:3.12-slim

WORKDIR /app
COPY shared/ /app/shared/
COPY services/image-generation/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY services/image-generation/app/ /app/app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
