import re
from pathlib import Path
from urllib.request import Request, urlopen
import xlwt

folder = Path("./")
input_file = folder / "domains.txt"
output_file = folder / "domains.xls"

url = "https://hell.sh/hosts/domains.txt"
request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

with urlopen(request, timeout=30) as response:
    input_file.write_bytes(response.read())

print("domains.txt скачан")

suffixes = {
    "com.au", "net.au", "org.au", "edu.au", "gov.au", "asn.au", "id.au",
    "co.uk", "org.uk", "net.uk", "ac.uk", "gov.uk", "me.uk",
    "co.nz", "net.nz", "org.nz", "ac.nz", "govt.nz",
    "co.jp", "ne.jp", "or.jp", "ac.jp", "go.jp",
    "com.br", "net.br", "org.br", "com.cn", "net.cn", "org.cn",
    "co.in", "firm.in", "net.in", "org.in", "gen.in", "ind.in",
    "co.za", "org.za", "net.za", "com.tr", "com.mx", "com.sg",
    "com.hk", "com.tw", "co.kr", "co.id", "com.ua", "com.ar",
}

count = 0

book = xlwt.Workbook()
sheet_number = 1
sheet = book.add_sheet("Домены 1")

headers = ["Исходный домен", "Домен второго уровня"]
sheet.write(0, 0, headers[0])
sheet.write(0, 1, headers[1])

sheet.col(0).width = 60 * 256
sheet.col(1).width = 45 * 256

row = 1

with open(input_file, encoding="utf-8-sig") as source:
    for line in source:
        domain = line.strip()

        if not domain or domain.startswith("#"):
            continue

        name = domain.lower().rstrip(".")

        if name.startswith("www"):
            continue

        parts = name.split(".")

        if len(parts) < 2 or len(name) > 253:
            continue

        valid = True

        for part in parts:
            if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", part):
                valid = False
                break

        if not valid:
            continue

        if not re.search(r"[a-z]", parts[-1]):
            continue

        ending = ".".join(parts[-2:])

        if ending in suffixes:
            if len(parts) < 3:
                continue

            second_level_domain = ".".join(parts[-3:])
        else:
            second_level_domain = ending

        if row == 65536:
            sheet_number += 1
            sheet = book.add_sheet("Домены " + str(sheet_number))

            sheet.write(0, 0, headers[0])
            sheet.write(0, 1, headers[1])

            sheet.col(0).width = 60 * 256
            sheet.col(1).width = 45 * 256

            row = 1

        sheet.write(row, 0, domain)
        sheet.write(row, 1, second_level_domain)

        row += 1
        count += 1

book.save(str(output_file))
print("Записано доменов:", count)
