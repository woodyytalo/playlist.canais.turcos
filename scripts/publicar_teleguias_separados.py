#!/usr/bin/env python3
"""Baixa fontes XMLTV separadas e publica um guia por grupo, sem fuzzy matching."""
import gzip, subprocess, sys, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
BASE = Path("/tmp/epg-fontes-separadas")
BASE.mkdir(parents=True, exist_ok=True)
SOURCES = {
 "turksat":[("https://raw.githubusercontent.com/trology85/iptv-epg-turkey/main/epg/turksat_epg.xml",False)],
 "open-epg":[(f"https://www.open-epg.com/files/turkey{i}.xml",False) for i in range(1,5)],
 "epgshare":[("https://epgshare01.online/epgshare01/epg_ripper_TR1.xml.gz",True),("https://epgshare01.online/epgshare01/epg_ripper_TR3.xml.gz",True),("https://dearbulut.github.io/iptv/epg/tr.xml.gz",True)],
 "iptv-org":[("https://iptv-org.github.io/epg/guides/tr.xml",False),("https://iptv-org.github.io/epg/guides/tr/tvplus.com.tr.epg.xml",False),("https://iptv-org.github.io/epg/guides/tr/digiturk.com.tr.epg.xml",False),("https://iptv-org.github.io/epg/guides/tr/dsmart.com.tr.epg.xml",False),("https://iptv-org.github.io/epg/guides/tr/turksatkablo.com.tr.epg.xml",False)],
 "free-epg":[("https://free-epg.de/api/epg/tr.xml",False),("https://iptv-epg.org/files/epg-tr.xml",False),("https://free-epg.de/api/epg/rytec/tr.xml.gz",True)],
 "bevy":[("https://www.bevy.be/bevyfiles/turkeypremium1.xml",False),("https://www.bevy.be/bevyfiles/turkeypremium2.xml",False),("https://www.bevy.be/bevyfiles/turkey.xml",False)],
 "fontes-adicionais":[("https://raw.githubusercontent.com/GhalebAldoboni/EPG-Guide/master/TurkishEPG.xml",False),("https://raw.githubusercontent.com/hayatiptv/iptv/master/tr-EPG-guide.xml",False),("https://raw.githubusercontent.com/ahmethascelik/epghost/main/xmltv.xml",False),("https://xmltv.live/epg/tr.xml.gz",True),("https://epg.tvcdn.net/guide/tr-guide.xml",False),("https://streams.uzunmuhalefet.com/epg/tr.xml",False),("https://my.iptv.community/epg_temp_dl/output-epgs/turkey.xml",False),("https://epg.lat/files/tr.xml.gz",True),("https://antifriz.tv/storage/epg/xmltv.xml.gz",True),("https://epg.admuspeh.my/epg.xml.gz",True),("https://epg.g-cdn.app/cbilling.xmltv.xml.gz",True),("https://teleonline.github.io/epg/epg.xml.gz",True)]
}
SOURCES["completo"] = sum((v for v in SOURCES.values()), [])
def download(url, gz, index):
    path=BASE/f"source-{index}.xml"
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"playlist-canais-turcos-epg/1.0"})
        with urllib.request.urlopen(req,timeout=50) as response: data=response.read()
        if gz or data[:2]==b"\x1f\x8b": data=gzip.decompress(data)
        path.write_bytes(data)
        root=ET.parse(path).getroot()
        if root.tag!="tv" or not root.findall("channel") or not root.findall("programme"): raise ValueError("XMLTV sem canais/programas")
        print(f"OK {url}: {len(root.findall('channel'))} canais, {len(root.findall('programme'))} programas")
        return path
    except Exception as exc:
        print(f"IGNORADA {url}: {exc}")
        path.unlink(missing_ok=True)
        return None
def main():
    index=0
    for group, sources in SOURCES.items():
        paths=[]
        for url,gz in sources:
            index+=1
            result=download(url,gz,index)
            if result: paths.append(result)
        if not paths:
            print(f"SEM FONTES VÁLIDAS: {group}")
            continue
        output=Path("epg")/f"guia-{group}.xml"
        report=Path("epg")/f"cobertura-{group}.txt"
        cmd=[sys.executable,"scripts/sincronizar_teleguia_tempo_real.py","--playlist","Tv.m3u"]
        for path in paths: cmd += ["--input",str(path)]
        cmd += ["--output",str(output),"--report",str(report)]
        try:
            subprocess.run(cmd,check=True)
            root=ET.parse(output).getroot()
            if not root.findall("programme"): raise ValueError("guia sem programação")
            print(f"PUBLICADO {output}: {len(root.findall('channel'))} canais, {len(root.findall('programme'))} programas")
        except (subprocess.CalledProcessError,ET.ParseError,ValueError) as exc:
            print(f"FALHA NO GRUPO {group}; guia anterior preservado: {exc}")
if __name__=="__main__": main()
