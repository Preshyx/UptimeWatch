
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY check.py .
COPY sites.txt .

RUN mkdir -p /app/results

CMD ["python", "check.py"]
