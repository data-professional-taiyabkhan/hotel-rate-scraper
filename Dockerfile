# Start from a small official image that already has Python 3.11 installed
FROM python:3.11-slim

# All following commands run inside this folder in the container
WORKDIR /app

# Copy the list of libraries first and install them.
# (Docker caches this step, so rebuilding after a code change is fast.)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the scraper and the API
COPY travelodgeEgham.py app.py ./

# The API listens on port 8000
EXPOSE 8000

# Start the API. 0.0.0.0 means "accept connections from outside the container"
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
