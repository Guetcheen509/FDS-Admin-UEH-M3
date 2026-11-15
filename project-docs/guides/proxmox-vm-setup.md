---
created: 2026-11-14T00:00:00Z
updated: 2026-11-15T11:59:51Z
---

# Préparer la VM Proxmox de la Fac pour le déploiement continu

Ce guide prépare la VM `devops2` (Ubuntu 26.04, serveur Proxmox de la Fac) à recevoir FDS Admin automatiquement à chaque fusion sur `main`. Il se suit **dans l'ordre**, depuis le terminal de la VM.

> **Où en est-on ?** Étapes A, B et C : prêtes. Étapes D et E (secrets de la VM, pipeline `deploy.yml`) : écrites plus tard, avec leur user story.

## Le principe en une image

Le réseau de la Fac bloque les connexions **entrantes** : ni votre PC ni GitHub ne peuvent ouvrir une connexion vers la VM. Les connexions **sortantes**, elles, passent : la VM joint `github.com` et `ghcr.io`. On installe donc sur la VM un **runner GitHub**, un programme qui appelle lui-même GitHub pour demander « as-tu du travail pour moi ? ». Aucun port n'est ouvert dans le réseau de la Fac.

```text
  git push ──► GitHub : CI (tests) ──► construit les images ──► ghcr.io (registre privé)
                                                                     │
                     VM (réseau de la Fac) : runner ◄────────────────┘
                        télécharge les images ► docker compose up -d ► vérifie /api/v1/health
```

## Avant de commencer : copier-coller les commandes

- Ouvrez **ce fichier sur github.com dans Firefox, sur la VM**. Chaque bloc de commande a un bouton **Copy** en haut à droite. Collez ensuite dans le terminal avec **Ctrl + Maj + V** (dans un terminal, Ctrl + V seul ne colle pas).
- Le dépôt est privé : il faut vous connecter à GitHub dans Firefox. Si la VM est partagée avec d'autres personnes, utilisez une **fenêtre de navigation privée** (Ctrl + Maj + P), puis fermez-la à la fin : votre session GitHub ne reste pas sur la VM.
- **Ne copiez jamais un mot de passe ou un jeton dans un fichier du dépôt, ni dans une capture d'écran.**

---

## Étape A — Faire l'inventaire de la VM (ne modifie rien)

Envoyez une capture du résultat de chaque commande.

**A1. L'adresse IP de la VM sur le réseau de la Fac.**

```bash
hostname -I
```

**A2. L'architecture du processeur** (pour télécharger la bonne version du runner ; on attend `x86_64`).

```bash
uname -m
```

**A3. Les ports dont l'application a besoin (80, 8000, 8080, 5432) sont-ils libres ?** La commande liste tous les ports ouverts sur la VM : la 4ᵉ colonne (*Local Address:Port*) donne le port, la dernière le programme qui l'occupe. Cherchez-y `:80 `, `:8000`, `:8080` et `:5432`. Elle demande le mot de passe de `devops` (rien ne s'affiche pendant la frappe, c'est normal) : c'est aussi la preuve que vous avez les droits d'administrateur (`sudo`).

```bash
sudo ss -tlnp
```

> La commande est volontairement sans guillemets ni filtre : le presse-papiers de la console Proxmox abîme les guillemets `'` lors du collage.

**A4. Docker est-il déjà installé ?** (`command not found` = non, passez à l'étape B.)

```bash
docker --version; docker compose version
```

**A5. Mémoire et disque disponibles.**

```bash
free -h; df -h /
```

---

## Étape B — Installer Docker (si A4 a répondu `command not found`)

**B1. Mettre à jour la liste des logiciels disponibles chez Ubuntu.**

```bash
sudo apt update
```

**B2. Installer le moteur Docker et la commande `docker compose`**, tous deux fournis par Ubuntu (`-y` répond « oui » tout seul).

```bash
sudo apt install -y docker.io docker-compose-v2
```

**B3. Démarrer Docker maintenant (`--now`) et à chaque redémarrage de la VM (`enable`).**

```bash
sudo systemctl enable --now docker
```

**B4. Autoriser l'utilisateur `devops` à utiliser Docker sans `sudo`.** Le runner, qui tournera sous ce compte, en a besoin. ⚠️ Être dans le groupe `docker` équivaut à être administrateur de la VM : ne l'accordez qu'à des comptes de confiance.

```bash
sudo usermod -aG docker devops
```

**B5. Recharger les groupes** : **fermez la session de la VM et rouvrez-la** (ou redémarrez la VM). Sans cela, B6 échoue avec `permission denied`.

**B6. Vérifier.** Docker télécharge une minuscule image de test et l'exécute ; vous devez lire « Hello from Docker! ».

```bash
docker run --rm hello-world
```

---

## Étape C — Installer le runner GitHub et le relier au dépôt

Le runner est un programme de GitHub. GitHub fournit lui-même les commandes exactes, avec la bonne version et un **jeton d'enregistrement** à usage unique : on les prend donc sur sa page, et ce guide explique chacune.

> ⚠️ **VM partagée.** Le dossier `~/actions-runner` appartient à **un autre déploiement** : n'y lancez jamais `./config.sh` et n'y touchez pas. Le runner de FDS Admin vit dans **`~/actions-runner-fds`**, avec son propre service (`actions.runner.Guetcheen509-FDS-Admin-UEH-M3.devops2-proxmox.service`). Plusieurs runners cohabitent sans problème sur une même machine.

**C1. Ouvrir la page du runner sur GitHub** (il faut être administrateur du dépôt) :
dépôt `FDS-Admin-UEH-M3` → **Settings** → **Actions** → **Runners** → bouton vert **New self-hosted runner** → choisir **Linux** et l'architecture **x64**.

La page affiche deux blocs, **Download** et **Configure**. Exécutez-les sur la VM, **dans le dossier personnel** de `devops` (tapez `cd ~` d'abord), ligne par ligne :

| Commande de la page GitHub | Ce qu'elle fait |
|---|---|
| `mkdir actions-runner && cd actions-runner` | Crée le dossier du runner et y entre. **Sur cette VM, remplacez `actions-runner` par `actions-runner-fds`** (voir l'avertissement ci-dessus). |
| `curl -o actions-runner-linux-x64-….tar.gz -L https://github.com/…` | Télécharge le runner depuis GitHub (source officielle). |
| `echo "…  actions-runner-linux-x64-….tar.gz" \| shasum -a 256 -c` | Vérifie que le fichier téléchargé n'a pas été altéré. Il doit afficher `OK`. |
| `tar xzf ./actions-runner-linux-x64-….tar.gz` | Décompresse le runner. |
| `./config.sh --url https://github.com/Guetcheen509/FDS-Admin-UEH-M3 --token …` | Relie ce runner à **votre** dépôt. |

> 🔒 Le **jeton** (`--token …`) prouve à GitHub que vous avez le droit d'ajouter un runner. Il expire au bout d'une heure : ne l'écrivez nulle part et ne l'envoyez à personne. S'il a expiré, rechargez la page GitHub pour en obtenir un nouveau.

**Version courte, à copier telle quelle** (runner v2.338.2, la dernière au 2026-11-15). Prenez seulement le **jeton** sur la page GitHub, à la place de `COLLER_LE_JETON_ICI` :

```bash
cd ~
mkdir actions-runner-fds
cd actions-runner-fds
curl -o actions-runner-linux-x64-2.338.2.tar.gz -L https://github.com/actions/runner/releases/download/v2.338.2/actions-runner-linux-x64-2.338.2.tar.gz
sha256sum actions-runner-linux-x64-2.338.2.tar.gz
```

La dernière commande doit afficher exactement `baebf204307bac6193480852732f0aba2ae97b6c5597c244f4d5558390147c40`. Si ce n'est pas le cas, arrêtez-vous : le fichier est abîmé.

```bash
tar xzf actions-runner-linux-x64-2.338.2.tar.gz
./config.sh --url https://github.com/Guetcheen509/FDS-Admin-UEH-M3 --token COLLER_LE_JETON_ICI --name devops2-proxmox --labels proxmox --unattended
```

`--unattended` répond tout seul aux questions de C2, avec les valeurs ci-dessous.

**C2. Répondre aux questions de `./config.sh`** (seulement si vous n'avez pas utilisé `--unattended`) :

| Question | Réponse |
|---|---|
| *Enter the name of the runner group* | **Entrée** (groupe par défaut) |
| *Enter the name of runner* | `devops2-proxmox` |
| *Enter any additional labels* | `proxmox` — le pipeline ciblera cette étiquette : seul ce runner recevra les déploiements |
| *Enter name of work folder* | **Entrée** (`_work` par défaut) |

**C3. Installer le runner comme service**, pour qu'il démarre tout seul avec la VM et tourne même quand personne n'est connecté (toujours dans `~/actions-runner-fds`). `install devops` : le service tourne sous le compte `devops`, celui qui a le droit d'utiliser Docker (B4).

```bash
sudo ./svc.sh install devops
```

```bash
sudo ./svc.sh start
```

**C4. Vérifier.** Sur la VM, le service doit être `active (running)` :

```bash
sudo ./svc.sh status
```

Sur GitHub (Settings → Actions → Runners), le runner `devops2-proxmox` doit apparaître avec une pastille verte **Idle** : il est en ligne et attend du travail.

> Le dépôt est **privé**, ce qui est indispensable : sur un dépôt public, n'importe qui pourrait proposer une Pull Request qui ferait exécuter son code sur la VM de la Fac.

---

## Étape D — Secrets de la VM *(à venir)*

## Étape E — Pipeline de déploiement `deploy.yml` et premier déploiement *(à venir)*

## En cas de problème

| Symptôme | Cause probable | Que faire |
|---|---|---|
| `permission denied … docker.sock` | B5 n'a pas été fait | Fermer la session et la rouvrir |
| Le runner reste **Offline** sur GitHub | Service arrêté, ou VM sans accès à Internet | `sudo ./svc.sh status`, puis `curl -sI https://github.com \| head -1` |
| `config.sh` : *token expired* ou *Not Found* | Jeton expiré | Recharger la page *New self-hosted runner* et recommencer C1 |
| Ctrl + V ne colle rien dans le terminal | Raccourci du terminal | **Ctrl + Maj + V** |
