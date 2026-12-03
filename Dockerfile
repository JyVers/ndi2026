FROM python:3.12-slim
WORKDIR /app
COPY app.py ./
COPY musee ./musee
COPY static ./static
ENV PORT=8000 PYTHONUNBUFFERED=1
EXPOSE 8000
VOLUME ["/app/data"]
CMD ["python", "app.py"]
