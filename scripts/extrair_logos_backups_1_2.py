#!/usr/bin/env python3
import csv
import mimetypes
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = [("Backup 1.m3u", "backup-1"), ("Backup 2.m3u", "backup-2")]
OUT = ROOT / "logos-extraidas"
UA = "Mozilla/5.0 (compatible; PlaylistBackupLogoCollector/1.0)"
MIME_EXT = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp",
    "image/gif": ".gif", "image/svg+xml": ".svg", "image/bmp": ".bmp",
    "image/x-icon": ".ico", "image/vnd.microsoft.icon": ".ico",
    "image/avif": ".avif", "image/tiff": ".tif",
}
ALLOWED = set(MIME_EXT.values()) | {".jpeg", ".tiff"}

def read_entries(filename, folder):
    path = ROOT / filename
    if not path.is_file():
        raise RuntimeError(f"Arquivo obrigatório não encontrado: {filename}")
    rows = []
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        if not line.lstrip().startswith("#EXTINF"):
            continue
        name = line.rsplit(",", 1)[-1].strip() if "," in line else ""
        match = re.search(r'tvg-logo\s*=\s*"([^"]*)"', line, re.I)
        url = match.group(1).strip() if match else ""
        if url and not url.startswith(("http://", "https://")):
            url = ""
        rows.append({"folder": folder, "index": len(rows)+1, "name": name, "url": url})
    return rows

def download(item):
    url = item["url"]
    last = None
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent": UA})
            with urlopen(req, timeout=35) as response:
                data = response.read(15 * 1024 * 1024 + 1)
                mime = response.headers.get("Content-Type", "").split(";", 1)[0].lower()
            if len(data) > 15 * 1024 * 1024:
                raise ValueError("arquivo excede 15 MB")
            if not data or mime == "text/html" or data.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                raise ValueError("resposta vazia ou HTML, não é uma imagem")
            suffix = MIME_EXT.get(mime, "")
            if not suffix:
                suffix = Path(urlsplit(url).path).suffix.lower()
            if suffix not in ALLOWED:
                if data.lstrip().startswith(b"<svg") or b"<svg" in data[:2048]:
                    suffix = ".svg"
                else:
                    raise ValueError(f"formato de imagem não reconhecido ({mime or 'MIME ausente'})")
            return item, data, suffix, ""
        except Exception as exc:
            last = str(exc)
            if attempt < 2:
                time.sleep(1 + attempt)
    return item, None, "", last or "falha desconhecida"

def safe_name(name):
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._-")
    return (value[:90] or "canal")

def main():
    entries = []
    for filename, folder in SOURCES:
        entries.extend(read_entries(filename, folder))
    if not entries:
        raise RuntimeError("Nenhuma entrada #EXTINF foi encontrada nos backups.")
    for folder in ("backup-1", "backup-2"):
        (OUT / folder).mkdir(parents=True, exist_ok=True)

    tasks = [e for e in entries if e["url"]]
    results = {}
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(download, item) for item in tasks]
        for future in as_completed(futures):
            item, data, suffix, error = future.result()
            results[(item["folder"], item["index"])] = (item, data, suffix, error)

    report = []
    downloaded = 0
    for item in entries:
        key = (item["folder"], item["index"])
        result = results.get(key)
        if not item["url"]:
            status, saved = "SEM_URL_DE_LOGO", ""
        elif not result or result[1] is None:
            status, saved = "FALHA_NO_DOWNLOAD", ""
        else:
            _, data, suffix, _ = result
            filename = f'{item["index"]:04d} - {safe_name(item["name"])}{suffix}'
            target = OUT / item["folder"] / filename
            target.write_bytes(data)
            status, saved = "BAIXADA", f'{item["folder"]}/{filename}'
            downloaded += 1
        error = result[3] if result and result[1] is None else ""
        report.append([item["folder"], item["index"], item["name"], status, item["url"], saved, error])

    report_path = OUT / "RELATORIO-BACKUPS-1-E-2.csv"
    with report_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["backup", "ordem_no_backup", "canal", "status", "url_logo", "arquivo_salvo", "erro"])
        writer.writerows(report)

    for folder, source in SOURCES:
        count = sum(1 for e in entries if e["folder"] == folder)
        done = sum(1 for row in report if row[0] == folder and row[3] == "BAIXADA")
        print(f"{source}: {done}/{count} logos baixadas")
    print(f"Total: {downloaded}/{len(entries)} entradas com #EXTINF")
    print(f"Relatório: {report_path.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
