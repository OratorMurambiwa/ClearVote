FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 CLEARVOTE_ENV=production
WORKDIR /app
COPY backend/requirements-production.txt backend/requirements-production.txt
RUN python -m pip install --no-cache-dir -r backend/requirements-production.txt \
    && python -m pip check \
    && groupadd --system clearvote \
    && useradd --system --gid clearvote --no-create-home clearvote
COPY backend/app/ backend/app/
COPY backend/deploy.py backend/deploy.py
USER clearvote
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.getenv('PORT', '8080') + '/health', timeout=2).close()"
CMD ["python", "-m", "backend.deploy"]
