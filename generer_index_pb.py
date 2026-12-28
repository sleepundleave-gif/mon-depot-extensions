#!/usr/bin/env python3
"""
Génère le fichier index.pb (Protobuf) à partir de index.json.

Le fichier index.pb est le format binaire que Mihon/Tachiyomi lit
pour connaître les extensions disponibles dans ton dépôt.
Il est compressé en gzip.

Utilisation :
    python3 generer_index_pb.py

Prérequis : aucun (encodage Protobuf manuel, sans dépendance).
"""

import json
import gzip
import os

# ---------- Encodage Protobuf (wire format) ----------

def varint(n):
    """Encode un entier en varint protobuf."""
    out = b""
    n = n & 0xFFFFFFFFFFFFFFFF  # gère les entiers signés 64 bits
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
    """Construit le tag d'un champ (field_number << 3 | wire_type)."""
    return varint((field << 3) | wire)

def string_field(field, s):
    """Champ de type string (wire_type 2)."""
    data = s.encode("utf-8")
    return tag(field, 2) + varint(len(data)) + data

def int_field(field, n):
    """Champ de type entier (wire_type 0 = varint)."""
    return tag(field, 0) + varint(n)

def message_field(field, msg_bytes):
    """Champ de type message imbriqué (wire_type 2)."""
    return tag(field, 2) + varint(len(msg_bytes)) + msg_bytes

# ---------- Schéma de l'index ----------
# Extension : name=1, pkg=2, apk=3, lang=4, code=5, version=6, nsfw=7, sources=8
# Source    : name=1, lang=2, baseUrl=3, id=4
# Index     : extensions=1 (répété)

def encode_source(src):
    out = b""
    out += string_field(1, src.get("name", ""))
    out += string_field(2, src.get("lang", ""))
    out += string_field(3, src.get("baseUrl", ""))
    out += int_field(4, int(src.get("id", 0)))
    return out

def encode_extension(ext):
    out = b""
    out += string_field(1, ext.get("name", ""))
    out += string_field(2, ext.get("pkg", ""))
    out += string_field(3, ext.get("apk", ""))
    out += string_field(4, ext.get("lang", ""))
    out += int_field(5, int(ext.get("code", 0)))
    out += string_field(6, ext.get("version", ""))
    out += int_field(7, int(ext.get("nsfw", 0)))
    for src in ext.get("sources", []):
        out += message_field(8, encode_source(src))
    return out

def encode_index(extensions):
    out = b""
    for ext in extensions:
        out += message_field(1, encode_extension(ext))
    return out

# ---------- Génération ----------

def main():
    dossier = os.path.dirname(os.path.abspath(__file__))
    chemin_json = os.path.join(dossier, "index.json")
    chemin_pb = os.path.join(dossier, "index.pb")

    with open(chemin_json, "r", encoding="utf-8") as f:
        extensions = json.load(f)

    binaire = encode_index(extensions)

    # Compression gzip (format attendu par Mihon)
    with gzip.open(chemin_pb, "wb") as f:
        f.write(binaire)

    taille = os.path.getsize(chemin_pb)
    print(f"✅ index.pb généré : {len(extensions)} extension(s), {taille} octets")

if __name__ == "__main__":
    main()
