# A small official Python image.
FROM python:3.12-slim

WORKDIR /srv

# Copy the requirements first. Docker reuses this layer until the file changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Do not run the server as root.
USER nobody

# 0.0.0.0 makes the server reachable from outside the container.
# The platform can set PORT. The default is 8000.
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
