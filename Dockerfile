FROM python:3.11-slim-bookworm
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SERVER_MODE=1

# Playwright's bundled Node needs libatomic before `playwright install --with-deps` can run.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libatomic1 curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt \
    && python -m playwright install --with-deps chromium

COPY eg_seller_railway_api_tag_fixed.py shortlink_browser_resolver.py ./
CMD ["python", "eg_seller_railway_api_tag_fixed.py"]
