#!/usr/bin/env bash
# ---------------------------------------------------------------------------
# Déploie FDS Admin sur la VM Proxmox de la Fac (US-028).
#
# Exécuté SUR LA VM par le runner GitHub « devops2-proxmox », depuis :
#   - .github/workflows/cd-vm.yml   après chaque CI verte sur main ;
#   - .github/workflows/rollback.yml pour revenir à une version précédente.
#
# Variables attendues (posées par le workflow) :
#   IMAGE_TAG    version à déployer : le SHA complet d'un commit de main
#   REGISTRY     préfixe des images, ex. ghcr.io/guetcheen509/fds-admin-ueh-m3
#   GHCR_USER    compte qui télécharge les images (github.actor)
#   GHCR_TOKEN   jeton temporaire du job (GITHUB_TOKEN, droit packages: read)
# Facultative :
#   FDS_DIR      dossier du .env de la VM (défaut : /home/devops/fds-admin)
#
# Règle d'or, la VM est PARTAGÉE : ce script ne touche qu'au projet Docker
# « fds-admin » et à NOS images. Jamais de « docker system prune ».
# ---------------------------------------------------------------------------

# -e : s'arrêter à la première erreur ; -u : erreur si une variable n'existe pas ;
# -o pipefail : une erreur au milieu d'un « | » compte aussi.
set -euo pipefail

: "${IMAGE_TAG:?IMAGE_TAG manquant}"
: "${REGISTRY:?REGISTRY manquant}"
: "${GHCR_USER:?GHCR_USER manquant}"
: "${GHCR_TOKEN:?GHCR_TOKEN manquant}"
export FDS_DIR="${FDS_DIR:-/home/devops/fds-admin}"
export IMAGE_TAG REGISTRY

# Dossier de ce script = dossier du docker-compose de production.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Raccourci : toutes nos commandes compose visent NOTRE projet et NOTRE fichier.
compose() {
  docker compose -p fds-admin -f "$SCRIPT_DIR/docker-compose.prod.yml" --env-file "$FDS_DIR/.env" "$@"
}

echo "::group::1. Vérifier le .env de la VM"
# Le .env contient les secrets : il est posé une fois à la main (guide, étape D).
if [ ! -f "$FDS_DIR/.env" ]; then
  echo "::error::$FDS_DIR/.env introuvable. Suivre l'étape D du guide project-docs/guides/proxmox-vm-setup.md."
  exit 1
fi
echo "Fichier présent : $FDS_DIR/.env (son contenu n'est jamais affiché)."
echo "::endgroup::"

echo "::group::2. Se connecter au registre ghcr.io"
# --password-stdin : le jeton passe par l'entrée standard, jamais sur la ligne
# de commande (où il serait visible dans la liste des processus).
echo "$GHCR_TOKEN" | docker login ghcr.io -u "$GHCR_USER" --password-stdin
# Quoi qu'il arrive ensuite (succès ou erreur), on se déconnecte en sortant :
# le jeton ne reste pas enregistré sur la VM.
trap 'docker logout ghcr.io >/dev/null 2>&1 || true' EXIT
echo "::endgroup::"

echo "::group::3. Télécharger les images de la version $IMAGE_TAG"
compose pull
echo "::endgroup::"

echo "::group::4. Démarrer la nouvelle version"
# up -d : crée ou remplace les conteneurs dont l'image a changé, en arrière-plan.
# --remove-orphans : retire d'anciens conteneurs DE NOTRE PROJET qui ne sont plus
# dans le fichier (les conteneurs des autres projets ne sont pas concernés).
# Le volume de la base est conservé : les données survivent.
compose up -d --remove-orphans
echo "::endgroup::"

echo "::group::5. Vérifier que l'API répond"
# L'API applique d'abord les migrations Alembic : on lui laisse jusqu'à 2 minutes.
for attempt in $(seq 1 24); do
  if curl --silent --fail http://localhost:8000/api/v1/health | grep -q '"ok"'; then
    echo "API en bonne santé (essai $attempt)."
    healthy=1
    break
  fi
  echo "Pas encore prête (essai $attempt/24), nouvel essai dans 5 s…"
  sleep 5
done
if [ "${healthy:-0}" != 1 ]; then
  echo "::error::L'API ne répond pas après 2 minutes. Ses derniers journaux :"
  compose logs --tail 50 backend
  exit 1
fi
# Le site doit aussi répondre.
curl --silent --fail --output /dev/null http://localhost:8081/ && echo "Site en ligne sur le port 8081."
echo "::endgroup::"

echo "::group::6. Faire le ménage dans NOS anciennes images"
# Seulement les images de notre dépôt (étiquette « source ») qui ne servent plus.
# Une version plus ancienne reste récupérable : rollback.yml la retélécharge.
docker image prune --all --force \
  --filter "label=org.opencontainers.image.source=https://github.com/Guetcheen509/FDS-Admin-UEH-M3"
# Garder une trace de la version en place, lisible sur la VM.
echo "$IMAGE_TAG" > "$FDS_DIR/deployed-version"
echo "::endgroup::"

compose ps
echo "Déploiement de $IMAGE_TAG terminé."
