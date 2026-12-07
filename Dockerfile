FROM python:3.11-slim

WORKDIR /sample-app

COPY requirements.txt requirements-server.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-server.txt

COPY . .

RUN useradd --create-home app && chown -R app /sample-app
USER app

ARG APP_VERSION=dev
ENV APP_VERSION=${APP_VERSION} \
    FLASK_APP=bootstrap.py \
    PORT=3000

EXPOSE 3000

CMD ["/bin/sh", "-c", "flask db upgrade && python seed.py && exec gunicorn app:app -b 0.0.0.0:${PORT}"]
