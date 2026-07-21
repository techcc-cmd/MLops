# Use a highly specific, deterministic base image patch version
FROM python:3.9.18-slim-bullseye

# Create a non-root user for security compliance
RUN useradd -m -r mlops_user

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and assign ownership to the non-root user
COPY --chown=mlops_user:mlops_user . .

# Switch to the non-root user
USER mlops_user

# Use ENTRYPOINT so the container acts like a native executable
ENTRYPOINT ["python", "run.py"]

# Default CMD arguments (can be overridden at runtime)
CMD ["--input", "data.csv", "--config", "config.yaml", "--output", "metrics.json", "--log-file", "run.log"]
