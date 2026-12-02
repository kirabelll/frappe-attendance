# Frappe Attendance - Build Image with Node 18+
# Use this for CI/CD or servers stuck on Node 12

FROM python:3.10-slim AS base

# Install Node.js 18 (LTS) - required by Frappe v14+
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl gnupg2 ca-certificates \
    && curl -fsSL https://deb.nodesource.com/setup_18.x | bash - \
    && apt-get install -y nodejs \
    && npm install -g yarn \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

# Verify versions
RUN node --version && npm --version && yarn --version && python --version

# Install bench
RUN pip install --no-cache-dir frappe-bench

WORKDIR /workspace

# Cache dependencies
COPY setup_bench.sh ./
RUN chmod +x setup_bench.sh

# Build stage - use this for asset compilation
FROM base AS builder
COPY . .
RUN ./setup_bench.sh

# Runtime stage
FROM base AS runtime
COPY --from=builder /workspace /workspace
WORKDIR /workspace

CMD ["bash"]