"""A cash schedule, in integer units. The examples are invented."""
from datetime import date
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"
OUT = DOCS / "first-pay"
SITE = "https://jason-shen2.github.io/catcasa-rental-data/"
BASE = SITE + "first-pay/"
BASE_TAGS = ("en", "zh", "zh-hant", "it", "fr", "es", "pt", "de", "ja", "nl", "ko", "id")
VISITING = ("fa", "ar", "tr", "vi")
RTL = ("fa", "ar")
TAGS = BASE_TAGS + VISITING
UNITS = "EUR GBP USD CNY JPY KRW TWD IDR SGD HKD CHF CAD AUD NZD INR MYR PHP PLN NOK SEK DKK CZK BRL MXN THB".split()
ITEMS = ("deposit", "bridge", "rent", "move", "next", "extra", "pay", "employer", "old", "credit")
STAMP = "2026-12-30T13:05:05Z"
EXTENSION = "2026-12-31T17:17:36Z"

def publication(key):
    return EXTENSION if key in VISITING else STAMP

REPO = "https://github.com/Jason-Shen2/catcasa-rental-data/tree/main/first_pay"
DATA = {key: json.loads((HERE / "editions" / (key + ".json")).read_bytes()) for key in TAGS}

def language(key):
    return DATA[key]["identity"][0]

def part(key):
    return "" if key == "en" else key + "/"

def address(key):
    return BASE + part(key)

def comparison(key):
    if key in VISITING:
        key = "en"
    ui = {"zh-hant": "zh", "nl": "en", "ko": "en", "id": "en"}.get(key, key)
    return "https://catcasa.io" + ("" if ui == "zh" else "/" + ui) + "/guides/rent-comparison"

def money(key, amount):
    unit = DATA[key]["identity"][3]
    comma = DATA[key]["identity"][2].split("-")[0] in {"es", "pt", "fr", "de", "it", "nl", "id", "vi", "tr"}
    sep = ("\u202f" if key in ("fr", "pt") else ".") if comma else ","
    if key in RTL:
        digits = "۰۱۲۳۴۵۶۷۸۹" if key=="fa" else "٠١٢٣٤٥٦٧٨٩"
        return unit+" "+f"{amount:,}".translate(str.maketrans("0123456789,", digits+"٬"))
    return unit + " " + f"{amount:,}".replace(",", sep)

def timeline(entries):
    """Group payments on the same date, then make receipts available."""
    days = {}
    for name, when, amount in entries:
        if not isinstance(amount, int) or amount < 0 or name not in ITEMS:
            raise ValueError("Expected a non-negative integer and a known category")
        if amount:
            if date.fromisoformat(when).isoformat() != when:
                raise ValueError("Expected YYYY-MM-DD")
            days.setdefault(when, []).append((name, amount))
    return [(d, sorted(days[d], key=lambda pair: ITEMS.index(pair[0]))) for d in sorted(days)]

def calculate(entries, available):
    days = timeline(entries)
    pay = next((d for d, rows in days if any(code == 'pay' for code,amt in rows)), None)
    running = peak = late = missed = 0
    when = None
    need = []
    before = 0 if pay else None
    for d, rows in days:
        running += sum(v for code,v in rows if code in ITEMS[:6])
        need.append((d, rows, max(0, running)))
        if running > peak:
            peak, when = running, d
        if pay and d <= pay:
            before = peak
        late = max(late, running + missed)
        running -= sum(v for code,v in rows if code in ITEMS[6:])
        missed += sum(v for code,v in rows if code == 'employer')
    return dict(peak=peak, before=before, when=when, late=late, gap=max(0, peak-available), days=need)

def example(key):
    v = DATA[key]
    amounts = v["amounts"]
    return calculate(zip(ITEMS, v["dates"], amounts[1:], strict=True), amounts[0])

if __name__ == "__main__":
    for k in TAGS:
        print(k, *(example(k)[p] for p in ("peak", "when", "before", "late", "gap")))
