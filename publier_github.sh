#!/usr/bin/env bash
# Publie ce dépôt d'extensions sur GitHub (dépôt DÉJÀ créé par toi).
# TOUT est pré-rempli ci-dessous. La fenêtre RESTE ouverte à la fin.
#
# PRÉREQUIS (30 secondes, navigateur) :
#   1. Va sur github.com/new
#   2. Nom : mon-depot-extensions  |  Public
#   3. NE coche RIEN (ni README, ni .gitignore, ni licence) -> dépôt vide
#   4. "Create repository"
# Ensuite seulement, lance ce script.
#
# TOKEN : 2 méthodes (le script prend token.txt s'il existe) :
#  A) FIABLE : crée un fichier "token.txt" dans ce dossier avec le
#     Bloc-notes / un éditeur de texte, colle ton token dedans
#     (Ctrl+V y fonctionne), enregistre, puis lance le script.
#     Le script lit le fichier puis le SUPPRIME immédiatement.
#     (token.txt est aussi dans .gitignore : jamais commité.)
#  B) Coller directement dans le terminal : dans Git Bash, utilise
#     CLIC DROIT > Paste ou Maj+Insert (Ctrl+V ne colle PAS dans
#     Git Bash/MinTTY : 1 seul caractère arrive, d'où les HTTP 401).
#
# ⚠️ Ne partage JAMAIS une capture montrant ton token. Si un token
# a déjà été partagé, RÉVOQUE-le sur GitHub et régénères-en un
# nouveau (classique scope "repo" recommandé ; fine-grained :
# Contents = Read and Write sur le dépôt).
set -uo pipefail
cd "$(dirname "$0")"
# Fichiers temporaires locaux (relatifs : compatibles Git Bash/Windows, Linux, Mac)
trap 'rm -f .gh_user.json .gh_headers.txt' EXIT

pause_fin() {
  echo
  read -r -p "Appuie sur Entrée pour fermer..." || true
}

# --- Tout est déjà rempli pour toi (rien à taper ici) ---
GH_USER="sleepundleave-gif"
GH_REPO="mon-depot-extensions"
GIT_NAME="sleepundleave-gif"
GIT_EMAIL="318452111+sleepundleave-gif@users.noreply.github.com"

echo "=== Publication du dépôt d'extensions ==="
echo "GitHub : ${GH_USER}/${GH_REPO} (public)"
echo "Git    : ${GIT_NAME} <${GIT_EMAIL}>"
echo "Dépôt vide déjà créé sur github.com/new ? Sinon, crée-le d'abord (30 s, voir en haut du script)."
echo

# --- Lecture du token : fichier token.txt en priorité, sinon saisie ---
if [ -f token.txt ]; then
  echo "Fichier token.txt trouvé : lecture du token dedans..."
  GH_TOKEN=$(head -n 1 token.txt || true)
  rm -f token.txt
  echo "(token.txt lu puis supprimé)"
  TOKEN_SOURCE="fichier token.txt"
else
  echo "Aucun token.txt : saisie dans le terminal."
  echo "(Git Bash : CLIC DROIT > Paste ou Maj+Insert — PAS Ctrl+V, qui ne colle pas !)"
  echo "(Alternative fiable : crée token.txt dans le Bloc-notes avec ton token,"
  echo " enregistre-le dans ce dossier, puis relance ce script.)"
  read -r -p "Nouveau token GitHub (visible à l'écran, ne partage jamais cette ligne) : " GH_TOKEN
  echo
  TOKEN_SOURCE="saisie terminal"
fi
# Nettoie les espaces invisibles collés par erreur (cause fréquente de HTTP 401)
GH_TOKEN=$(printf '%s' "$GH_TOKEN" | tr -d '[:space:]')
if [ -z "${GH_TOKEN:-}" ]; then
  echo "❌ Token vide : publication annulée, rien n'a été modifié." >&2
  echo "   Crée un nouveau token (classique, scope \"repo\") puis relance le script." >&2
  pause_fin
  exit 1
fi
case "$GH_TOKEN" in
  ghp_*) TOKEN_TYPE="classique (ghp_)";;
  github_pat_*) TOKEN_TYPE="fine-grained (github_pat_)";;
  *) TOKEN_TYPE="INCONNU (copie peut-être incomplète : le début ghp_/github_pat_ manque ?)";;
esac
echo "Token détecté (${TOKEN_SOURCE}) : ${#GH_TOKEN} caractères, type ${TOKEN_TYPE} (valeur non réaffichée)."
if [ ${#GH_TOKEN} -lt 20 ]; then
  echo "❌ Seulement ${#GH_TOKEN} caractère(s) reçu(s) : le collage n'a pas fonctionné !" >&2
  echo "   Dans Git Bash, Ctrl+V ne colle PAS : utilise CLIC DROIT > Paste ou Maj+Insert." >&2
  echo "   Ou utilise la méthode fiable : Bloc-notes -> colle le token dans un" >&2
  echo "   fichier token.txt enregistré dans CE dossier, puis relance le script." >&2
  pause_fin
  exit 1
fi

# --- Étape 0 : valider le token AVANT tout (un 401 ici = token non reconnu) ---
echo
echo "--- Étape 0/3 : validation du token ---"
USER_HTTP=$(curl -s -D .gh_headers.txt -o .gh_user.json -w "%{http_code}" \
  -H "Authorization: Bearer $GH_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  https://api.github.com/user)
if [ "$USER_HTTP" != "200" ]; then
  echo "❌ Token non reconnu par GitHub (HTTP $USER_HTTP)." >&2
  echo "   Ce n'est PAS un problème de droits : le token est invalide," >&2
  echo "   révoqué, expiré ou copié incomplet (espaces/bout manquant)." >&2
  echo "   Recommence : révoque CE token, génère-en un NOUVEAU (classique," >&2
  echo "   scope \"repo\"), copie-le ENTIER d'un coup, puis relance le script." >&2
  pause_fin
  exit 1
fi
LOGIN=$(grep -o '"login": *"[^"]*"' .gh_user.json | head -n 1 | cut -d'"' -f4)
SCOPES=$(grep -i '^x-oauth-scopes:' .gh_headers.txt | cut -d: -f2- | tr -d '\r\n ' || true)
EXPIRY=$(grep -i '^github-authentication-token-expiration:' .gh_headers.txt | cut -d: -f2- | tr -d '\r\n' | sed 's/^ *//' || true)
echo "✅ Token valide, connecté en tant que : $LOGIN"
[ -n "$SCOPES" ] && echo "   Scopes du token : $SCOPES"
[ -n "$EXPIRY" ] && echo "   Expire le : $EXPIRY"
if [ "$LOGIN" != "$GH_USER" ]; then
  echo "❌ Ce token appartient à « $LOGIN », pas à « $GH_USER »." >&2
  echo "   Génère le token sur le compte ${GH_USER}, puis relance le script." >&2
  pause_fin
  exit 1
fi

# 1) Met à jour les URL de repo.json avec ton pseudo / dépôt
GH_USER="$GH_USER" GH_REPO="$GH_REPO" python3 - <<'PY'
import json, os
user, repo = os.environ["GH_USER"], os.environ["GH_REPO"]
with open("repo.json", encoding="utf-8") as f:
    data = json.load(f)
data["index_v2"] = f"https://raw.githubusercontent.com/{user}/{repo}/main/index.pb"
data["meta"]["website"] = f"https://github.com/{user}/{repo}"
with open("repo.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(f"repo.json -> {data['index_v2']}")
PY

# 2) Vérifie que le dépôt (créé par toi dans le navigateur) existe bien
echo
echo "--- Étape 1/3 : vérification du dépôt GitHub ---"
REPO_HTTP=$(curl -s -o /dev/null -w "%{http_code}" \
  -H "Authorization: Bearer $GH_TOKEN" \
  -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/${GH_USER}/${GH_REPO}")
if [ "$REPO_HTTP" != "200" ]; then
  echo "❌ Dépôt ${GH_USER}/${GH_REPO} introuvable ou inaccessible (HTTP $REPO_HTTP)." >&2
  echo "   Crée-le D'ABORD dans ton navigateur :" >&2
  echo "   1. https://github.com/new" >&2
  echo "   2. Nom : ${GH_REPO}  |  Public  |  NE coche RIEN (dépôt vide)" >&2
  echo "   3. Create repository, puis RELANCE ce script." >&2
  pause_fin
  exit 1
fi
echo "✅ Dépôt trouvé : ${GH_USER}/${GH_REPO}"

# 3) Git : init éventuel, commit, push sur main (token en mémoire seulement)
echo
echo "--- Étape 2/3 : préparation Git (commit) ---"
[ -d .git ] || git init -b main
git config user.name "$GIT_NAME"
git config user.email "$GIT_EMAIL"
git add -A
# NB: "déjà à jour" ici = normal : l'envoi sur GitHub, c'est l'étape 3/3.
git commit -m "Dépôt extensions Mihon FR — index.pb" || echo "(déjà à jour localement : aucun fichier nouveau à committer)"
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/${GH_USER}/${GH_REPO}.git"

echo
echo "--- Étape 3/3 : envoi (push) vers GitHub ---"
PUSH_URL="https://x-access-token:${GH_TOKEN}@github.com/${GH_USER}/${GH_REPO}.git"
# Le dépôt distant contient une version antérieure de CE dépôt (publiée depuis
# une autre copie locale) : le push simple est rejeté (non-fast-forward).
# Le contenu de CE dossier est le plus récent -> envoi forcé sécurisé
# (force-with-lease : n'écrase que si le distant est encore la version vérifiée).
git fetch origin main >/dev/null 2>&1 || true
PUSH_OK=1
if git rev-parse --verify -q origin/main >/dev/null 2>&1 && ! git merge-base --is-ancestor origin/main HEAD; then
  echo "⚠️ Historiques divergents détectés (version antérieure déjà publiée)."
  echo "   Envoi forcé sécurisé (force-with-lease) de la version la plus récente..."
  git push --force-with-lease="main:$(git rev-parse origin/main)" "$PUSH_URL" HEAD:main || PUSH_OK=0
else
  git push "$PUSH_URL" HEAD:main || PUSH_OK=0
fi
if [ "$PUSH_OK" != "1" ]; then
  echo "❌ L'envoi a échoué (voir le message ci-dessus)." >&2
  echo "   Token classique : scope \"repo\". Fine-grained : Contents = Read and Write" >&2
  echo "   sur le dépôt ${GH_USER}/${GH_REPO} (à re-sélectionner s'il vient d'être créé)." >&2
  pause_fin
  exit 1
fi
unset GH_TOKEN

echo
echo "✅ Publié avec succès ! URL à ajouter dans Mihon (Paramètres → Parcourir → Dépôts d'extensions) :"
echo "https://raw.githubusercontent.com/${GH_USER}/${GH_REPO}/main/repo.json"
pause_fin
