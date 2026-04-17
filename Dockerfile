FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y git curl ffmpeg python3-pip wget bash && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements and install Python packages
COPY requirements.txt .
RUN pip3 install wheel
RUN pip3 install --no-cache-dir -U -r requirements.txt

# Copy application code
COPY . .

# Run the bot only (remove Flask to avoid event loop conflicts)
CMD ["python3", "main.py"]
