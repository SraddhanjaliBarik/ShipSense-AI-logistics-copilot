FROM python:3.12-slim
RUN useradd -r -u 10001 app
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
ENV FASTEMBED_CACHE_PATH=/opt/fastembed
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('BAAI/bge-small-en-v1.5')" \
    && chmod -R a+rX /opt/fastembed
COPY src ./src
ENV PYTHONPATH=/app/src/shipsense PYTHONUNBUFFERED=1
USER 10001
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]