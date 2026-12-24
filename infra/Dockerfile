# Use a specific, slim Python version for better security and performance
FROM python:3.11-slim

# Create a non-root system user and group
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app

# Copy only dependency definitions first to leverage Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Switch to the non-root user
USER appuser

# Expose application port if necessary
EXPOSE 5000

CMD ["python", "app.py"]