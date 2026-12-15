FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SERVER_MODE=1
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && python -m playwright install --with-deps chromium
COPY eg_seller_railway_api_tag_fixed.py ./
CMD ["python", "eg_seller_railway_api_tag_fixed.py"]
