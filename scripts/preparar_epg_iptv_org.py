#!/usr/bin/env python3
"""Prepara um XMLTV do iptv-org/epg e cria aliases seguros para os tvg-id da playlist."""

from __future__ import annotations

import copy
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path


def playlist_ids(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    return list(dict.fromkeys(re.findall(r'tvg-id="([^"]+)"', text)))


def main() -> int:
    if len(sys.argv) != 5:
        print("Uso: preparar_epg_iptv_org.py fonte.xml Tv.m3u destino.xml cobertura.json", file=sys.stderr)
        return 2

    source_path, playlist_path, output_path, report_path = map(Path, sys.argv[1:])
    if not source_path.is_file() or source_path.stat().st_size == 0:
        raise SystemExit("ERRO: o XMLTV de origem não existe ou está vazio.")

    tree = ET.parse(source_path)
    root = tree.getroot()
    channel_elements = root.findall("channel")
    programme_elements = root.findall("programme")
    if not channel_elements or not programme_elements:
        raise SystemExit("ERRO: a origem não contém canais e programas XMLTV; publicação cancelada.")

    channels: dict[str, ET.Element] = {}
    programmes: dict[str, list[ET.Element]] = defaultdict(list)
    for channel in channel_elements:
        channel_id = channel.get("id")
        if channel_id:
            channels.setdefault(channel_id, channel)
    for programme in programme_elements:
        channel_id = programme.get("channel")
        if channel_id:
            programmes[channel_id].append(programme)

    # Só considera candidatos que realmente tenham programação no XML recebido.
    by_base: dict[str, set[str]] = defaultdict(set)
    for channel_id in channels:
        if programmes.get(channel_id):
            by_base[channel_id.split("@", 1)[0]].add(channel_id)

    requested_ids = playlist_ids(playlist_path)
    exact: list[str] = []
    aliases: list[dict[str, str]] = []
    unmatched: list[str] = []
    new_channels: list[ET.Element] = []
    new_programmes: list[ET.Element] = []

    for playlist_id in requested_ids:
        if programmes.get(playlist_id):
            exact.append(playlist_id)
            continue

        candidates = sorted(by_base.get(playlist_id, set()))
        if len(candidates) != 1:
            unmatched.append(playlist_id)
            continue

        source_id = candidates[0]
        # Não cria um segundo <channel id> se já houver um nó com o ID de destino.
        if playlist_id not in channels:
            channel_copy = copy.deepcopy(channels[source_id])
            channel_copy.set("id", playlist_id)
            new_channels.append(channel_copy)
            channels[playlist_id] = channel_copy

        for programme in programmes[source_id]:
            programme_copy = copy.deepcopy(programme)
            programme_copy.set("channel", playlist_id)
            new_programmes.append(programme_copy)

        programmes[playlist_id].extend(new_programmes[-len(programmes[source_id]):])
        aliases.append({"playlist_id": playlist_id, "source_id": source_id})

    # XMLTV exige os elementos <channel> antes dos <programme>.
    first_programme_index = next(
        (index for index, element in enumerate(list(root)) if element.tag == "programme"),
        len(root),
    )
    for offset, channel in enumerate(new_channels):
        root.insert(first_programme_index + offset, channel)
    root.extend(new_programmes)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_output = output_path.with_suffix(output_path.suffix + ".tmp")
    tree.write(temp_output, encoding="utf-8", xml_declaration=True)
    temp_output.replace(output_path)

    report = {
        "generator": "iptv-org/epg",
        "playlist": str(playlist_path),
        "unique_playlist_ids": len(requested_ids),
        "matched_exact": len(exact),
        "matched_by_verified_base_id": len(aliases),
        "unmatched": len(unmatched),
        "programmes_in_published_xml": len(root.findall("programme")),
        "channels_in_published_xml": len(root.findall("channel")),
        "aliases": aliases,
        "unmatched_ids": unmatched,
        "coverage_is_complete": not unmatched,
        "note": "Cobertura parcial é possível. IDs sem correspondência comprovada não são inventados.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"EPG validado: {report['channels_in_published_xml']} canais, "
        f"{report['programmes_in_published_xml']} programas; "
        f"{len(exact)} IDs exatos, {len(aliases)} aliases seguros, "
        f"{len(unmatched)} sem correspondência."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
