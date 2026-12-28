#!/usr/bin/env python3
"""
Ajoute 2 sources demandées le 2026-12-28 :
- MangaKai FR      -> https://mangakai.eu        (fr, nsfw=0, général)
- Hentai Origines  -> https://hentai-origines.fr (fr, nsfw=1, VF adulte)

Idempotent : aucune entrée n'est ajoutée si le package ou le
domaine est déjà présent dans index.json.
Note : les domaines scantrad changent souvent ; vérifier le
baseUrl avant de compiler l'APK correspondant.
"""

import json
import os

# (nom affiché, slug package, baseUrl, langue, code version, nsfw)
NOUVELLES = [
    ("MangaKai", "mangakai", "https://mangakai.eu", "fr", 314, 0),
    ("Hentai Origines", "hentaiorigines", "https://hentai-origines.fr", "fr", 315, 1),
]


def main():
    dossier = os.path.dirname(os.path.abspath(__file__))
    chemin = os.path.join(dossier, "index.json")

    with open(chemin, "r", encoding="utf-8") as f:
        extensions = json.load(f)

    pkgs = {e.get("pkg") for e in extensions}
    urls = {
        s.get("baseUrl", "").rstrip("/").lower()
        for e in extensions for s in e.get("sources", [])
    }
    base_id = 4100000000000000000

    ajoutees, ignorees = [], []
    for i, (nom, slug, base_url, lang, code, nsfw) in enumerate(NOUVELLES):
        pkg = f"eu.kanade.tachiyomi.extension.{lang}.{slug}"
        if pkg in pkgs or base_url.rstrip("/").lower() in urls:
            ignorees.append(nom)
            continue
        version = f"1.4.{code}"
        extensions.append({
            "name": f"Tachiyomi: {nom}",
            "pkg": pkg,
            "apk": f"tachiyomi-{lang}.{slug}-v{version}.apk",
            "lang": lang,
            "code": code,
            "version": version,
            "nsfw": nsfw,
            "sources": [
                {"name": nom, "lang": lang, "baseUrl": base_url,
                 "id": base_id + i * 104729},
            ],
        })
        pkgs.add(pkg)
        urls.add(base_url.rstrip("/").lower())
        ajoutees.append(nom)

    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(extensions, f, ensure_ascii=False, indent=2)

    chemin_min = os.path.join(dossier, "index.min.json")
    with open(chemin_min, "w", encoding="utf-8") as f:
        json.dump(extensions, f, ensure_ascii=False, separators=(",", ":"))

    nb_fr = sum(1 for e in extensions if e.get("lang") == "fr")
    nb_all = sum(1 for e in extensions if e.get("lang") == "all")
    nb_nsfw = sum(1 for e in extensions if e.get("nsfw") == 1)
    print(f"✅ {len(ajoutees)} ajoutée(s) : {', '.join(ajoutees) or '-'}")
    if ignorees:
        print(f"⏭️  Déjà présentes (ignorées) : {', '.join(ignorees)}")
    print(f"📦 Total : {len(extensions)} extensions "
          f"({nb_fr} fr + {nb_all} all), dont {nb_nsfw} en 18+ (nsfw=1)")


if __name__ == "__main__":
    main()
