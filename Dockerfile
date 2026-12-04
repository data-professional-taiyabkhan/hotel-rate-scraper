# Start from a small official image that already has Python 3.11 installed
FROM python:3.11-slim

# All following commands run inside this folder in the container
WORKDIR /app

# Copy the list of libraries first and install them.
# (Docker caches this step, so rebuilding after a code change is fast.)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the scraper itself
COPY travelodge.py .

# What runs when the container starts
CMD ["python", "travelodge.py"]
