#!/usr/bin/env python3
"""
Ajoute les extensions FRANÇAISES 18+ (nsfw=1) au dépôt.

- Sources FR dédiées adulte / hentai / yaoi / manhwa adulte en français
- Sources multi-langues (`all`) adultes qui incluent le français
  (MangaDex FR est déjà au catalogue via l'entrée `all` MangaDex)

Le script est IDEMPOTENT : si le package ou le domaine est déjà
présent dans index.json, l'entrée n'est pas ajoutée en double.

Vérification des domaines faite le 2026-12-28 (recherche web + DNS/HTTP) :
pornhwa.fr, x-manga.net, hentai-paradise.fr, lezhinfr.com, toomics.com,
yaoiscan.fr, hentai.scantrad-vf.cc, scan-hentai.net,
nhentai.net, hitomi.la, e-hentai.org, pururin.to.
Les domaines de sites scantrad changent souvent : vérifier le
baseUrl avant de compiler l'APK correspondant.
"""

import json
import os

# (nom affiché, slug package, baseUrl, langue, code version)
EXTS_18 = [
    # --- FR 18+ : hentai / doujinshi / manhwa adulte en français ---
    ("Pornhwa", "pornhwa", "https://pornhwa.fr", "fr", 301),
    ("Scan-Hentai", "scanhentai", "https://scan-hentai.net", "fr", 302),
    ("Hentai Scantrad VF", "hentaiscantradvf", "https://hentai.scantrad-vf.cc", "fr", 303),
    ("HHentai", "hhentai", "https://hhentai.fr", "fr", 304),
    ("X-Manga.net", "xmanganet", "https://x-manga.net", "fr", 305),
    ("Hentai Paradise", "hentaiparadise", "https://hentai-paradise.fr", "fr", 306),
    ("YaoiScan FR", "yaoiscanfr", "https://yaoiscan.fr", "fr", 307),
    # --- FR 18+ : plateformes manhwa adulte officielles FR ---
    ("Lezhin FR", "lezhinfr", "https://www.lezhinfr.com", "fr", 308),
    ("Toomics FR", "toomicsfr", "https://www.toomics.com", "fr", 309),
    # --- ALL 18+ : multi-langues (inclut le français / tags FR) ---
    ("NHentai", "nhentai", "https://nhentai.net", "all", 310),
    ("Hitomi.la", "hitomi", "https://hitomi.la", "all", 311),
    ("E-Hentai", "ehentai", "https://e-hentai.org", "all", 312),
    ("Pururin", "pururin", "https://pururin.to", "all", 313),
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
    # IDs de source libres, au-dessus des IDs existants (< 2^63)
    base_id = 4000000000000000000

    ajoutees = []
    ignorees = []
    for i, (nom, slug, base_url, lang, code) in enumerate(EXTS_18):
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
            "nsfw": 1,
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
    print(f"✅ {len(ajoutees)} extensions 18+ ajoutées : {', '.join(ajoutees)}")
    if ignorees:
        print(f"⏭️  Déjà présentes (ignorées) : {', '.join(ignorees)}")
    print(f"📦 Total : {len(extensions)} extensions "
          f"({nb_fr} fr + {nb_all} all), dont {nb_nsfw} en 18+ (nsfw=1)")


if __name__ == "__main__":
    main()
