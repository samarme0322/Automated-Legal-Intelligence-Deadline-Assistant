FROM python:3.10-slim

WORKDIR /app

# Install system dependencies required for C-extensions and NLTK
RUN apt-get update && apt-get install -y \
    build-essential \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Install python packages
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK data ahead of time
RUN python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"

# Copy application source
COPY . .

EXPOSE 8000

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
