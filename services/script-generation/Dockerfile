FROM python:3.12-slim

WORKDIR /app

# Copy shared libs
COPY shared/ /app/shared/

# Install deps
COPY services/script-generation/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy service code
COPY services/script-generation/app/ /app/app/

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
