"""One source, one hexagram, eight original perspectives."""
from pathlib import Path
import json
import sys
from jsonschema import Draft202012Validator

SOURCE = Path("sources/original")
OUT = Path("corpus/vi-v3.0")
QUEUE = Path("workflow/vi-v3.0")
STATE = QUEUE / "progress.json"
RULES = Path("editorial/vi-v3.0")


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


KEYS = list(read(RULES / "domains.json"))
VALIDATOR = Draft202012Validator(read(RULES / "output-schema.json"))


def require(ok, info):
    if not ok:
        raise ValueError(info)


def source_path(n):
    paths = list(SOURCE.glob(f"{n:02}-*.json"))
    require(len(paths) == 1, f"Expected one source for {n}")
    return paths[0]


def validate(src, doc):
    VALIDATOR.validate(doc)
    original = json.loads(json.dumps(doc))
    views = original["editorial"].pop("lifeAreas")
    require(json.dumps(original, sort_keys=True) == json.dumps(src, sort_keys=True), "Original changed")
    require([r["position"] for r in original["lineReadings"]] == list(range(1,7)), "Line order")
    require(set(views) == set(KEYS) and len(views)==8, "Wrong areas")
    for field in ("title","interpretation"):
        texts = [" ".join(v[field].casefold().split()) for v in views.values()]
        require(len(set(texts)) == 8, "Duplicate " + field)
        lo, hi = (3, 16) if field == "title" else (25, 65)
        require(all(lo <= len(t.split()) <= hi for t in texts), "Length of " + field)


def verify(n):
    p = source_path(n)
    src = read(p)
    require(src["number"] == n, p)
    validate(src, read(OUT / p.name))
    report = (QUEUE / "review-log" / f"{n:02}.md").read_text().strip()
    require(report.splitlines()[-1:] == ["PASS"], "Missing review")
    latest = report.split("FAIL attempt=")[-1]
    require(all(k in latest for k in KEYS), "Document each source mapping")


def run(action, n=None):
    data = read(STATE)
    rows = data["hexagrams"]
    require([r["number"] for r in rows] == list(range(1,65)), "Invalid queue")
    require(data["version"]=="3.0" and type(data["enabled"]) is bool, "Wrong state")
    if action in ("start","pause"):
        data["enabled"] = action=="start"
    if not data["enabled"]:
        require(action in ("pause","signal"), "Queue paused")
        result = "TOKA_V3_WAIT paused"
    else:
        for row in rows:
            i = row["number"]
            if row["status"] != "completed":
                break
            verify(i)
        else:
            require(action=="signal","Already complete")
            require(set(OUT.rglob("*.json")) == {OUT/source_path(i).name for i in range(1,65)}, "Extra outputs")
            return "TOKA_V3_DONE total=64"
        require(all(r["status"]=="pending" for r in rows[i:]),"Out of order")
        status, retry = row["status"],row["reworks"]
        require(0 <= retry <= 3 and (status!="blocked" or retry==3),"Invalid budget")
        require(status!="pending" or retry==0,"Pending with retry")
        require(status!="rework" or retry>0,"Missing retry")
        if action not in ("signal","start"):
            require(i==n,"Wrong hexagram")
            if action=="claim":
                require(status in ("pending","rework"),"Already claimed")
                status="in_progress"
            elif action=="reset":
                require(status in ("in_progress","blocked"),"Not recoverable")
                if status=="blocked":
                    retry=0
                status="rework" if retry else "pending"
            else:
                require(status=="in_progress","Missing claim")
                if action=="finish":
                    verify(i)
                    status="completed"
                elif action=="fail":
                    report=(QUEUE/"review-log"/f"{i:02}.md").read_text().strip()
                    require(report.endswith(f"FAIL attempt={retry}") and "\n" in report,"Wrong attempt")
                    if retry<3:
                        retry+=1
                        status="rework"
                    else:
                        status="blocked"
                else:
                    raise ValueError(action)
            row.update(status=status,reworks=retry)
        tag=dict(pending="NEXT",rework="REWORK",in_progress="WAIT",blocked="BLOCKED",completed="ROUND_DONE")[status]
        result=f"TOKA_V3_{tag} hex={i:02}"
        if status=="rework":
            result+=f" retry={retry}"
    if action!="signal":
        STATE.write_text(json.dumps(data,indent=2)+"\n")
    return result


if __name__=="__main__":
    print(run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None))
