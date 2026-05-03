FROM mcr.microsoft.com/devcontainers/python:1-3.11-bookworm

WORKDIR /app

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY src/ ./src/

CMD ["python", "src/main.py"]
