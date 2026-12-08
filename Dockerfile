FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create a dedicated non-root application user.
RUN groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 \
       --gid appuser \
       --home-dir /app \
       --shell /usr/sbin/nologin appuser \
    && mkdir -p /app/uploads /data \
    && chown -R appuser:appuser /app /data

# Run the application without root privileges.
USER appuser

EXPOSE 5001
CMD ["sh", "-c", "flask --app wsgi:app db upgrade && gunicorn --bind 0.0.0.0:${PORT:-5001} --workers 1 --threads 4 --timeout 120 wsgi:app"]