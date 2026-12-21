FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install \
    --no-cache-dir \
    --default-timeout=300 \
    --retries=10 \
    -r requirements.txt

COPY --chown=10001:10001 src ./src
USER 10001:10001

EXPOSE 5005

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "5005"]
