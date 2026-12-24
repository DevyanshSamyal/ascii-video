
FROM python:3.12-slim AS builder

WORKDIR /app

# Install system dependencies required by OpenCV
RUN apt-get update && apt-get install -y --no-install-recommends \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy converter and original video
COPY src/ ./src/
COPY cat.mp4 .

# Generate frames.json
RUN python src/converter.py

FROM nginx:alpine AS production

# Copy frontend files
COPY static/ /usr/share/nginx/html/

# Copy generated JSON from builder stage
COPY --from=builder /app/static/frames.json /usr/share/nginx/html/frames.json

EXPOSE 80
