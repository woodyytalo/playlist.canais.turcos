#!/usr/bin/env python3
"""Preenche somente logos vazias de Tv.m3u; preserva streams e metadados."""
from __future__ import annotations
import csv
import re
import time
import unicodedata
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from PIL import Image
from io import BytesIO

PLAYLIST = Path("Tv.m3u")
OUT = Path("logos-turcas-catalogo/logos-fallback")
RAW_BASE = "https://raw.githubusercontent.com/woodyytalo/playlist.canais.turcos/github/workflows/atualizar-logos.yml/"

# Fontes de imagem identificadas para canais específicos. Quando uma fonte
# não responder com uma imagem válida, será criada uma logo vetorial de reserva.
LOGOS = {
    "BabyFirst TV": "",
    "Cartoon Network Türkiye": "",
    "Spacetoon Türkiye": "",
    "Bloomberg HT 2": "https://raw.githubusercontent.com/tv-logo/tv-logos/main/countries/turkey/bloomberg-ht-tr.png",
    "DHA": "https://i.imgur.com/VZhag2x.png",
    "4U TV": "https://raw.githubusercontent.com/shayanline/iptv-iran/main/assets/logos/4UTV.tr.png",
    "Kanal D Drama": "https://i.imgur.com/WIeZMKT.png",
    "Tabii": "",
    "Fashion One": "https://i.ibb.co/HV0x9JZ/fashion-one.png",
    "MOR TV": "",
    "Natural TV": "https://i.imgur.com/rfcJ674.png",
    "Grand Cinema": "https://www.lyngsat.com/logo/tv/gg/grand-cinema.png",
    "Arzu Film": "",
    "1Mus": "",
    "30A Music": "",
    "Play TV": "",
    "Kral Pop": "https://i.ibb.co/vk0bKz0/kral-pop.png",
    "NR1 Fashion One": "https://i.ibb.co/HV0x9JZ/fashion-one.png",
    "Dost": "",
    "Company TV": "",
    "Güçlü TV": "",
    "Now 70 s": "",
    "Now 80 s": "",
    "NOW ROCK": "",
    "IQ Channel": "",
    "TopPop": "https://assets.tvcdn.net/4a8468ec-c134-4db1-93ef-699f15e1522b.png",
    "Retro Music Television": "",
    "Al Zahra TV Turkic": "https://i.imgur.com/QEHKGnG.png",
    "MUKABELE TV": "",
    "MADINAH TV": "",
    "ABN TURKEY": "https://i.ibb.co/ChhQT8b/Abn.png",
    "Makkah TV": "",
    "Gonca TV": "https://logo.huhu.to/logo?c=2078775973.png",
    "GRT": "https://commons.wikimedia.org/wiki/Special:FilePath/Grt-tv-tr.png",
    "Kanal 68": "https://i.imgur.com/gx7m6Fz.jpg",
    "Kanal Z": "https://i.imgur.com/elAlSno.png",
    "On 6": "https://logo.huhu.to/logo?c=889661020.png",
    "Oncu TV": "https://i.imgur.com/TGPNYrD.jpg",
    "Trakya Turk": "https://i.postimg.cc/PqskSYD9/trakyaturk.png",
    "TYT Turk": "https://tytturk.com/upload/tyt-logo.png",
    "UU TV 2": "https://i.imgur.com/FjFjdY5.png",
    "Vizyon 58 TV": "https://i.imgur.com/tITBc59.png",
    "Euro Star TV": "https://i.imgur.com/kb165Ot.png",
    "Mekameleen TV": "https://i.postimg.cc/85dghYss/mekameleentv.png",
    "Almahriah TV": "https://i.imgur.com/GgEeTNr.png",
    "Elsharq TV": "https://i.imgur.com/8vmfZb5.png",
    "Kanal Avrupa": "https://i.imgur.com/bIGk6RN.png",
    "Balkan Türk": "",
    "RTG International": "",
    "MC EU TV": "",
    "Persiana Türkiye": "",
    "INTV Australia": "https://i.imgur.com/1nJl0Pv.png",
    "JÎN TV": "",
    "4U Family (persa)": "",
}

def display_name(extinf: str) -> str:
    match = re.search(r'\btvg-name="([^"]+)"', extinf)
    value = match.group(1) if match else extinf.rsplit(",", 1)[-1].strip()
    return re.sub(r"^\s*\d+\s*-\s*", "", value).strip()

def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    value = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-").lower()
    return value or "canal"

def image_is_valid(url: str) -> bool:
    if not url:
        return False
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; TVLogoUpdater/1.0)"})
        with urlopen(req, timeout=25) as response:
            data = response.read(8 * 1024 * 1024)
            content_type = response.headers.get("Content-Type", "").lower()
        if not (content_type.startswith("image/") or data.startswith((b"\x89PNG", b"\xff\xd8", b"GIF8", b"RIFF"))):
            return False
        image = Image.open(BytesIO(data))
        image.verify()
        return image.width >= 8 and image.height >= 8
    except Exception as error:
        print(f"Fonte indisponível; será usado SVG de reserva: {url} ({error})")
        return False

def make_fallback(name: str, target: Path) -> None:
    words = re.findall(r"[A-Za-z0-9À-ÿ]+", name)
    initials = "".join(word[0] for word in words[:3]).upper() or "TV"
    label = escape(name)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#14243a"/><stop offset="1" stop-color="#263e5c"/></linearGradient></defs>
<rect width="512" height="512" rx="46" fill="url(#bg)"/>
<rect x="18" y="18" width="476" height="476" rx="34" fill="none" stroke="#d7e4f3" stroke-width="5"/>
<circle cx="256" cy="176" r="88" fill="#0b1728" stroke="#d7e4f3" stroke-width="6"/>
<circle cx="256" cy="176" r="72" fill="none" stroke="#7fa4c9" stroke-width="3"/>
<text x="256" y="198" text-anchor="middle" font-family="Arial,sans-serif" font-size="58" font-weight="700" fill="#ffffff">{escape(initials)}</text>
<text x="256" y="340" text-anchor="middle" font-family="Arial,sans-serif" font-size="34" font-weight="700" textLength="420" lengthAdjust="spacingAndGlyphs" fill="#ffffff">{label}</text>
<path d="M96 382H416" stroke="#7fa4c9" stroke-width="3"/>
<text x="256" y="425" text-anchor="middle" font-family="Arial,sans-serif" font-size="17" letter-spacing="4" fill="#c8d8e8">TV CHANNEL</text>
</svg>
'''
    target.write_text(svg, encoding="utf-8")

def main() -> None:
    if not PLAYLIST.exists():
        raise SystemExit("Tv.m3u não encontrada.")
    original = PLAYLIST.read_text(encoding="utf-8-sig")
    lines = original.splitlines()
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = []
    updated = []
    changed = 0

    for line in lines:
        if not line.startswith("#EXTINF:") or not re.search(r'\btvg-logo=""', line):
            updated.append(line)
            continue

        name = display_name(line)
        source = LOGOS.get(name, "")
        if source and image_is_valid(source):
            logo_url = source
            status = "logo externa validada"
        else:
            filename = slug(name) + ".svg"
            target = OUT / filename
            make_fallback(name, target)
            logo_url = RAW_BASE + "logos-turcas-catalogo/logos-fallback/" + filename
            status = "SVG de reserva com nome do canal"
        line = re.sub(r'\btvg-logo=""', f'tvg-logo="{logo_url}"', line, count=1)
        updated.append(line)
        manifest.append({"canal": name, "status": status, "logo": logo_url})
        changed += 1

    if changed == 0:
        print("Nenhuma logo vazia encontrada; nada a alterar.")
        return
    if len(manifest) != changed:
        raise RuntimeError("Falha na contagem de logos preenchidas.")
    # Confirma que nenhuma informação além de tvg-logo foi alterada.
    before_lines = original.splitlines()
    if len(before_lines) != len(updated) or any(
        re.sub(r'\\btvg-logo="[^"]*"', 'tvg-logo="__LOGO__"', before_line) !=
        re.sub(r'\\btvg-logo="[^"]*"', 'tvg-logo="__LOGO__"', after_line)
        for before_line, after_line in zip(before_lines, updated)
    ):
        raise RuntimeError("A validação detectou alteração fora de tvg-logo.")

    PLAYLIST.write_text("\n".join(updated) + "\n", encoding="utf-8")
    with (OUT / "manifest.csv").open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=["canal", "status", "logo"])
        writer.writeheader()
        writer.writerows(manifest)

    remaining = sum(1 for line in updated if line.startswith("#EXTINF:") and re.search(r'\btvg-logo=""', line))
    if remaining:
        raise RuntimeError(f"Ainda existem {remaining} canais sem logo.")
    print(f"Concluído: {changed} logos preenchidas; {remaining} logos vazias restantes.")
    print("Streams, ordem, grupos e demais metadados foram preservados.")

if __name__ == "__main__":
    main()
