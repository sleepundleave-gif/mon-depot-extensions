#!/usr/bin/env python3
"""
Génère les index MODERNES (Mihon 0.20+/0.21, Suwayomi) à partir de index.json
(format legacy tableau, qui reste le catalogue source).

Produit :
- index-v2.json : Index moderne JSON {name, badgeLabel, signingKey, contact,
  extensionList{extensions[]}} — l'URL à coller dans Mihon/Suwayomi modernes.
- index.pb      : même Index en Protobuf (gzip), schéma vérifié sur l'index
  public Keiyoushi (index.proto TachiyomiX) :
    Index{1:name, 2:badgeLabel, 3:signingKey, 4:contact{1:website,2:discord},
          5:iconUrl, 101:extensionList{1:repeated Extension}}
    Extension{1:name, 2:packageName, 3:resources{1:apkUrl,2:iconUrl,501:jarUrl},
              4:extensionLib, 5:versionCode, 6:versionName,
              7:contentWarning(1=SAFE,2=MIXED,3=NSFW), 8:repeated Source}
    Source{1:id, 2:name, 3:language, 4:homeUrl}
- repo.json     : conserve index_v2 + meta legacy, et ajoute les champs
  modernes au premier niveau (pour que même l'URL repo.json soit acceptée
  par les lecteurs modernes).

signingKey : reprend meta.signingKeyFingerprint de repo.json UNIQUEMENT si
c'est une vraie empreinte hexadécimale de 64 caractères ; sinon "" (vide =
magasin non signé, aucun APK ne sera considéré de confiance tant que la
vraie clé n'est pas publiée — normal tant qu'il n'y a aucun APK signé).

Utilisation : python3 generer_index_pb.py   (aucune dépendance)
"""

import gzip
import json
import os
import re

BADGE_LABEL = "FR"
STORE_NAME = "Mon Dépôt Extensions"
WARNINGS = {"CONTENT_WARNING_SAFE": 1, "CONTENT_WARNING_MIXED": 2, "CONTENT_WARNING_NSFW": 3}


# ---------- Encodage Protobuf (wire format) ----------

def varint(n):
    out = b""
    n &= 0xFFFFFFFFFFFFFFFF
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out += bytes([b | 0x80])
        else:
            out += bytes([b])
            break
    return out


def tag(field, wire):
    return varint((field << 3) | wire)


def string_field(field, s):
    data = s.encode("utf-8")
    return tag(field, 2) + varint(len(data)) + data


def int_field(field, n):
    return tag(field, 0) + varint(int(n))


def message_field(field, msg_bytes):
    return tag(field, 2) + varint(len(msg_bytes)) + msg_bytes


# ---------- Construction de l'Index moderne ----------

def signing_key(repo):
    fp = str(repo.get("meta", {}).get("signingKeyFingerprint", "")).strip()
    return fp.lower() if re.fullmatch(r"[0-9a-fA-F]{64}", fp) else ""


def icon_url(website):
    parts = website.rstrip("/").split("/")
    owner, repo_name = parts[-2], parts[-1]
    return f"https://raw.githubusercontent.com/{owner}/{repo_name}/main/icon.png"


def apk_url(website, apk):
    parts = website.rstrip("/").split("/")
    owner, repo_name = parts[-2], parts[-1]
    return f"https://raw.githubusercontent.com/{owner}/{repo_name}/main/apk/{apk}"


def modern_extension(ext, website, icon):
    name = ext.get("name", "")
    if name.startswith("Tachiyomi: "):
        name = name[len("Tachiyomi: "):]
    version = str(ext.get("version", "1.4.1"))
    lib_parts = version.split(".")[:2]
    resources = {"apkUrl": apk_url(website, ext.get("apk", "")),
                 "iconUrl": ext.get("icon") or icon}
    if ext.get("jar"):
        resources["jarUrl"] = apk_url(website, ext["jar"])
    return {
        "name": name,
        "packageName": ext.get("pkg", ""),
        "resources": resources,
        "extensionLib": ".".join(lib_parts) if len(lib_parts) == 2 else "1.4",
        "versionCode": str(ext.get("code", 0)),
        "versionName": version,
        "contentWarning": ext.get("contentWarning") or ("CONTENT_WARNING_NSFW" if ext.get("nsfw") == 1
                            else "CONTENT_WARNING_SAFE"),
        "sources": [
            {
                "id": str(src.get("id", 0)),
                "name": src.get("name", ""),
                "language": src.get("lang", ""),
                "homeUrl": src.get("baseUrl", ""),
            }
            for src in ext.get("sources", [])
        ],
    }


def build_modern_index(extensions, repo):
    website = repo.get("meta", {}).get("website", "")
    icon = icon_url(website)
    return {
        "name": STORE_NAME,
        "badgeLabel": BADGE_LABEL,
        "signingKey": signing_key(repo),
        "contact": {"website": website, "discord": None},
        "iconUrl": icon,
        "extensionList": {
            "extensions": [modern_extension(e, website, icon) for e in extensions]
        },
        "extensionListUrl": None,
    }


# ---------- Encodage Protobuf de l'Index moderne ----------

def encode_source(src):
    out = b""
    out += int_field(1, int(src["id"]))
    out += string_field(2, src["name"])
    out += string_field(3, src["language"])
    out += string_field(4, src["homeUrl"])
    return out


def encode_extension(ext):
    out = b""
    out += string_field(1, ext["name"])
    out += string_field(2, ext["packageName"])
    resources = string_field(1, ext["resources"]["apkUrl"])
    resources += string_field(2, ext["resources"]["iconUrl"])
    if ext["resources"].get("jarUrl"):
        resources += string_field(501, ext["resources"]["jarUrl"])
    out += message_field(3, resources)
    out += string_field(4, ext["extensionLib"])
    out += int_field(5, int(ext["versionCode"]))
    out += string_field(6, ext["versionName"])
    out += int_field(7, WARNINGS[ext["contentWarning"]])
    for src in ext["sources"]:
        out += message_field(8, encode_source(src))
    return out


def encode_index(index):
    out = b""
    out += string_field(1, index["name"])
    out += string_field(2, index["badgeLabel"])
    if index["signingKey"]:
        out += string_field(3, index["signingKey"])
    contact = string_field(1, index["contact"]["website"])
    if index["contact"].get("discord"):
        contact += string_field(2, index["contact"]["discord"])
    out += message_field(4, contact)
    if index.get("iconUrl"):
        out += string_field(5, index["iconUrl"])
    ext_list = b"".join(message_field(1, encode_extension(e))
                        for e in index["extensionList"]["extensions"])
    out += message_field(101, ext_list)
    return out


# ---------- Génération ----------

def main():
    dossier = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(dossier, "index.json"), encoding="utf-8") as f:
        extensions = json.load(f)
    with open(os.path.join(dossier, "repo.json"), encoding="utf-8") as f:
        repo = json.load(f)

    index = build_modern_index(extensions, repo)

    # index-v2.json (moderne, lisible)
    chemin_json = os.path.join(dossier, "index-v2.json")
    with open(chemin_json, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    # index.pb (moderne, protobuf gzip)
    chemin_pb = os.path.join(dossier, "index.pb")
    with gzip.open(chemin_pb, "wb") as f:
        f.write(encode_index(index))

    # repo.json : champs modernes au premier niveau EN PLUS du legacy
    repo.update(index)
    with open(os.path.join(dossier, "repo.json"), "w", encoding="utf-8") as f:
        json.dump(repo, f, ensure_ascii=False, indent=2)

    print(f"✅ index-v2.json + index.pb générés : {len(extensions)} extension(s)"
          f" | index.pb = {os.path.getsize(chemin_pb)} octets"
          f" | signingKey = {'définie' if index['signingKey'] else 'vide (placeholder en attendant un vrai APK signé)'}")


if __name__ == "__main__":
    main()
