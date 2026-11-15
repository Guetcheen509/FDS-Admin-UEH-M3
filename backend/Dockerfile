# FROM ubuntu:20.04

# RUN apt update && apt upgrade

# # installation de python 3
# RUN apt install -y python3 python3-pip

# COPY requirements.txt .
# # Installation des dépendances nécessaires pour exécuter l'application
# RUN pip3 install -r requirements.txt

# # Copie des fichiers du projet dans le dossier de travail du conteneur
# COPY . .  

# # Expose le port 5000 pour que l'application soit accessible depuis l'extérieur du conteneur
# EXPOSE 5000
# # Commande pour exécuter l'application
# CMD ["python3", "app.py"]

# Image officielle Python 3.11 sur Alpine : légère, et toutes nos dépendances
# (psycopg-binary, bcrypt, httptools…) publient des roues musllinux.
FROM python:3.11.18-alpine3.23

# Pas de fichiers .pyc, journaux écrits immédiatement (structlog → stdout),
# pas de cache pip dans l'image.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8000

# Dossier de travail du conteneur : alembic.ini et app/ y vivent côte à côte.
WORKDIR /app

# Installation des dépendances nécessaires pour exécuter l'application.
# Copiées seules d'abord pour profiter du cache Docker tant qu'elles ne changent pas.
# La ligne « -e git+… » de pip freeze (le paquet lui-même) est retirée :
# elle exigerait git dans l'image, et le code est copié juste après.
COPY requirements.txt .
RUN grep -v '^-e ' requirements.txt > requirements.docker.txt \
    && pip install -r requirements.docker.txt \
    && rm requirements.docker.txt

# Copie des fichiers du projet dans le dossier de travail du conteneur
# (.dockerignore écarte .env, .venv, la base SQLite locale et les caches :
# aucun secret ni donnée personnelle dans l'image).
COPY alembic.ini .
COPY alembic ./alembic
COPY app ./app
# Script de l'administrateur du système : crée les comptes d'agent et de responsable.
#   docker exec -it <conteneur backend> python -m tools.manage_staff create --role agent ...
COPY tools ./tools

# L'API ne tourne pas en root.
RUN adduser -D -H appuser
USER appuser

# Expose le port de l'API (surchargeable par la variable PORT, comme sur Render).
EXPOSE 8000

# Commande pour exécuter l'application : migrations d'abord, puis l'API
# (même séquence que startCommand dans render.yaml).
# DATABASE_URL, JWT_SECRET, CORS_ORIGINS… sont fournis au lancement (docker run -e / --env-file).
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
