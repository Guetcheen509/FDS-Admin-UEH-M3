# Le modèle de départ était :
#   FROM node:24-alpine
#   COPY requirements.txt
#   RUN pip install -r requirements.txt
# requirements.txt et pip servent aux projets Python (le backend). Le frontend
# est un projet Node : ses dépendances sont dans package.json et package-lock.json,
# et il s'installe avec npm. Ce fichier garde node:24-alpine et l'optimise.

# ---------------------------------------------------------------------------
# Étape 1 — build : compile l'application React (Vite) en fichiers statiques.
# ---------------------------------------------------------------------------
FROM node:24-alpine AS build

WORKDIR /app

# Dépendances copiées seules d'abord : tant que package*.json ne change pas,
# Docker réutilise la couche « npm ci » et la reconstruction prend quelques secondes.
# npm ci installe exactement les versions de package-lock.json (build reproductible).
# Le cache npm est monté pendant le build, donc il n'entre pas dans l'image.
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci --no-audit --no-fund

# URL de l'API, intégrée au code au moment du build (import.meta.env de Vite) :
# elle ne peut pas être changée au lancement du conteneur.
#   docker build --build-arg VITE_API_URL=https://<api>.onrender.com -t fds-admin-web frontend
ARG VITE_API_URL=http://localhost:8000
ENV VITE_API_URL=${VITE_API_URL}

# Copie du code source (.dockerignore écarte node_modules, dist, .env*…),
# puis vérification des types (tsc -b) et build Vite vers dist/.
COPY . .
RUN npm run build

# ---------------------------------------------------------------------------
# Étape 2 — exécution : Nginx sert les fichiers de dist/.
# L'image finale ne contient ni Node, ni node_modules, ni le code source :
# quelques dizaines de Mo au lieu de plusieurs centaines.
# ---------------------------------------------------------------------------
FROM nginx:1.28-alpine

# Configuration Nginx : renvoi vers index.html pour React Router (comme le
# « rewrites » de vercel.json), compression gzip, cache long pour les assets.
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Seul le résultat du build est copié depuis l'étape 1.
COPY --from=build /app/dist /usr/share/nginx/html

# Expose le port 80 pour que le site soit accessible depuis l'extérieur du conteneur.
EXPOSE 80

# Commande pour exécuter le serveur (Nginx au premier plan, comme l'attend Docker).
CMD ["nginx", "-g", "daemon off;"]
