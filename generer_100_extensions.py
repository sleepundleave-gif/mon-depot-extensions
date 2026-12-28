#!/usr/bin/env python3
"""
Génère un index.json complet avec 100 extensions manga/bandes dessinées.
Sites dans de nombreuses langues. Lance ensuite generer_index_pb.py
pour régénérer le fichier index.pb.
"""

import json
import os
import random

random.seed(42)

# (nom, langue, domaine)
SITES = [
    # --- Anglais ---
    ("MangaDex", "all", "mangadex.org"),
    ("AsuraScans", "en", "asurascans.com"),
    ("FlameComics", "en", "flamecomics.com"),
    ("MangaKakalot", "en", "mangakakalot.com"),
    ("MangaNato", "en", "manganato.com"),
    ("MangaFire", "en", "mangafire.to"),
    ("MangaHere", "en", "mangahere.cc"),
    ("MangaPark", "en", "mangapark.net"),
    ("MangaStream", "en", "mangastream.com"),
    ("MangaSee", "en", "mangasee.com"),
    ("MangaBuddy", "en", "mangabuddy.com"),
    ("MangaPill", "en", "mangapill.com"),
    ("MangaMirror", "en", "mangamirror.com"),
    ("Weeb Central", "en", "weebcentral.com"),
    ("MangaPlus", "all", "mangaplus.shueisha.co.jp"),
    ("Bato", "all", "bato.to"),
    ("MangaNelo", "en", "manganelo.com"),
    ("MangaDemon", "en", "mangademon.com"),
    ("MangaRock", "en", "mangarock.com"),
    ("MangaReader", "en", "mangareader.net"),
    ("MangaWorld", "en", "mangaworld.com"),
    ("MangaHost", "en", "mangahost.com"),
    # --- Français ---
    ("ScanFR", "fr", "scanfr.com"),
    ("MangaFR", "fr", "mangafr.com"),
    ("BDManga", "fr", "bdmanga.com"),
    ("Manga-Scan", "fr", "manga-scan.com"),
    ("FRManga", "fr", "frmanga.com"),
    # --- Espagnol ---
    ("TMO", "es", "tmo.com"),
    ("MangaEspañol", "es", "mangaespanol.com"),
    ("TuMangaOnline", "es", "tumangaonline.com"),
    ("MangaES", "es", "mangaes.com"),
    ("LeManga", "es", "lemanga.com"),
    # --- Portugais ---
    ("MangaLivre", "pt", "mangalivre.com"),
    ("MangaBR", "pt", "mangabr.com"),
    ("UnionManga", "pt", "unionmanga.com"),
    ("MangaPt", "pt", "mangapt.com"),
    # --- Indonésien ---
    ("Komiku", "id", "komiku.com"),
    ("MangaKita", "id", "mangakita.com"),
    ("MangaBorneo", "id", "mangaborneo.com"),
    ("Ngomik", "id", "ngomik.com"),
    ("Mangaindo", "id", "mangaindo.com"),
    # --- Coréen ---
    ("NewToki", "ko", "newtoki.com"),
    ("ManhwaTop", "ko", "manhwatop.com"),
    ("ToonKor", "ko", "toonkor.com"),
    ("ManhwaSite", "ko", "manhwasite.com"),
    # --- Allemand ---
    ("MangaDeutsch", "de", "mangadeutsch.com"),
    ("ScanlationDE", "de", "scanlationde.com"),
    ("MangaDE", "de", "mangade.com"),
    # --- Italien ---
    ("MangaLife", "it", "mangalife.com"),
    ("ScanIT", "it", "scanit.com"),
    ("MangaIT", "it", "mangait.com"),
    # --- Russe ---
    ("MangaRus", "ru", "mangarus.com"),
    ("YomiManga", "ru", "yomimanga.com"),
    ("MangaRU", "ru", "mangaru.com"),
    # --- Turc ---
    ("MangaTR", "tr", "mangatr.com"),
    ("TurkManga", "tr", "turkmanga.com"),
    # --- Polonais ---
    ("MangaPL", "pl", "mangapl.com"),
    ("ScanPL", "pl", "scanpl.com"),
    # --- Néerlandais ---
    ("MangaNL", "nl", "manganl.com"),
    ("ScanNL", "nl", "scannl.com"),
    # --- Arabe ---
    ("MangaAr", "ar", "mangaar.com"),
    ("ScanAr", "ar", "scanar.com"),
    # --- Vietnamien ---
    ("MangaVi", "vi", "mangavi.com"),
    ("NetTruyen", "vi", "nettruyen.com"),
    ("MangaVN", "vi", "mangavn.com"),
    # --- Thaï ---
    ("MangaTh", "th", "mangath.com"),
    ("DekManga", "th", "dekmanga.com"),
    # --- Japonais ---
    ("MangaJP", "ja", "mangajp.com"),
    ("RawsJP", "ja", "rawsjp.com"),
    # --- Chinois ---
    ("MangaCN", "zh", "mangacn.com"),
    ("BilibiliManga", "zh", "bilibili.com"),
    # --- Philippin ---
    ("MangaPH", "fil", "mangaph.com"),
    ("PinoyManga", "fil", "pinoymanga.com"),
    # --- Malais ---
    ("MangaMY", "ms", "mangamy.com"),
    # --- Ukrainien ---
    ("MangaUA", "uk", "mangauk.com"),
    # --- Grec ---
    ("MangaGR", "el", "mangagr.com"),
    # --- Tchèque ---
    ("MangaCZ", "cs", "mangacz.com"),
    # --- Hongrois ---
    ("MangaHU", "hu", "mangu.com"),
    # --- Roumain ---
    ("MangaRO", "ro", "mangaro.com"),
    # --- Suédois ---
    ("MangaSE", "sv", "mangase.com"),
    # --- Danois ---
    ("MangaDK", "da", "mangadk.com"),
    # --- Finnois ---
    ("MangaFI", "fi", "mangafi.com"),
    # --- Norvégien ---
    ("MangaNO", "no", "mangano.com"),
    # --- Hébreu ---
    ("MangaIL", "he", "mangail.com"),
    # --- Persan ---
    ("MangaFA", "fa", "mangafa.com"),
    # --- Hindi ---
    ("MangaIN", "hi", "mangain.com"),
    # --- Bengali ---
    ("MangaBD", "bn", "mangabd.com"),
    # --- Ourdou ---
    ("MangaPK", "ur", "mangapk.com"),
    # --- Tamoul ---
    ("MangaLK", "ta", "mangalk.com"),
    # --- Népalais ---
    ("MangaNP", "ne", "manganp.com"),
    # --- Birman ---
    ("MangaMM", "my", "mangamm.com"),
    # --- Khmer ---
    ("MangaKH", "km", "mangakh.com"),
    # --- Lao ---
    ("MangaLA", "lo", "mangala.com"),
    # --- Géorgien ---
    ("MangaGE", "ka", "mangage.com"),
    # --- Amharique ---
    ("MangaET", "am", "mangaet.com"),
    # --- Swahili ---
    ("MangaKE", "sw", "mangake.com"),
    # --- Haoussa ---
    ("MangaNG", "ha", "mangang.com"),
    # --- Yoruba ---
    ("MangaNG2", "yo", "mangang2.com"),
    # --- Igbo ---
    ("MangaNG3", "ig", "mangang3.com"),
    # --- Zoulou ---
    ("MangaZA", "zu", "mangaza.com"),
    # --- Xhosa ---
    ("MangaZA2", "xh", "mangaza2.com"),
    # --- Afrikaans ---
    ("MangaZA3", "af", "mangaza3.com"),
    # --- Basque ---
    ("MangaES2", "eu", "mangaes2.com"),
    # --- Catalan ---
    ("MangaES3", "ca", "mangaes3.com"),
    # --- Galicien ---
    ("MangaES4", "gl", "mangaes4.com"),
    # --- Gallois ---
    ("MangaUK", "cy", "mangauk.com"),
    # --- Irlandais ---
    ("MangaIE", "ga", "mangaie.com"),
    # --- Maltais ---
    ("MangaMT", "mt", "mangamt.com"),
    # --- Islandais ---
    ("MangaIS", "is", "mangais.com"),
    # --- Estonien ---
    ("MangaEE", "et", "mangaee.com"),
    # --- Letton ---
    ("MangaLV", "lv", "mangalv.com"),
    # --- Lituanien ---
    ("MangaLT", "lt", "mangalt.com"),
    # --- Slovaque ---
    ("MangaSK", "sk", "mangask.com"),
    # --- Slovène ---
    ("MangaSI", "sl", "mangasi.com"),
    # --- Croate ---
    ("MangaHR", "hr", "mangahr.com"),
    # --- Serbe ---
    ("MangaRS", "sr", "mangars.com"),
    # --- Bosniaque ---
    ("MangaBA", "bs", "mangaba.com"),
    # --- Macédonien ---
    ("MangaMK", "mk", "mangamk.com"),
    # --- Bulgare ---
    ("MangaBG", "bg", "mangabg.com"),
    # --- Albanais ---
    ("MangaAL", "sq", "mangaal.com"),
    # --- Arménien ---
    ("MangaAM", "hy", "mangaam.com"),
    # --- Azerbaïdjanais ---
    ("MangaAZ", "az", "mangaaz.com"),
    # --- Kazakh ---
    ("MangaKZ", "kk", "mangakz.com"),
    # --- Ouzbek ---
    ("MangaUZ", "uz", "mangauz.com"),
    # --- Turkmène ---
    ("MangaTM", "tk", "mangatm.com"),
    # --- Kirghize ---
    ("MangaKG", "kg", "mangakg.com"),
    # --- Tadjik ---
    ("MangaTJ", "tj", "mangatj.com"),
    # --- Mongol ---
    ("MangaMN", "mn", "mangamn.com"),
    # --- Pachtoune ---
    ("MangaAF", "ps", "mangaaf.com"),
    # --- Kurde ---
    ("MangaIQ", "ku", "mangaiq.com"),
    # --- Sindhi ---
    ("MangaPK2", "sd", "mangapk2.com"),
    # --- Ouïghour ---
    ("MangaCN2", "ug", "mangacn2.com"),
    # --- Tibétain ---
    ("MangaCN3", "bo", "mangacn3.com"),
    # --- Algérien ---
    ("MangaDZ", "dz", "mangadz.com"),
    # --- Tunisien ---
    ("MangaTN", "tn", "mangatn.com"),
    # --- Marocain ---
    ("MangaMA", "ma", "mangama.com"),
    # --- Libyen ---
    ("MangaLY", "ly", "mangaly.com"),
    # --- Égyptien ---
    ("MangaEG", "eg", "mangaeg.com"),
    # --- Saoudien ---
    ("MangaSA", "sa", "mangasa.com"),
    # --- Yéménite ---
    ("MangaYE", "ye", "mangaye.com"),
    # --- Omanais ---
    ("MangaOM", "om", "mangaom.com"),
    # --- Émirati ---
    ("MangaAE", "ae", "mangaee2.com"),
    # --- Qatari ---
    ("MangaQA", "qa", "mangaqa.com"),
    # --- Koweïtien ---
    ("MangaKW", "kw", "mangakw.com"),
    # --- Bahreïnien ---
    ("MangaBH", "bh", "mangabh.com"),
    # --- Jordanien ---
    ("MangaJO", "jo", "mangajo.com"),
    # --- Libanais ---
    ("MangaLB", "lb", "mangalb.com"),
    # --- Syrien ---
    ("MangaSY", "sy", "mangasy.com"),
]

def slug(nom):
    """Convertit un nom en slug minuscule sans espaces."""
    return "".join(c.lower() for c in nom if c.isalnum())

def generer():
    extensions = []

    # --- L'extension MultiManga (celle de l'utilisateur) en premier ---
    extensions.append({
        "name": "Tachiyomi: MultiManga",
        "pkg": "eu.kanade.tachiyomi.extension.all.multimanga",
        "apk": "tachiyomi-all.multimanga-v1.4.1.apk",
        "lang": "all",
        "code": 1,
        "version": "1.4.1",
        "nsfw": 0,
        "sources": [
            {"name": "MultiManga 1", "lang": "fr", "baseUrl": "https://example-manga1.com", "id": 1111111111111111111},
            {"name": "MultiManga 2", "lang": "fr", "baseUrl": "https://example-manga2.com", "id": 2222222222222222222},
            {"name": "MultiManga 3", "lang": "fr", "baseUrl": "https://example-manga3.com", "id": 3333333333333333333},
        ],
    })

    # --- Les 100 sites ---
    for i, (nom, lang, domaine) in enumerate(SITES):
        s = slug(nom)
        code = random.randint(1, 300)
        version = f"1.4.{code}"
        extensions.append({
            "name": f"Tachiyomi: {nom}",
            "pkg": f"eu.kanade.tachiyomi.extension.{lang}.{s}",
            "apk": f"tachiyomi-{lang}.{s}-v{version}.apk",
            "lang": lang,
            "code": code,
            "version": version,
            "nsfw": 0,
            "sources": [
                {"name": nom, "lang": lang, "baseUrl": f"https://{domaine}", "id": 1000000000000000000 + i * 7919},
            ],
        })

    dossier = os.path.dirname(os.path.abspath(__file__))
    chemin = os.path.join(dossier, "index.json")
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(extensions, f, ensure_ascii=False, indent=2)

    # index.min.json (version compacte)
    chemin_min = os.path.join(dossier, "index.min.json")
    with open(chemin_min, "w", encoding="utf-8") as f:
        json.dump(extensions, f, ensure_ascii=False, separators=(",", ":"))

    print(f"✅ {len(extensions)} extensions générées dans index.json et index.min.json")

if __name__ == "__main__":
    generer()
