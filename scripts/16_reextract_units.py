"""Extract single papers again without touching the other units of their tasks.

Used when the source of one paper has changed after the run (a preprint replaced by the
published version). The units are listed in extraction/reextraction_units.csv
(task, unit, unit_id, date, reason). Working files are in data/cache/reextraction/ (not committed).

  prepare               one task file per listed unit, holding that unit only
                        -> data/cache/reextraction/tasks/<task>.json
                        The two extractors write data/cache/reextraction/raw/<task>__h.json and __s.json.
  splice-raw            put each extractor's new answers for the unit into extraction/raw/<task>__<h|s>.json;
                        the other units in those files stay as they are. The old files are kept in
                        data/cache/reextraction/superseded/.
                        Then run scripts 12 and 14 as usual.
  prepare-adjudication  the disputed fields of the listed units only
                        -> data/cache/reextraction/adjudication/<task>.json
                        The adjudicator writes data/cache/reextraction/adjudication/<task>__adj.json.
  splice-adjudication   replace the decisions for the unit in extraction/adjudication/<task>__adj.json;
                        decisions for other units stay. Then run script 15.

Run:   python -I scripts/16_reextract_units.py <step>
"""
import csv, json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(ROOT, "extraction")
WORK = os.path.join(ROOT, "data", "cache", "reextraction")
REL_WORK = "data/cache/reextraction"


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump(obj, path, indent=1):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=indent, ensure_ascii=False)


def units():
    with open(os.path.join(EXT, "reextraction_units.csv"), encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f)]
    for r in rows:
        if r["unit"] != "paper":
            sys.exit("only paper units can be extracted again with this script")
    return rows


def keep(path, kind):
    """Copy a file that is about to be changed into superseded/, once."""
    dst = os.path.join(WORK, "superseded", kind, os.path.basename(path))
    if os.path.exists(path) and not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(path, dst)


def prepare():
    for u in units():
        task = load(os.path.join(EXT, "tasks", u["task"] + ".json"))
        mine = [p for p in task["paper_units"] if p["id"] == u["unit_id"]]
        if len(mine) != 1:
            sys.exit(f"{u['task']}: no paper unit {u['unit_id']}")
        one = dict(task, paper_units=mine, repo_unit=None, repo_fields=[])
        dump(one, os.path.join(WORK, "tasks", u["task"] + ".json"))
        print(f"{u['task']}: {u['unit_id']}, {len(one['paper_fields'])} fields, text {mine[0]['text']}")
    os.makedirs(os.path.join(WORK, "raw"), exist_ok=True)


def new_fields(u, ext):
    """The extractor's new answers for the unit; stops if the file is unusable or incomplete."""
    path = os.path.join(WORK, "raw", f"{u['task']}__{ext}.json")
    j = load(path)
    task = load(os.path.join(WORK, "tasks", u["task"] + ".json"))
    got = [x for x in j.get("units", []) if x.get("unit") == "paper"]
    if len(got) != 1:
        sys.exit(f"{u['task']} {ext}: expected one paper unit in the new file, found {len(got)}")
    fields = got[0].get("fields") or {}
    missing = [k for k in task["paper_fields"] if not isinstance(fields.get(k), dict) or "value" not in fields[k]]
    if missing:
        sys.exit(f"{u['task']} {ext}: keys missing in the new file: {', '.join(missing)}")
    return {k: fields[k] for k in task["paper_fields"]}, j.get("task_note", "")


def splice_raw():
    for u in units():
        for ext in ("h", "s"):
            fields, note = new_fields(u, ext)
            path = os.path.join(EXT, "raw", f"{u['task']}__{ext}.json")
            keep(path, "raw")
            j = load(path)
            papers = [x for x in j["units"] if x.get("unit") == "paper"]
            hit = [x for x in papers if x.get("id") == u["unit_id"]] or (papers if len(papers) == 1 else [])
            if len(hit) != 1:
                sys.exit(f"{u['task']} {ext}: cannot find the unit {u['unit_id']} in {os.path.relpath(path, ROOT)}")
            hit[0]["id"] = u["unit_id"]
            hit[0]["fields"] = fields
            add = f"[{u['unit_id']} extracted again on {u['date']}: {u['reason']}]" + (f" {note}" if note else "")
            if add not in (j.get("task_note") or ""):
                j["task_note"] = ((j.get("task_note") or "") + " " + add).strip()
            dump(j, path)
            print(f"{u['task']}__{ext}: {len(fields)} fields of {u['unit_id']} replaced")


def prepare_adjudication():
    todo = []
    for u in units():
        src = os.path.join(EXT, "adjudication", u["task"] + ".json")
        disputed = [d for d in (load(src)["disputed"] if os.path.exists(src) else [])
                    if d["unit"] == "paper" and d["unit_id"] == u["unit_id"]]
        out = os.path.join(WORK, "adjudication", u["task"] + ".json")
        if disputed:
            dump({"task": u["task"], "task_file": f"{REL_WORK}/tasks/{u['task']}.json", "disputed": disputed}, out)
            todo.append(u["task"])
        elif os.path.exists(out):
            os.remove(out)
        print(f"{u['task']}: {len(disputed)} disputed fields of {u['unit_id']}")
    print("to adjudicate:", " ".join(todo) or "nothing")


def splice_adjudication():
    for u in units():
        path = os.path.join(EXT, "adjudication", u["task"] + "__adj.json")
        new_path = os.path.join(WORK, "adjudication", u["task"] + "__adj.json")
        wanted = os.path.exists(os.path.join(WORK, "adjudication", u["task"] + ".json"))
        if wanted and not os.path.exists(new_path):
            sys.exit(f"{u['task']}: disputed fields but no adjudicator file {os.path.relpath(new_path, ROOT)}")
        task = load(os.path.join(EXT, "tasks", u["task"] + ".json"))
        only_paper = len(task["paper_units"]) == 1
        old = load(path) if os.path.exists(path) else {"task": u["task"], "decisions": [], "codebook_issues": ""}
        keep(path, "adjudication")
        # with a single paper in the task, adjudicators sometimes wrote a slightly different unit id
        stay = [d for d in old.get("decisions", [])
                if not (d.get("unit") == "paper" and (only_paper or d.get("unit_id") == u["unit_id"]))]
        new = load(new_path).get("decisions", []) if wanted else []
        for d in new:
            d["unit"], d["unit_id"] = "paper", u["unit_id"]
        old["decisions"] = stay + new
        if wanted:
            issues = (load(new_path).get("codebook_issues") or "").strip()
            if issues and issues not in (old.get("codebook_issues") or ""):
                old["codebook_issues"] = ((old.get("codebook_issues") or "") + " " + issues).strip()
        if old["decisions"] or os.path.exists(path):
            dump(old, path)
        print(f"{u['task']}: {len(old.get('decisions', [])) - len(new)} decisions kept, {len(new)} new for {u['unit_id']}")


if __name__ == "__main__":
    steps = {"prepare": prepare, "splice-raw": splice_raw, "prepare-adjudication": prepare_adjudication,
             "splice-adjudication": splice_adjudication}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit(__doc__)
    steps[sys.argv[1]]()
