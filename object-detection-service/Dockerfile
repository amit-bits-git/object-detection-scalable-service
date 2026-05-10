FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Pre-download the model into the image to avoid runtime downloads in K8s
RUN python -c "from transformers import pipeline; pipeline('object-detection', model='hustvl/yolos-small')"
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]