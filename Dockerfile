# Docker image with lightweight Python
FROM python:3.11-slim

# Prevent writting of .pyc files and force output to console
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Docker container working directory
WORKDIR /app

# Install compilation dependencies
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev && rm -rf /var/lib/apt/lists/*

# Installing Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copying project files
COPY ./src ./src

# Exposing FastAPI port
EXPOSE 8000

# Starting web server, reloading it if any file changes.
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
