# ---------- Build React frontend (simple-chat-app) ----------
FROM node:22-alpine AS build-frontend
WORKDIR /app/frontend
COPY frontend/ ./
WORKDIR /app/frontend/src/simple-chat-app
RUN npm ci --legacy-peer-deps || npm install
RUN npm run build
RUN mkdir -p /app/build && cp -r build/* /app/build/

# ---------- Run Python backend + static ----------
FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY server.py ./server.py
COPY --from=build-frontend /app/build ./frontend/build

ENV PORT=7860
EXPOSE 7860

CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "7860"]
