# 📚 Mon Dépôt Extensions — Mihon / Tachiyomi

Ton propre dépôt d'extensions, complet, au format moderne **`.pb`** (Protobuf).

---

## 🗂️ Contenu du dépôt

| Fichier | Rôle |
|---------|------|
| `index.pb` | ⭐ **Le fichier `.pb`** — l'index binaire Protobuf que Mihon lit |
| `index.json` | Version lisible de l'index (à modifier pour ajouter des extensions) |
| `index.min.json` | Version compacte (compatibilité anciens Tachiyomi) |
| `repo.json` | Descripteur du dépôt (nom, site, clé de signature) |
| `index.html` | Page web listant les extensions téléchargeables |
| `apk/` | Dossier contenant les fichiers `.apk` des extensions |
| `generer_index_pb.py` | Script qui régénère `index.pb` depuis `index.json` |
| `ajouter_extensions_fr_18.py` | Ajoute les extensions FR 18+ (`nsfw=1`) — idempotent |

---

## 🔄 Comment ça marche ?

1. Tu modifies **`index.json`** (ajouter/retirer des extensions).
2. Tu lances **`python3 generer_index_pb.py`** → ça régénère **`index.pb`**.
3. Tu déposes les **`.apk`** dans le dossier `apk/`.
4. Tu publies le dépôt (GitHub, GitLab...).
5. Dans Mihon : **Paramètres → Parcourir → Dépôts d'extensions → Ajouter**, et tu colles l'URL de `repo.json`.

---

## ➕ Ajouter une extension

Dans `index.json`, ajoute un bloc :

```json
{
  "name": "Tachiyomi: NomExtension",
  "pkg": "eu.kanade.tachiyomi.extension.lang.nom",
  "apk": "tachiyomi-lang.nom-v1.4.1.apk",
  "lang": "fr",
  "code": 1,
  "version": "1.4.1",
  "nsfw": 0,
  "sources": [
    { "name": "NomSource", "lang": "fr", "baseUrl": "https://site.com", "id": 123456789 }
  ]
}
```

| Champ | Signification |
|-------|---------------|
| `name` | Nom affiché (préfixe « Tachiyomi: » recommandé) |
| `pkg` | Nom de package Android unique |
| `apk` | Nom du fichier APK dans `apk/` |
| `lang` | Langue : `fr`, `en`, `all`... |
| `code` | Numéro de version interne (à incrémenter à chaque mise à jour) |
| `version` | Version lisible, format `1.4.X` |
| `nsfw` | `0` = tout public, `1` = adulte |
| `sources` | Liste des sites supportés par l'extension |

Puis régénère `index.pb` avec le script. ✅

---

## 🔞 Extensions françaises 18+ (`nsfw=1`)

Catalogue actuel : **57 extensions** (47 `fr` + 10 `all`), dont **13 en 18+** (`nsfw=1`), ajoutées par `ajouter_extensions_fr_18.py` :

| Source | Langue | Domaine |
|--------|--------|---------|
| Pornhwa | fr | pornhwa.fr |
| Scan-Hentai | fr | scan-hentai.net |
| Hentai Scantrad VF | fr | hentai.scantrad-vf.cc |
| HHentai | fr | hhentai.fr |
| X-Manga.net | fr | x-manga.net |
| Hentai Paradise | fr | hentai-paradise.fr |
| YaoiScan FR | fr | yaoiscan.fr |
| Lezhin FR | fr | lezhinfr.com (ex-Delitoon) |
| Toomics FR | fr | toomics.com |
| NHentai | all | nhentai.net |
| Hitomi.la | all | hitomi.la |
| E-Hentai | all | e-hentai.org |
| Pururin | all | pururin.to |
| Hentai Origines | fr | hentai-origines.fr |

> ⚠️ Dans Mihon, active **Contenu adulte (18+)** dans les préférences de contenu pour voir ces sources (elles sont masquées par défaut). Les domaines scantrad changent souvent : vérifie le `baseUrl` avant de compiler l'APK d'une source.
>
> Pour (ré)ajouter cette section : `python3 ajouter_extensions_fr_18.py && python3 generer_index_pb.py`

---

## 🔑 Signature des APK

- Tous les APK doivent être signés avec la **même clé**.
- L'empreinte **SHA-256** de ta clé doit être dans `repo.json` → `meta.signingKeyFingerprint`.
- Mihon vérifie cette empreinte pour s'assurer que les APK viennent bien de toi.

Pour obtenir l'empreinte d'une clé (keystore) :
```
keytool -list -v -keystore ton-keystore.jks -alias ton-alias
```

---

## 📲 Installer le dépôt dans Mihon

1. Publie le dépôt (ex : GitHub).
2. Ouvre **Mihon** → **Parcourir** → **Extensions** → menu **⋮** → **Dépôts d'extensions**.
3. Touche **+** et colle l'URL brute de ton `repo.json`, par exemple :
   ```
   https://raw.githubusercontent.com/ton-compte/mon-depot/main/repo.json
   ```
4. Ton dépôt apparaît dans la liste des extensions ! 🎉

---

## 🚀 Publier le dépôt en public sur GitHub

> 🔐 **Ne colle jamais ton token GitHub dans un chat ou un fichier.** S'il a déjà été partagé, révoque-le (Settings → Developer settings → Personal access tokens) et régénère-en un nouveau (fine-grained : *Contents = Read and Write* ; ou classique : scope `repo`).

1. Crée d'abord le dépôt **vide et public** dans ton navigateur : https://github.com/new → nom `mon-depot-extensions` → Public → **ne coche rien** (ni README, ni .gitignore, ni licence) → *Create repository*.
2. Télécharge/décompresse l'archive sur ton ordinateur, puis lance le script de publication — **tout est déjà pré-rempli** (`sleepundleave-gif` / `mon-depot-extensions`, nom et email Git), il ne te reste qu'à lui donner ton nouveau token : méthode fiable = crée `token.txt` dans le dossier avec le Bloc-notes (colle le token dedans, enregistre) — le script le lit puis le supprime (il est dans `.gitignore`) ; sinon colle-le dans le terminal avec **clic droit > Paste** ou **Maj+Insert** (**Ctrl+V ne colle pas dans Git Bash**). Le script valide le token, vérifie le dépôt, committe et push :

```bash
bash publier_github.sh
```

3. Une fois publié, les URLs à coller dans Mihon / Suwayomi (**modernes**, recommandées) sont :

```
https://raw.githubusercontent.com/sleepundleave-gif/mon-depot-extensions/main/index-v2.json
https://raw.githubusercontent.com/sleepundleave-gif/mon-depot-extensions/main/index.pb
```

> `repo.json` reste utile pour les anciens lecteurs (il contient aussi les champs modernes `name`, `badgeLabel`, `signingKey`, `contact`, `extensionList`), mais les applis modernes (exactement : Mihon 0.21, Suwayomi) lisent directement `index-v2.json` ou `index.pb`. Sans ces champs, elles répondent : *« Fields [badgeLabel, signingKey, contact] are required… »*.
>
> Après toute modification de `index.json` (catalogue legacy), régénère les index modernes avec : `python3 generer_index_pb.py`

---

## 📝 Nommage des APK

Convention : `tachiyomi-[lang].[source]-v[version].apk`

Exemples :
- `tachiyomi-all.multimanga-v1.4.1.apk`
- `tachiyomi-en.asurascans-v1.4.47.apk`
- `tachiyomi-fr.scanfr-v1.4.5.apk`

---

*Dépôt créé pour un usage personnel. Respecte les conditions d'utilisation des sites et les droits d'auteur.*
