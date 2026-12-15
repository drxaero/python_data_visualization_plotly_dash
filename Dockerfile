# Build image: `docker build -t py_dash:1.0 .`
# Run container: `docker run -it -p 8091:8091 --name py_dash_app py_dash:1.0`

ARG PYTHON_VERSION=3.14
ARG PORT=8091

FROM python:${PYTHON_VERSION}-alpine

# Re-declare to make the global ARG available in this build stage
ARG PORT

# Upgrade pip to the latest version
RUN pip install --upgrade pip

# Install python packages
WORKDIR /tmp/
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && rm requirements.txt

# Create a directory `/app/` in the container and change the working directory to `/app/`
WORKDIR /app/

# Copy the contents of the `app/` directory to the WORKDIR in the container
COPY app/ .

# Port comes from `mise.toml` ([vars].port) via `--build-arg PORT=...`; also exported to `start-app` as $PORT
ENV PORT=${PORT}

# Expose the port
EXPOSE ${PORT}/tcp

CMD ["./start-app"]
