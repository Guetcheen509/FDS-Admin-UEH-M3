# Base de données PostgreSQL de FDS Admin, pour le développement LOCAL.
# En production, la base est Neon : cette image n'y est jamais déployée.
#
# Ce Dockerfile ne fait que configurer l'image officielle : il n'y a aucun code
# à compiler. Les tables ne sont PAS créées ici : c'est le backend qui les crée
# au démarrage (alembic upgrade head), une seule source pour le schéma.

# Image officielle PostgreSQL 17 sur Alpine (légère).
FROM postgres:17-alpine

# Identifiants par défaut, alignés sur backend/app/core/config.py
# (postgresql+psycopg://fds:...@...:5432/fds_admin).
# Ce ne sont pas des secrets : ils peuvent être remplacés au lancement.
ENV POSTGRES_USER=fds \
    POSTGRES_DB=fds_admin \
    TZ=UTC \
    PGTZ=UTC
# Horodatages en UTC (AGENTS.md § Conventions).
# POSTGRES_PASSWORD n'est volontairement PAS ici : un mot de passe ne s'écrit
# jamais dans un fichier commité. Il est fourni au lancement :
#   docker run -e POSTGRES_PASSWORD=... ou via le .env de la racine (docker compose).
# Sans lui, le conteneur refuse de démarrer.

# Les données vivent dans /var/lib/postgresql/data, que l'image officielle
# déclare déjà comme volume : brancher un volume nommé dessus pour les garder
# après la suppression du conteneur (-v fds-db-data:/var/lib/postgresql/data).

# Test de santé : le conteneur n'est « healthy » que lorsque PostgreSQL accepte
# les connexions. docker compose s'en sert pour lancer le backend au bon moment.
HEALTHCHECK --interval=5s --timeout=3s --start-period=10s --retries=10 \
    CMD pg_isready -U "$POSTGRES_USER" -d "$POSTGRES_DB" || exit 1

# Port standard de PostgreSQL.
EXPOSE 5432

# Pas de CMD : celle de l'image officielle (postgres) est conservée.
