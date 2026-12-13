FROM python:3.12-slim

# Prevent python from creating .pyc files and __pycache__ filders in container.
ENV PYTHONDONTWRITEBYTECODE=1
# print outputs to terminal immediately
ENV PYTHONUNBUFFERED=1
ENV DB_PATH=/data/jobs.db

WORKDIR /app

# SQLite can create the db file but not its folder.
RUN mkdir -p /data

# Dependencies first so code edits don't trigger a reinstall.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app ./app

EXPOSE 8000
CMD ["uvicorn",  "app.main:app",  "--host", "0.0.0.0", "--port", "8000"]