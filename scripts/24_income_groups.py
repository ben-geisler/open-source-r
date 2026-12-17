"""World Bank income group for the corresponding author's country and the decision setting (items 1 and 10).

Uses the World Bank's CURRENT classification (API, cached in data/cache/worldbank_countries.json),
not the classification of the publication year. Reads the extracted countries from
extraction/values.csv and writes extraction/scripted/income_groups.csv.

Run after 15_merge_values.py:   python -I scripts/24_income_groups.py
"""
import csv, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "cache", "worldbank_countries.json")
ALIAS = {"uk": "United Kingdom", "england": "United Kingdom", "scotland": "United Kingdom", "wales": "United Kingdom",
         "great britain": "United Kingdom", "usa": "United States", "us": "United States", "united states of america": "United States",
         "the netherlands": "Netherlands", "south korea": "Korea, Rep.", "republic of korea": "Korea, Rep.", "korea": "Korea, Rep.",
         "hong kong": "Hong Kong SAR, China", "hong kong sar": "Hong Kong SAR, China", "hong kong sar, china": "Hong Kong SAR, China",
         "russia": "Russian Federation", "iran": "Iran, Islamic Rep.", "egypt": "Egypt, Arab Rep.", "turkey": "Turkiye", "türkiye": "Turkiye",
         "vietnam": "Viet Nam", "czech republic": "Czechia", "slovakia": "Slovak Republic", "ivory coast": "Cote d'Ivoire",
         "côte d'ivoire": "Cote d'Ivoire", "cote d'ivoire": "Cote d'Ivoire", "taiwan": "Taiwan, China", "gambia": "Gambia, The",
         "the gambia": "Gambia, The", "people's republic of china": "China", "mainland china": "China", "laos": "Lao PDR",
         "democratic republic of the congo": "Congo, Dem. Rep.", "timor leste": "Timor-Leste", "east timor": "Timor-Leste"}
LEVEL = {"HIC": "high", "UMC": "upper_middle", "LMC": "lower_middle", "LIC": "low"}


def countries():
    if os.path.exists(CACHE):
        return json.load(open(CACHE, encoding="utf-8"))
    url = "https://api.worldbank.org/v2/country?format=json&per_page=400"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-review-fetcher/1.0"}), timeout=60) as r:
        data = json.loads(r.read().decode("utf-8"))[1]
    out = {c["name"]: c["incomeLevel"]["id"] for c in data if c["region"]["id"] != "NA"}
    json.dump(out, open(CACHE, "w", encoding="utf-8"), indent=0)
    return out


def main():
    wb = countries()
    low = {k.lower(): k for k in wb}
    def group(name):
        n = name.strip().lower().strip(".")
        n = ALIAS.get(n, name.strip()).lower()
        k = low.get(n)
        return LEVEL.get(wb.get(k, ""), "") if k else ""
    rows = []
    for v in csv.DictReader(open(os.path.join(ROOT, "extraction", "values.csv"), encoding="utf-8", newline="")):
        if v["key"] not in ("corr_country", "setting_country"):
            continue
        try:
            val = json.loads(v["value"])
        except Exception:
            val = v["value"]
        if not isinstance(val, str) or val in ("not_reported", "not_applicable", "unclear"):
            continue
        parts = [p for p in re.split(r"\s*;\s*|\s+and\s+", val) if p]
        gs = [group(p) for p in parts]
        known = [g for g in gs if g]
        if not known:
            res, note = "", "country not recognised: " + val
        elif len(set(known)) == 1:
            res, note = known[0], ("" if len(known) == len(parts) else "some countries not recognised: " + val)
        else:
            res, note = "several", "; ".join(f"{p}: {g or '?'}" for p, g in zip(parts, gs))
        rows.append({"covidence_id": v["covidence_id"], "unit_id": v["unit_id"],
                     "key": "corr_income_group" if v["key"] == "corr_country" else "setting_income_group",
                     "country": val, "value": res, "note": note})
    with open(os.path.join(ROOT, "extraction", "scripted", "income_groups.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["covidence_id", "unit_id", "key", "country", "value", "note"])
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(len(rows), "rows;", Counter(r["value"] or "unrecognised" for r in rows))
    print("unrecognised:", sorted({r["country"] for r in rows if not r["value"]})[:20])


if __name__ == "__main__":
    sys.exit(main())
