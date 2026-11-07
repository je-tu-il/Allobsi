FROM python:3.12-slim
WORKDIR /app
COPY allobsi.py ./
CMD ["python", "allobsi.py"]
