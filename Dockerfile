FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Copy project configuration and source code
COPY pyproject.toml README.md ./
COPY src ./src
COPY sql ./sql

# Install the project and its dependencies
RUN pip install --no-cache-dir -e .

# Run the complete pipeline
CMD ["python", "-m", "housing.main"]