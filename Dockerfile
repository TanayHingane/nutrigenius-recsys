FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
ENV NEXT_TELEMETRY_DISABLED=1
RUN npm run build

FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py recommender.py ./
COPY data/recipes.csv data/
COPY --from=frontend /build/public/brand frontend/public/brand/
COPY --from=frontend /build/out frontend/out/
ENV PORT=8000
EXPOSE 8000
USER 65534
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port \"$PORT\""]
