"""Build the package for the interns who check the extracted values.

    internship/package/
      Internship guide.docx   internship/GUIDE.md converted with pandoc (the one explanation),
                              addressed by name if internship/addressees.txt exists
      verification.xlsx       one shared workbook for SharePoint: claim records, check values,
                              find missing papers, answer open questions
      records.zip             every record folder with papers, supplements and code (no .git)
      papers_found/           where interns put the PDFs they obtain
      website_exports/        where interns put CSV exports of the site's Review page

Nothing under internship/ is committed: the material is shared on the project's
SharePoint. The zip holds copyrighted papers and third-party code, and the
workbook comes back filled in. internship/addressees.txt (one first name per
line) holds who takes part in this phase; the Word guide greets them by name.

Run:   uv run --no-project --with pyyaml --with openpyxl python -I scripts/17_build_internship_package.py [--no-zip]
"""
import csv, json, os, re, shutil, subprocess, sys, zipfile
import yaml
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
EXT = os.path.join(ROOT, "extraction")
OUT = os.path.join(ROOT, "internship", "package")
SITE = "https://ben-geisler.github.io/open-source-r"
# Institution-specific: the library whose access the checkers use for paywalled papers.
LIBRARY = "UiO"
LIBKEY = "https://libkey.io/libraries/269/"   # 269 = University of Oslo Library; another institution uses its own LibKey id

ORDER = {"unresolved": 0, "single": 1, "adjudicated": 2, "agreed": 3}
HOW = {"agreed": "Agreed", "adjudicated": "Adjudicated", "unresolved": "Unresolved", "single": "One extractor only"}
KIND = {"eligibility": "Does the record meet the inclusion rule?", "link": "Is this the right code for the paper?",
        "unit_of_analysis": "Is this a model at all?", "missing_file": "A file is missing (see also 'Papers to find')",
        "code_form": "The code is in an unusual form", "merge_candidate": "Should two records be merged?",
        "re_extraction": "The paper values will be extracted again"}
DARK, BLUE, TINT = "18191C", "3E31D6", "ECEBFB"
STORED = {".zip", ".gz", ".rdata", ".rda", ".rds", ".png", ".jpg", ".jpeg", ".xlsx", ".docx", ".pptx", ".7z", ".mp4"}


def rows(path):
    return list(csv.DictReader(open(path, encoding="utf-8", newline="")))


def flat(v):
    try:
        v = json.loads(v)
    except Exception:
        pass
    if isinstance(v, list):
        return "; ".join(map(str, v))
    return "yes" if v is True else "no" if v is False else str(v)


def put(ws, r, c, value, link=None):
    """Write a cell as text or number, never as a formula, and without characters Excel rejects."""
    cell = ws.cell(row=r, column=c)
    if isinstance(value, str):
        value = ILLEGAL_CHARACTERS_RE.sub("", value)
        cell.value = value
        if value.startswith("="):
            cell.data_type = "s"
    else:
        cell.value = value
    if link:
        cell.hyperlink = link
        cell.font = Font(color="0B5A9D", underline="single")
    return cell


def sheet(wb, title, head, widths, inputs=()):
    """A sheet with a dark header row; the columns named in `inputs` are the ones people fill in."""
    ws = wb.create_sheet(title)
    for c, (h, w) in enumerate(zip(head, widths), 1):
        cell = ws.cell(row=1, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor=BLUE if h in inputs else DARK)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.row_dimensions[1].height = 32
    return ws


def finish(ws, head, inputs, freeze, lists=None, dates=()):
    """Wrap text, tint the input cells, add the filter and the drop-down lists."""
    last = ws.max_row
    tint = PatternFill("solid", fgColor=TINT)
    in_cols = {head.index(h) + 1 for h in inputs}
    for row in ws.iter_rows(min_row=2, max_row=last):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if cell.column in in_cols:
                cell.fill = tint
    ws.freeze_panes = freeze
    ws.auto_filter.ref = f"A1:{get_column_letter(len(head))}{last}"
    for name, options in (lists or {}).items():
        L = get_column_letter(head.index(name) + 1)
        dv = DataValidation(type="list", formula1='"' + ",".join(options) + '"', allow_blank=True)
        dv.error, dv.errorTitle, dv.showErrorMessage = "Choose one of: " + ", ".join(options), "Not in the list", True
        ws.add_data_validation(dv)
        dv.add(f"{L}2:{L}{last}")
    for name in dates:
        L = get_column_letter(head.index(name) + 1)
        for r in range(2, last + 1):
            ws[f"{L}{r}"].number_format = "yyyy-mm-dd"


def code_link(code, loc):
    """Link to the quoted line on GitHub at the pinned commit, or to the repository."""
    if not code:
        return ""
    if code.get("host") == "github" and code.get("repo") and code.get("commit"):
        m = re.match(r"^(.+?):(\d+)", loc or "")
        if m and not re.search(r"\.(docx|pdf|zip)", m.group(1)):
            path = "/".join(map(lambda s: re.sub(r"[^A-Za-z0-9._~-]", lambda x: "%%%02X" % ord(x.group()), s), m.group(1).split("/")))
            return f"https://github.com/{code['repo']}/blob/{code['commit']}/{path}#L{m.group(2)}"
        return f"https://github.com/{code['repo']}/tree/{code['commit']}"
    return code.get("url", "")


def build_workbook():
    values = rows(os.path.join(EXT, "values.csv"))
    records = sorted(rows(os.path.join(MAN, "records.csv")), key=lambda r: int(r["covidence_id"]))
    queries = rows(os.path.join(MAN, "queries.csv"))
    merges = rows(os.path.join(MAN, "merges.csv"))
    classes = rows(os.path.join(MAN, "classes.csv"))
    plinks = rows(os.path.join(MAN, "paper_links.csv"))
    cb = yaml.safe_load(open(os.path.join(EXT, "codebook.yaml"), encoding="utf-8"))
    spec = {f["key"]: f for f in cb["fields"]}
    models = {m["id"]: m for m in json.load(open(os.path.join(ROOT, "site", "src", "data", "models.json"), encoding="utf-8"))}
    details = json.load(open(os.path.join(ROOT, "site", "src", "data", "details.json"), encoding="utf-8"))
    label = lambda cid: models.get(cid, {}).get("label", "")
    folder = {r["covidence_id"]: r["folder"] for r in records}
    todo = [l for l in plinks if not l["file"] or l["pdf_version"] == "submittedVersion"]
    todo.sort(key=lambda l: (int(l["covidence_id"]), int(l["paper_no"])))

    wb = Workbook()
    start = wb.active
    start.title = "Start here"

    # ---- Values: one row per value to check
    vhead = ["Record", "Model", "Source", "Field", "Extracted value", "Evidence (verbatim quote)", "Where", "Open", "How obtained",
             "Definition and allowed answers", "YOUR DECISION", "Corrected value", "Your comment", "Checked by",
             "Extractor 1 said", "Extractor 2 said", "Note from extraction", "Folder in records.zip", "Item", "Paper or code", "key", "unit_id"]
    vin = ["YOUR DECISION", "Corrected value", "Your comment", "Checked by"]
    vs = sheet(wb, "Values", vhead, [8, 15, 22, 24, 26, 55, 20, 7, 13, 50, 13, 24, 34, 9, 20, 20, 36, 40, 6, 9, 12, 12], vin)
    values.sort(key=lambda v: (int(v["covidence_id"]), v["unit"] != "paper", v["unit_id"], ORDER.get(v["status"], 9), spec.get(v["key"], {}).get("item", 99)))
    for r, v in enumerate(values, 2):
        cid = v["covidence_id"]
        d = details.get(cid, {})
        f = spec.get(v["key"], {})
        if v["unit"] == "paper":
            p = next((p for p in d.get("papers", []) if p["id"] == v["unit_id"]), {})
            source = f"Paper: {p.get('first_author', '')} {p.get('year', '')}".strip() if p else f"Paper: {v['unit_id']}"
            link = f"https://doi.org/{p['doi']}" if p.get("doi") else ""
            where = f"{folder[cid]}/papers/{v['unit_id']}"
        else:
            c = next((c for c in d.get("code", []) if c["role"] == "primary"), {})
            source = "Code: " + (c.get("repo") or v["unit_id"])
            link = code_link(c, v["location"])
            where = f"{folder[cid]}/repo/{v['unit_id']}"
            if not os.path.isdir(os.path.join(ROOT, "studies", where)):
                where = f"{folder[cid]}/repo"
        definition = " ".join(str(f.get("rule", "")).split())
        if f.get("levels"):
            definition += " Allowed answers: " + ", ".join(map(str, f["levels"])) + "."
        line = [int(cid), label(cid), source, f.get("label", v["key"]), flat(v["value"]), v["quote"], v["location"], None,
                HOW.get(v["status"], v["status"]), definition, None, None, None, None, v["h_value"], v["s_value"], v["note"],
                where, f.get("item"), "Paper" if v["unit"] == "paper" else "Code", v["key"], v["unit_id"]]
        for c, x in enumerate(line, 1):
            if x is not None:
                put(vs, r, c, x)
        if link:
            put(vs, r, vhead.index("Open") + 1, "open", link)
        if v["status"] != "agreed":
            vs.cell(row=r, column=vhead.index("How obtained") + 1).font = Font(bold=True)
    finish(vs, vhead, vin, "E2", {"YOUR DECISION": ["right", "wrong", "unsure"]})
    for name in ("key", "unit_id"):
        vs.column_dimensions[get_column_letter(vhead.index(name) + 1)].hidden = True
    n_values = len(values)
    VA, VK = "Values!$A:$A", f"Values!${get_column_letter(vhead.index('YOUR DECISION') + 1)}:${get_column_letter(vhead.index('YOUR DECISION') + 1)}"

    # ---- Records: one row per record; claims and status
    rhead = ["Record", "Model", "Class", "Title", "Papers (with PDF / listed)", "Code that was analysed", "Values to check", "Of which disputed",
             "Open questions", "Papers to find", "CLAIMED BY (initials)", "STATUS", "Started", "Finished", "Done via", "Decided so far (Excel)",
             "Wrong or unsure (Excel)", "Comment", "Folder in records.zip", "Record on website", "Review on website", "Also covers Covidence records"]
    rin = ["CLAIMED BY (initials)", "STATUS", "Started", "Finished", "Done via", "Comment"]
    rs = sheet(wb, "Records", rhead, [8, 20, 11, 44, 12, 28, 9, 9, 9, 9, 12, 12, 12, 12, 10, 11, 11, 40, 30, 10, 10, 16], rin)
    wb.move_sheet(rs, offset=-1)
    for r, rec in enumerate(records, 2):
        cid = rec["covidence_id"]
        d = details.get(cid, {})
        mine = [v for v in values if v["covidence_id"] == cid]
        papers = d.get("papers", [])
        c = next((c for c in d.get("code", []) if c["role"] == "primary"), {})
        code = (c.get("repo") or c.get("url") or "none") if c and c.get("status") == "downloaded" else "none obtained"
        line = [int(cid), label(cid), rec["record_class"], rec["title"],
                f"{sum(1 for p in papers if p.get('have_text'))} / {len(papers)}", code, len(mine), sum(1 for v in mine if v["status"] != "agreed"),
                sum(1 for q in queries if q["covidence_id"] == cid), sum(1 for l in todo if l["covidence_id"] == cid),
                None, None, None, None, None,
                f'=COUNTIFS({VA},A{r},{VK},"<>")', f'=COUNTIFS({VA},A{r},{VK},"wrong")+COUNTIFS({VA},A{r},{VK},"unsure")', None,
                rec["folder"], None, None, rec["merged_covidence_ids"].replace(";", ", ")]
        for col, x in enumerate(line, 1):
            if x is None:
                continue
            if isinstance(x, str) and x.startswith("=COUNTIFS("):
                rs.cell(row=r, column=col, value=x)
            else:
                put(rs, r, col, x)
        put(rs, r, rhead.index("Record on website") + 1, "page", f"{SITE}/models/{cid}/")
        put(rs, r, rhead.index("Review on website") + 1, "review", f"{SITE}/review/?record={cid}")
    finish(rs, rhead, rin, "C2", {"STATUS": ["in progress", "finished", "stuck"], "Done via": ["Excel", "Website"]}, dates=("Started", "Finished"))
    S = get_column_letter(rhead.index("STATUS") + 1)
    span = f"A2:{get_column_letter(len(rhead))}{rs.max_row}"
    for word, colour in (("finished", "E3E3E3"), ("in progress", "DDEBFF"), ("stuck", "FFE8D4")):
        rs.conditional_formatting.add(span, FormulaRule(formula=[f'${S}2="{word}"'], fill=PatternFill("solid", bgColor=colour)))

    # ---- Papers to find
    phead = ["Record", "Model", "Paper", "DOI", "What we have now", f"Via the {LIBRARY} library", "Publisher page", "Save as",
             "CLAIMED BY (initials)", "STATUS", "DOI you found", "Comment (where found, or what you tried)"]
    pin = ["CLAIMED BY (initials)", "STATUS", "DOI you found", "Comment (where found, or what you tried)"]
    ps = sheet(wb, "Papers to find", phead, [8, 20, 60, 28, 16, 12, 12, 40, 12, 12, 28, 50], pin)
    for r, l in enumerate(todo, 2):
        have = "preprint only" if l["file"] else ("nothing" if l["doi"] else "not identified")
        name = "osr__" + l["doi"].replace("/", "_") + ".pdf" if l["doi"] else "osr__<the DOI you found, with / replaced by _>.pdf"
        for c, x in enumerate([int(l["covidence_id"]), label(l["covidence_id"]), l["citation"], l["doi"], have, None, None, name], 1):
            if x is not None:
                put(ps, r, c, x)
        if l["doi"]:
            put(ps, r, phead.index(f"Via the {LIBRARY} library") + 1, "library", LIBKEY + l["doi"])
            put(ps, r, phead.index("Publisher page") + 1, "doi.org", "https://doi.org/" + l["doi"])
    finish(ps, phead, pin, "D2", {"STATUS": ["looking", "uploaded", "cannot get"]})

    # ---- Open questions
    qhead = ["Record", "Model", "Kind of question", "Question", "What we know", "Record on website",
             "CLAIMED BY (initials)", "STATUS", "What you found (with page, link or file)", "Your proposal", "Comment", "Decision (review lead)"]
    qin = ["CLAIMED BY (initials)", "STATUS", "What you found (with page, link or file)", "Your proposal", "Comment", "Decision (review lead)"]
    qs = sheet(wb, "Open questions", qhead, [8, 20, 26, 40, 60, 10, 12, 14, 55, 16, 36, 30], qin)
    kinds = list(KIND)
    for r, q in enumerate(sorted(queries, key=lambda q: (kinds.index(q["kind"]) if q["kind"] in kinds else 9, int(q["covidence_id"]))), 2):
        for c, x in enumerate([int(q["covidence_id"]), label(q["covidence_id"]), KIND.get(q["kind"], q["kind"]), q["query"], q["evidence"]], 1):
            put(qs, r, c, x)
        put(qs, r, 6, "page", f"{SITE}/models/{q['covidence_id']}/")
    finish(qs, qhead, qin, "E2", {"STATUS": ["looking", "proposal ready"], "Your proposal": ["keep as is", "exclude", "merge", "change the link", "other"]})

    # ---- Merged and excluded (reference)
    ms = wb.create_sheet("Merged and excluded")
    for col, w in zip("ABCDE", [12, 34, 12, 30, 90]):
        ms.column_dimensions[col].width = w
    def block(title, note, head, lines):
        ms.append([title]); ms.cell(row=ms.max_row, column=1).font = Font(bold=True, size=13)
        ms.append([note])
        ms.append(head)
        for cell in ms[ms.max_row]:
            cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor=DARK)
        for line in lines:
            ms.append(line)
        ms.append([])
    absorbed = {}
    for rec in records:
        for mid in filter(None, rec["merged_covidence_ids"].split(";")):
            p = os.path.join(ROOT, "studies", rec["folder"], f"merged_record_{mid.strip()}.json")
            absorbed[mid.strip()] = json.load(open(p, encoding="utf-8")).get("title", "") if os.path.exists(p) else ""
    block("Merged: 88 Covidence records became 77",
          "The absorbed record's papers and code sit in the folder of the record it was merged into. Nothing was deleted; all 88 are still included in Covidence.",
          ["Absorbed", "Its title", "Into", "Model", "Why"],
          [[int(m["merged_id"]), absorbed.get(m["merged_id"], ""), int(m["into_id"]), label(m["into_id"]), m["reason"]] for m in merges])
    block("Frameworks: general-purpose packages, reported separately from the models",
          "Paper items describe the study that used the package; code items describe the package.",
          ["Record", "Model", "", "", "Why"], [[int(c["covidence_id"]), label(c["covidence_id"]), "", "", c["reason"]] for c in classes])
    block("Excluded after screening: none",
          "Exclusions were made at screening in Covidence. Since then nothing has been excluded; the records below may not meet the inclusion rule and are kept until the review lead decides (sheet 'Open questions').",
          ["Record", "Model", "", "Doubt", "What we know"],
          [[int(q["covidence_id"]), label(q["covidence_id"]), "", q["query"], q["evidence"]] for q in queries if q["kind"] == "eligibility"])
    nocode = [rec for rec in records if not any(v["covidence_id"] == rec["covidence_id"] and v["unit"] == "repo" for v in values)]
    nopaper = [rec for rec in records if not any(v["covidence_id"] == rec["covidence_id"] and v["unit"] == "paper" for v in values)]
    block("Records with values for one side only",
          "Nothing was extracted from a paper or code base that could not be obtained.",
          ["Record", "Model", "", "", "What is missing"],
          [[int(rec["covidence_id"]), label(rec["covidence_id"]), "", "", "No code obtained: paper values only"] for rec in nocode]
          + [[int(rec["covidence_id"]), label(rec["covidence_id"]), "", "", "No paper obtained yet: code values only"] for rec in nopaper])
    for row in ms.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=cell.column == 5, vertical="top")

    # ---- Codebook
    cbs = wb.create_sheet("Codebook")
    cbs.append(["Item", "Field", "Answered from", "How obtained", "Type", "Allowed answers", "Definition"])
    for f in cb["fields"]:
        cbs.append([f["item"], f.get("label", f["key"]), ", ".join(f["unit"]) if isinstance(f["unit"], list) else f["unit"],
                    {"ai": "AI extraction, checked by you", "script": "script", "script+ai": "script and AI", "human": "a person (not done yet)"}.get(f["route"], f["route"]),
                    f["type"], ", ".join(map(str, f.get("levels", []))), " ".join(str(f.get("rule", "")).split())])
    for col, w in zip("ABCDEFG", [6, 34, 14, 26, 10, 50, 100]):
        cbs.column_dimensions[col].width = w
    for cell in cbs[1]:
        cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor=DARK)
    for row in cbs.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    cbs.freeze_panes = "C2"

    # ---- Start here
    RS = f"Records!${S}:${S}"
    PS = f"'Papers to find'!${get_column_letter(phead.index('STATUS') + 1)}:${get_column_letter(phead.index('STATUS') + 1)}"
    QS = f"'Open questions'!${get_column_letter(qhead.index('STATUS') + 1)}:${get_column_letter(qhead.index('STATUS') + 1)}"
    K = get_column_letter(vhead.index("YOUR DECISION") + 1)
    lines = [
        ("Open-source R models for health economic evaluation: verification workbook", "title"),
        (f"Codebook version {cb['version']}. Read 'Internship guide.docx' in the same folder before you start.", None),
        ("", None),
        ("Progress", "head"),
        ("Records finished", f'=COUNTIF({RS},"finished")', f"of {len(records)}"),
        ("Records in progress", f'=COUNTIF({RS},"in progress")', ""),
        ("Values decided in this file", f"=COUNTA(Values!{K}2:{K}{n_values + 1})", f"of {n_values} (decisions made on the website are not counted here)"),
        ("Papers uploaded", f'=COUNTIF({PS},"uploaded")', f"of {len(todo)}"),
        ("Open questions with a proposal", f'=COUNTIF({QS},"proposal ready")', f"of {len(queries)}"),
        ("", None),
        ("The three tasks", "head"),
        ("1. Check the extracted values: claim a record in 'Records', then decide every row of it in 'Values' (or on the website).", None),
        ("2. Find the missing papers: sheet 'Papers to find'.", None),
        ("3. Answer the open questions: sheet 'Open questions'. You propose, the review lead decides.", None),
        ("", None),
        ("Working in this file together", "head"),
        ("Open it from SharePoint with AutoSave on. Never work in a downloaded copy and upload it again.", None),
        ("Filter and sort only inside a sheet view (View > Sheet View > New), so that nobody else's view changes.", None),
        ("Write only in the columns with a blue heading. Do not insert, delete or reorder rows or columns.", None),
        ("Before you start a record, enter your initials in CLAIMED BY and set STATUS to 'in progress'. One record, one person.", None),
        ("", None),
        ("Decisions", "head"),
        ("right: the value follows from the source under the definition.", None),
        ("wrong: enter the corrected value and, in the comment, where you found it (page, or file and line).", None),
        ("unsure: say in the comment what is unclear. Never guess.", None),
    ]
    for r, line in enumerate(lines, 1):
        start.cell(row=r, column=1, value=line[0])
        if len(line) == 3:
            start.cell(row=r, column=2, value=line[1]); start.cell(row=r, column=3, value=line[2])
            start.cell(row=r, column=2).font = Font(bold=True)
        elif line[1] == "title":
            start.cell(row=r, column=1).font = Font(bold=True, size=14)
        elif line[1] == "head":
            start.cell(row=r, column=1).font = Font(bold=True, size=12)
    start.column_dimensions["A"].width = 34
    start.column_dimensions["B"].width = 10
    start.column_dimensions["C"].width = 70

    path = os.path.join(OUT, "verification.xlsx")
    wb.save(path)
    print(f"verification.xlsx: {len(records)} records, {n_values} values, {len(todo)} papers to find, {len(queries)} open questions")
    return records, details


def build_zip(records, details):
    """All record folders with papers and code. Git metadata is left out; the commit is in index.csv."""
    src = "\\\\?\\" + os.path.join(ROOT, "studies") if os.name == "nt" else os.path.join(ROOT, "studies")
    path = os.path.join(OUT, "records.zip")
    n = size = 0
    index = [["record", "folder", "class", "label", "title", "paper_folders", "primary_code_folder", "repository", "commit", "also_covers_records"]]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for rec in records:
            base = os.path.join(src, rec["folder"])
            d = details.get(rec["covidence_id"], {})
            c = next((c for c in d.get("code", []) if c["role"] == "primary"), {})
            papers = sorted(os.listdir(os.path.join(base, "papers"))) if os.path.isdir(os.path.join(base, "papers")) else []
            index.append([rec["covidence_id"], rec["folder"], rec["record_class"], rec["study_label"], rec["title"], "; ".join(papers),
                          d.get("repo_unit") or "", c.get("repo") or c.get("url") or "", c.get("commit") or "", rec["merged_covidence_ids"]])
            for sub in ("papers", "repo"):
                for dirpath, dirnames, filenames in os.walk(os.path.join(base, sub)):
                    dirnames[:] = [x for x in dirnames if x != ".git"]
                    for fn in filenames:
                        if fn == ".git":
                            continue
                        full = os.path.join(dirpath, fn)
                        arc = os.path.relpath(full, src).replace("\\", "/")
                        ext = os.path.splitext(fn)[1].lower()
                        z.write(full, arc, compress_type=zipfile.ZIP_STORED if ext in STORED else zipfile.ZIP_DEFLATED)
                        n += 1
                        size += os.path.getsize(full)
        import io
        buf = io.StringIO()
        csv.writer(buf, lineterminator="\n").writerows(index)
        z.writestr("index.csv", "﻿" + buf.getvalue())
        z.writestr("READ_ME.txt",
                   "Open-source R models for health economic evaluation: record folders for the value check.\n\n"
                   "One folder per record: papers/ holds the PDFs and supplements, repo/ holds the code as it was on the day it was copied.\n"
                   "index.csv lists every record with its paper folders, the code folder that was analysed and its commit.\n\n"
                   "The papers are copyrighted and much of the code has no licence. Keep this archive inside the project; do not share it or upload it elsewhere.\n"
                   "Do not run the code. See 'Internship guide.docx'.\n")
    print(f"records.zip: {n} files, {size / 1e6:.0f} MB before compression, {os.path.getsize(path) / 1e6:.0f} MB zipped")


def build_guide():
    src = os.path.join(ROOT, "internship", "GUIDE.md")
    dst = os.path.join(OUT, "Internship guide.docx")
    quarto = shutil.which("quarto")
    pandoc = [shutil.which("pandoc")] if shutil.which("pandoc") else ([quarto, "pandoc"] if quarto else None)
    if not pandoc:
        shutil.copy(src, os.path.join(OUT, "Internship guide.md"))
        print("pandoc not found: copied the guide as Markdown instead of converting it to Word")
        return
    text = open(src, encoding="utf-8").read()
    names_file = os.path.join(ROOT, "internship", "addressees.txt")
    names = [n.strip() for n in open(names_file, encoding="utf-8")] if os.path.exists(names_file) else []
    names = sorted(n for n in names if n and not n.startswith("#"))
    greeting = ("Dear " + (", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]) + ",") if names else ""
    text, n = re.subn(r"<!-- greeting:.*?-->\n\n?", greeting + "\n\n" if greeting else "", text, count=1, flags=re.S)
    if greeting and not n:
        sys.exit("GUIDE.md has no greeting marker; the names were not inserted")
    subprocess.run(pandoc + ["-f", "markdown", "-o", dst], input=text.encode("utf-8"), check=True)
    print("Internship guide.docx written" + (f", addressed to {len(names)} people" if names else ", without names (no internship/addressees.txt)"))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, text in (("papers_found", "Put the PDFs you obtained here, named as the sheet 'Papers to find' says (osr__<DOI with / replaced by _>.pdf)."),
                       ("website_exports", "Put the CSV files you export from the website's Review page here (review_<initials>_<date>.csv).")):
        os.makedirs(os.path.join(OUT, name), exist_ok=True)
        open(os.path.join(OUT, name, "_what goes here.txt"), "w", encoding="utf-8").write(text + "\n")
    records, details = build_workbook()
    build_guide()
    if "--no-zip" not in sys.argv:
        build_zip(records, details)


if __name__ == "__main__":
    sys.exit(main())
