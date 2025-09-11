# Use official Python slim image
FROM python:3.10-slim

# Prevent Python from writing .pyc files and use unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set working directory
WORKDIR /app

# Install system dependencies (ffmpeg for audio processing)
RUN apt-get update     && apt-get install -y ffmpeg     && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies with CPU-only torch to save memory
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Expose the port that Render will use
EXPOSE 10000

# Start FastAPI app with uvicorn
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]
