import csv
import re
from html import unescape
from urllib.request import Request, urlopen


def get_text(pattern, text):
    match = re.search(pattern, text, re.S)
    if not match:
        return ""
    value = re.sub(r"<[^>]+>", " ", match.group(1))
    return " ".join(unescape(value).split())


def get_services(site):
    blocks = re.split(r'class="org-widget-header__title-link">', site)[1:]
    for block in blocks:
        name = get_text(r"^(.*?)</a>", block)
        address = get_text(r'org-widget-header__meta--location">(.*?)</span>', block)
        data = dict(re.findall(r'spec__index-inner">([^<]+)</span>\s*</dt>\s*<dd[^>]*>(.*?)</dd>', block, re.S))
        phones = get_text(r"(.*)", data.get("Телефон", ""))
        hours = get_text(r"(.*)", data.get("Часы работы", ""))
        phones = ", ".join(dict.fromkeys(phones.split(", ")))
        yield name, address, phones, hours


if __name__ == "__main__":
    url = "https://msk.spravker.ru/avtoservisy-avtotehcentry"
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        site = response.read().decode("utf-8")

    rows = list(get_services(site))
    if not rows:
        raise ValueError("На странице нет автосервисов")

    with open("services.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Название", "Адрес", "Телефоны", "Часы работы"])
        writer.writerows(rows)

    print("Записано:", len(rows))
