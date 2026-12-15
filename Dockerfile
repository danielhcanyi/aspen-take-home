FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DATABASE_PATH=/data/app.db
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
VOLUME /data
EXPOSE 8000
# Tables are created at app startup (see app/__init__.py -> db.init_db)
CMD ["gunicorn", "-b", "0.0.0.0:8000", "wsgi:app"]
