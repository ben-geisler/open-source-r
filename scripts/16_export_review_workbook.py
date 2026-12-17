"""Export the extracted values as Excel workbooks for human review.

One workbook per reviewer batch (records are dealt out in turn, so batches are
of similar size and every record stays in one batch):

    extraction/review/review_batch_<n>_of_<N>.xlsx

Sheets: "Read me", "Paper values", "Code values", "Codebook". Each value row
shows the value, the verbatim quote and where it is, how the value was
obtained, and what each extractor said. The reviewer fills three columns:
decision (right / wrong / unsure, from a list), corrected value and comment.
Rows are ordered so that unresolved and adjudicated values come first within
each record.

Run:   uv run --no-project --with pyyaml --with openpyxl python -I scripts/16_export_review_workbook.py [number of batches, default 4]
"""
import csv, json, os, sys
import yaml
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, "extraction")
ORDER = {"unresolved": 0, "single": 1, "adjudicated": 2, "agreed": 3}
HOW = {"agreed": "Two extractors agreed", "adjudicated": "Adjudicated", "unresolved": "Unresolved: needs a decision",
       "single": "One extractor only"}


def flat(v):
    try:
        v = json.loads(v)
    except Exception:
        pass
    if isinstance(v, list):
        return "; ".join(map(str, v))
    return "yes" if v is True else "no" if v is False else str(v)


def main():
    n_batches = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    values = list(csv.DictReader(open(os.path.join(EXT, "values.csv"), encoding="utf-8", newline="")))
    cb = yaml.safe_load(open(os.path.join(EXT, "codebook.yaml"), encoding="utf-8"))
    spec = {f["key"]: f for f in cb["fields"]}
    models = {m["id"]: m for m in json.load(open(os.path.join(ROOT, "site", "src", "data", "models.json"), encoding="utf-8"))}
    details = json.load(open(os.path.join(ROOT, "site", "src", "data", "details.json"), encoding="utf-8"))
    ids = sorted({v["covidence_id"] for v in values}, key=int)
    batches = [ids[i::n_batches] for i in range(n_batches)]
    os.makedirs(os.path.join(EXT, "review"), exist_ok=True)
    head = ["Record", "Model", "Paper or code", "Field", "Extracted value", "Evidence (verbatim quote)", "Where", "How obtained",
            "Extractor 1 said", "Extractor 2 said", "Note", "YOUR DECISION", "Corrected value (if wrong)", "Your comment", "Definition",
            "key", "unit_id"]
    widths = [8, 20, 26, 26, 30, 60, 22, 20, 22, 22, 40, 16, 30, 40, 60, 14, 14]
    for b, recs in enumerate(batches, 1):
        wb = Workbook()
        ws = wb.active
        ws.title = "Read me"
        for line in [
            "Review of extracted values: open-source R models for health economic evaluation",
            "",
            f"Batch {b} of {n_batches}: {len(recs)} records. Codebook version {cb['version']}.",
            "",
            "What to do",
            "1. Work through the sheets 'Paper values' and 'Code values' one record at a time, with the paper PDF and the repository open.",
            "2. For every row, read the quote and check that the value follows from it under the definition in the last visible column.",
            "3. In YOUR DECISION choose right, wrong or unsure. If wrong, enter the value you would give. Comment whenever something is unclear.",
            "4. Rows marked 'Unresolved' or 'Adjudicated' come first in each record: the two extractors disagreed there, so look at these most carefully.",
            "5. 'not_reported' means the source was searched and says nothing. Check a sample of these by searching the paper or code yourself.",
            "",
            "The values were extracted by two AI models independently and compared. They are a first reading, not verified facts.",
            "Do not change the columns to the left of YOUR DECISION. Save the file under the same name with your initials added and return it to the review lead.",
            "The same review can be done on the project website (Review page); use one or the other for a record, not both.",
        ]:
            ws.append([line])
        ws.column_dimensions["A"].width = 130
        ws["A1"].font = Font(size=14, bold=True)
        ws["A5"].font = Font(bold=True)
        for name, unit in (("Paper values", "paper"), ("Code values", "repo")):
            sh = wb.create_sheet(name)
            sh.append(head)
            rows = [v for v in values if v["unit"] == unit and v["covidence_id"] in recs]
            rows.sort(key=lambda v: (int(v["covidence_id"]), v["unit_id"], ORDER.get(v["status"], 9), spec.get(v["key"], {}).get("item", 99)))
            for v in rows:
                f = spec.get(v["key"], {})
                d = details.get(v["covidence_id"], {})
                if unit == "paper":
                    p = next((p for p in d.get("papers", []) if p["id"] == v["unit_id"]), {})
                    what = f"{p.get('first_author', '')} {p.get('year', '')} ({p.get('doi', '')})".strip()
                else:
                    c = next((c for c in d.get("code", []) if c["role"] == "primary"), {})
                    what = c.get("repo") or v["unit_id"]
                sh.append([int(v["covidence_id"]), models.get(v["covidence_id"], {}).get("label", ""), what, f.get("label", v["key"]),
                           flat(v["value"]), v["quote"], v["location"], HOW.get(v["status"], v["status"]), v["h_value"], v["s_value"],
                           v["note"], "", "", "", " ".join(str(f.get("rule", "")).split()) + (" Answers: " + ", ".join(map(str, f["levels"])) if f.get("levels") else ""),
                           v["key"], v["unit_id"]])
            for i, w in enumerate(widths, 1):
                sh.column_dimensions[sh.cell(row=1, column=i).column_letter].width = w
            for c in sh[1]:
                c.font = Font(bold=True, color="FFFFFF")
                c.fill = PatternFill("solid", fgColor="18191C")
                c.alignment = Alignment(wrap_text=True, vertical="top")
            for col in ("L", "M", "N"):
                sh[col + "1"].fill = PatternFill("solid", fgColor="3E31D6")
            sh.freeze_panes = "E2"
            sh.auto_filter.ref = sh.dimensions
            dv = DataValidation(type="list", formula1='"right,wrong,unsure"', allow_blank=True)
            dv.error = "Choose right, wrong or unsure"
            sh.add_data_validation(dv)
            if sh.max_row > 1:
                dv.add(f"L2:L{sh.max_row}")
            for row in sh.iter_rows(min_row=2):
                for c in row:
                    c.alignment = Alignment(wrap_text=True, vertical="top")
                if row[7].value and row[7].value.startswith(("Unresolved", "Adjudicated", "One")):
                    row[7].fill = PatternFill("solid", fgColor="FFE8D4")
            sh.column_dimensions["P"].hidden = True
            sh.column_dimensions["Q"].hidden = True
        cbs = wb.create_sheet("Codebook")
        cbs.append(["Item", "Field", "Unit", "How obtained", "Type", "Answers", "Definition"])
        for f in cb["fields"]:
            cbs.append([f["item"], f.get("label", f["key"]), ", ".join(f["unit"]) if isinstance(f["unit"], list) else f["unit"], f["route"], f["type"],
                        ", ".join(map(str, f.get("levels", []))), " ".join(str(f.get("rule", "")).split())])
        for col, w in zip("ABCDEFG", [6, 34, 14, 14, 10, 50, 100]):
            cbs.column_dimensions[col].width = w
        for c in cbs[1]:
            c.font = Font(bold=True)
        path = os.path.join(EXT, "review", f"review_batch_{b}_of_{n_batches}.xlsx")
        wb.save(path)
        print(os.path.relpath(path, ROOT), len(recs), "records")


if __name__ == "__main__":
    sys.exit(main())
