FROM python:3.12-slim

WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

COPY src/ src/
COPY api/ api/

# Ajan ve Ollama ana makinede çalışıyor
ENV AJAN_ADRES=http://host.docker.internal:8100 \
    OLLAMA_ADRES=http://host.docker.internal:11434
EXPOSE 8000
CMD ["uvicorn", "api.app:app", "--host", "0.0.0.0", "--port", "8000"]
