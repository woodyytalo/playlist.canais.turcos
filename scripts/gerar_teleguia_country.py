#!/usr/bin/env python3
"""Build a combined Turkish XMLTV guide from trusted public feeds.

Only exact tvg-id matches are imported. Every playlist channel is emitted in
<channel>; channels without source programmes remain present without invented
schedule data.
"""
import gzip
import io
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from collections import OrderedDict

PLAYLIST_URL = os.environ.get(
    "PLAYLIST_URL",
    "https://raw.githubusercontent.com/woodyytalo/playlist.canais.turcos/github/workflows/atualizar-logos.yml/Tv.m3u",
)
OUTPUT = os.environ.get("OUTPUT", "Teleguia-Country.xml")
SOURCES = [
    ("Open-EPG Turkey1", "https://www.open-epg.com/files/turkey1.xml.gz"),
    ("Open-EPG Turkey2", "https://www.open-epg.com/files/turkey2.xml.gz"),
    ("Open-EPG Turkey3", "https://www.open-epg.com/files/turkey3.xml.gz"),
    ("Open-EPG Turkey4", "https://www.open-epg.com/files/turkey4.xml.gz"),
    ("EPGShare TR1", "https://epgshare01.online/epgshare01/epg_ripper_TR1.xml.gz"),
    ("EPGShare TR3", "https://epgshare01.online/epgshare01/epg_ripper_TR3.xml.gz"),
]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TeleguiaCountry/1.0"})
    with urllib.request.urlopen(req, timeout=90) as response:
        data = response.read()
    if data[:2] == b"\\x1f\\x8b":
        data = gzip.decompress(data)
    return data

def parse_playlist(text):
    channels = OrderedDict()
    current = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            def attr(key):
                m = re.search(r'\\b' + re.escape(key) + r'="([^"]*)"', line)
                return m.group(1) if m else ""
            name = line.rsplit(",", 1)[-1].strip()
            current = {
                "id": attr("tvg-id"),
                "name": attr("tvg-name") or name,
                "group": attr("group-title") or "Sem categoria",
            }
            if current["id"]:
                channels.setdefault(current["id"], current)
    return channels

def main():
    playlist = get(PLAYLIST_URL).decode("utf-8-sig", errors="replace")
    channels = parse_playlist(playlist)
    if not channels:
        raise RuntimeError("Nenhum tvg-id encontrado na playlist.")
    programmes = OrderedDict()
    source_stats = []
    for label, url in SOURCES:
        try:
            raw = get(url)
            root = ET.fromstring(raw)
            count = 0
            for p in root.findall("programme"):
                cid = p.get("channel", "")
                if cid not in channels:
                    continue
                key = (cid, p.get("start", ""), p.get("stop", ""), (p.findtext("title") or "").strip())
                if key not in programmes:
                    programmes[key] = ET.fromstring(ET.tostring(p, encoding="utf-8"))
                    count += 1
            source_stats.append((label, "ok", count))
            print(f"{label}: {count} programas compatíveis")
        except Exception as exc:
            source_stats.append((label, "erro", 0))
            print(f"{label}: FALHA: {exc}", file=sys.stderr)

    tv = ET.Element("tv", {"generator-info-name": "Teleguia-Country", "generator-info-url": "https://github.com/woodyytalo/playlist.canais.turcos"})
    by_group = OrderedDict()
    for cid, info in channels.items():
        by_group.setdefault(info["group"], []).append((cid, info))
    for group, items in by_group.items():
        tv.append(ET.Comment(" Categoria: " + group + " "))
        for cid, info in items:
            ch = ET.SubElement(tv, "channel", {"id": cid})
            ET.SubElement(ch, "display-name").text = info["name"]
    for p in programmes.values():
        tv.append(p)
    ET.indent(tv, space="  ")
    ET.ElementTree(tv).write(OUTPUT, encoding="utf-8", xml_declaration=True)
    matched = {key[0] for key in programmes}
    print(f"Gerado {OUTPUT}: {len(channels)} canais únicos, {len(programmes)} programas, {len(matched)} canais com programação.")
    print(f"Canais sem programação: {len(set(channels) - matched)}")
    if not programmes:
        raise RuntimeError("Nenhuma programação real correspondeu aos tvg-id; XML não será publicado.")
    if len(channels) < 200:
        raise RuntimeError(f"Esperados pelo menos 200 IDs únicos; encontrados {len(channels)}.")
    with open("teleguia-report.txt", "w", encoding="utf-8") as report:
        report.write(f"Canais únicos: {len(channels)}\\nProgramas: {len(programmes)}\\nCanais com programas: {len(matched)}\\n")
        report.write("Fontes consultadas:\\n")
        for label, status, count in source_stats:
            report.write(f"- {label}: {status}, {count} programas compatíveis\\n")

if __name__ == "__main__":
    main()
