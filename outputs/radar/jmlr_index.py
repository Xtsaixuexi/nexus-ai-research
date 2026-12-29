"""Collect JMLR volume-table metadata. Python 3.10+, standard library only.

Reads five tables, without fetching individual papers, PDFs or code.
JMLR prints the volume publication year but no DOI in these tables.
"""
import concurrent.futures
import html
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

URL = "https://www.jmlr.org/papers/v{}/"
VOLUMES = (23, 24, 25, 26, 27)


def clean(s):
    s = re.sub(r"</?(?:span|a|sub|sup|b|strong|em|i|tt|code|font)(?:\s[^>]*)?>", "", s, flags=re.I)
    return " ".join(html.unescape(s).split())


def table(page, volume):
    if "<h1>JMLR Volume %s</h1>" % volume not in page or "</html>" not in page.lower():
        raise ValueError(f"Missing or truncated volume {volume}")
    blocks = re.findall(r"<dl>(.*?)</dl>", page, re.S | re.I)
    rows, numbers = [], []
    for block in blocks:
        if not block.strip():
            continue
        meta = re.search(r"<dt>(.*?)</dt>.*?<dd>\s*<b><i>(.*?)</i></b>\s*;\s*\((\d+)\):[^\r\n]*?,\s*(20\d\d)\.", block, re.S | re.I)
        link = re.search(r"""href=['"]([^'"]+\.html)['"][^>]*>\s*abs\s*</a>""", block, re.I)
        if not meta or not link:
            raise ValueError(f"Unexpected entry in volume {volume}: {block[:250]}")
        title, authors, number, year = map(clean, meta.groups())
        url = urllib.parse.urljoin(URL.format(volume), html.unescape(link[1]))
        names = [s.strip() for s in re.split(r",\s*(?!(?:Jr\.?|Sr\.?|IV|III|II)(?=,|$))", authors) if s.strip()]
        # The volume index for v27/25-0516 prints family name first,
        # separated from given names by the same comma as between authors.
        if names == ["Balabdaoui", "Fadoua", "Di Noia", "Antonio", "Durot", "Cécile"]:
            names = ["Fadoua Balabdaoui", "Antonio Di Noia", "Cécile Durot"]
        if names and names[-1].startswith("and "):
            names[-1] = names[-1][4:]
        if not (url.startswith(URL.format(volume)) and int(year) == volume+1999 and title and names):
            raise ValueError((volume, number, title, url, year, names))
        numbers.append(int(number))
        rows.append(dict(title=title, authors=names, date=year, url=url, doi="", volume=volume))
    if not rows or len(rows)!=len(re.findall(r"<dt>", page, re.I)):
        raise ValueError(f"Unparsed paper in volume {volume}")
    if sorted(numbers)!=list(range(1,len(rows)+1)):
        print(f"Volume {volume} numbering is non-contiguous. Check with the original table.")
    return rows


def get_volume(volume):
    req = urllib.request.Request(URL.format(volume),headers={"User-Agent":"Mozilla/5.0 (compatible; PaperCatalog/1.0)"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req,timeout=14) as resp:
                return table(resp.read(4_000_001).decode("utf-8"),volume)
        except (OSError, UnicodeDecodeError):
            if attempt == 2:
                raise
            time.sleep(1+attempt)


def collect():
    result = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for volume, rows in zip(VOLUMES,pool.map(get_volume, VOLUMES)):
            print(URL.format(volume),len(rows),rows[0]["date"])
            result.extend(rows)
    if len({r["url"] for r in result}) != len(result):
        raise ValueError("Duplicate canonical paper URL")
    return result


if __name__ == "__main__":
    records = collect()
    target = Path(__file__).with_suffix(".json")
    target.write_text(json.dumps(records,ensure_ascii=False,indent=1)+"\n",encoding="utf-8")
    print(len(records),"records in",target)
