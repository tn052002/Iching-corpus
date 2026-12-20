"""One ordered queue. Commit each transition against the previously read remote SHA."""
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

MAX_REWORKS = 3
STATE = Path("workflow/vi-v2.0/progress.json")
SCHEMA = json.loads(Path("editorial/vi-v2.0/output-schema.json").read_text())
DOMAINS = SCHEMA["properties"]["domain"]["enum"]
VALIDATOR = Draft202012Validator(SCHEMA)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sources():
    files = {}
    for path in Path("sources/original").glob("*.json"):
        doc = json.loads(path.read_text())
        n = doc["number"]
        check(n not in files and path.name.startswith(f"{n:02}-"), path)
        for key in ("name", "shortName", "chineseName"):
            check(doc[key].strip(), path)
        for key in ("coreMeaning", "shadow", "distilledWisdom"):
            check(doc["editorial"][key].strip(), path)
        lines = doc["lineReadings"]
        check([x["position"] for x in lines] == list(range(1, 7)), path)
        check(all(x["title"].strip() and x["interpretation"].strip() for x in lines), path)
        files[n] = (path.name, doc)
    check(set(files) == set(range(1, 65)), "Need 64 originals")
    text = Path("sources/64-reflection-questions.md").read_text()
    ids = re.findall(r"(?m)^\|\s*\*\*(\d+)\s*·[^|]+\|\s*[^|\s][^|\n]*\|", text)
    check(sorted(map(int, ids)) == list(range(1, 65)), "Need 64 numbered questions")
    return files


def verify(n, files):
    filename, original = files[n]
    log = Path(f"workflow/vi-v2.0/review-log/{n:02}.md")
    check(log.read_text().strip().endswith("PASS"), log)
    latest = re.split(r"(?m)^FAIL attempt=\d+\s*$", log.read_text())[-1]
    for gate in range(1, 11):
        check(f"G{gate} PASS" in latest.splitlines(), f"Missing G{gate} review")
    seen = set()
    for domain in DOMAINS:
        path = Path("corpus/vi-v2.0") / domain / filename
        doc = json.loads(path.read_text())
        VALIDATOR.validate(doc)
        check(doc["source"]["editorialVersion"] == "2.0", path)
        for key in ("number", "name", "shortName", "chineseName"):
            check(doc[key] == original[key], path)
        check(doc["domain"] == domain and doc["source"]["file"] == filename, path)
        check(doc["source"]["reflectionQuestionId"] == n, path)
        check([x["position"] for x in doc["lineReadings"]] == list(range(1, 7)), path)
        for body in [*doc["editorial"].values(), *[x["title"] for x in doc["lineReadings"]], *[x["interpretation"] for x in doc["lineReadings"]]]:
            normalized = " ".join(body.casefold().split())
            check(normalized not in seen, f"Duplicate paragraph in {path}")
            seen.add(normalized)


def run(action, number=None):
    data = json.loads(STATE.read_text())
    rows = data["hexagrams"]
    check([r["number"] for r in rows] == list(range(1, 65)), "Queue must be 01..64")
    check(type(data["enabled"]) is bool, "Invalid enabled flag")
    if action == "pause":
        data["enabled"] = False
    if not data["enabled"] and action != "start":
        check(action in ("signal", "pause"), "Queue disabled")
        result = "TOKA_V2_WAIT paused"
    else:
        files = sources()
        data["enabled"] = True
        for row in rows:
            n = row["number"]
            if row["status"] != "completed":
                break
            verify(n, files)
        else:
            check(action == "signal", "Queue complete")
            expected = {Path("corpus/vi-v2.0") / d / name for d in DOMAINS for name,_ in files.values()}
            check(set(Path("corpus/vi-v2.0").rglob("*.json")) == expected, "Unexpected corpus file")
            return "TOKA_V2_DOMAIN_CORPUS_DONE total=64"
        check(all(r["status"] == "pending" for r in rows[n:]), "Out of order")
        status = row["status"]
        retry = row.get("reworks", 0)
        check(type(retry) is int and 0 <= retry <= MAX_REWORKS, "Invalid retry number")
        check(status != "rework" or retry > 0, "Missing retry number")
        check(status != "pending" or retry == 0, "Unexpected retry number")
        check(status != "blocked" or retry == MAX_REWORKS, "Premature block")
        if action not in ("signal", "start"):
            check(number == n, "Stale hexagram")
            if action == "claim":
                check(status in ("pending", "rework"), "Already claimed or blocked")
                status = "in_progress"
            elif action in ("finish", "fail"):
                check(status == "in_progress", "Missing claim")
                if action == "finish":
                    verify(n, files)
                    status = "completed"
                    if data.get("pauseAfter") == n:
                        data["enabled"] = False
                        del data["pauseAfter"]
                else:
                    log = Path(f"workflow/vi-v2.0/review-log/{n:02}.md").read_text().strip()
                    check(log.endswith(f"FAIL attempt={retry}") and len(log.splitlines()) > 1,
                          "Record findings and current failed attempt")
                    if retry < MAX_REWORKS:
                        retry += 1
                        status = "rework"
                    else:
                        status = "blocked"
            elif action == "reset":
                check(status in ("blocked", "in_progress"), "No claim to recover")
                if status == "blocked":
                    retry = 0
                status = "rework" if retry else "pending"
            else:
                raise ValueError("Unknown action")
            row.update(status=status, reworks=retry)
        code = dict(pending="TOKA_V2_EDITORIAL_NEXT", in_progress="TOKA_V2_WAIT",
                    rework="TOKA_V2_EDITORIAL_REWORK", blocked="TOKA_V2_EDITORIAL_BLOCKED",
                    completed="TOKA_V2_EDITORIAL_ROUND_DONE")[status]
        result = f"{code} hex={n:02}"
        if status == "rework":
            result += f" retry={retry}"
    if action != "signal":
        STATE.write_text(json.dumps(data, indent=2) + "\n")
    return result


if __name__ == "__main__":
    print(run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None))
