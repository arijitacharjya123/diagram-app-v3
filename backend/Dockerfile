# Use a specific Python version for reproducibility
FROM python:3.11-slim

# Install system dependencies, including graphviz
RUN apt-get update && apt-get install -y --no-install-recommends graphviz

# Set the working directory
WORKDIR /app

# Create a non-root user
RUN useradd --create-home appuser
USER appuser

# Copy requirements and install Python dependencies
COPY --chown=appuser:appuser requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY --chown=appuser:appuser . .

# Expose the port and run the application
EXPOSE 10000
CMD ["gunicorn", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "main:app", "--bind", "0.0.0.0:10000"]