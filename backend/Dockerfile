FROM python:3.12-slim
WORKDIR /app
COPY backend ./backend
RUN mkdir -p /data
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["python3", "-m", "backend.app", "--host", "0.0.0.0", "--port", "8000", "--db", "/data/backend.sqlite3"]
