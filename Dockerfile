
FROM python:3.12-slim AS builder

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ ./src/
COPY cat.mp4 .
RUN python src/converter.py



FROM nginx:alpine AS production

COPY static/ /usr/share/nginx/html/
COPY --from=builder /app/static/frames.json /usr/share/nginx/html/frames.json
EXPOSE 80
