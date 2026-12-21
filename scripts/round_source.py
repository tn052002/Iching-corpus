"""Source revision: one hexagram per claim, immutable original, pilot pause."""
import argparse
import json
import re
from pathlib import Path

ROOT=Path("workflow/source-revision")
STATE=ROOT/"progress.json"
SOURCE=Path("sources/original")
OUT=Path("sources/revised")
INDEX=Path("editorial/source-revision/hexagram-index.json")
MAX_REWORKS=3
EDITABLE=("title","naturalImage","symbolicInterpretation","coreMeaning","shadow","distilledWisdom")


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def read(p):
    return json.loads(p.read_text(encoding="utf-8"))


def write(p,d):
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def index():
    rows=read(INDEX)
    require([r["number"] for r in rows]==list(range(1,65)),"Index numbers")
    by_lines={}
    for r in rows:
        lines=r["lines"]
        require(len(lines)==6 and all(type(x) is int and x in (0,1) for x in lines),"Index lines")
        src=read(SOURCE/r["file"])
        require(all(src[k]==r[k] for k in ("number","name","lines")),"Index mismatch")
        require(tuple(lines) not in by_lines,"Duplicate hexagram")
        by_lines[tuple(lines)]=r["number"]
    return rows,by_lines


def paths(obj):
    ed=obj["editorial"]
    require(all(k in ed for k in EDITABLE),"Editorial fields missing")
    p={f"editorial.{k}" for k in EDITABLE}
    require([r["position"] for r in obj["lineReadings"]]==list(range(1,7)),"Hao order")
    p|={f"lineReadings.{i}.{k}" for i in range(6) for k in ("title","interpretation")}
    if "specialReading" in obj:
        p|={f"specialReading.{k}" for k in ("title","interpretation","distilledWisdom")}
    return p


def value(obj,path):
    for k in path.split("."):
        obj=obj[int(k)] if isinstance(obj,list) else obj[k]
    return obj


def normalized(obj,p):
    v=json.loads(json.dumps(obj))
    for path in p:
        root,leaf=path.rsplit(".",1)
        value(v,root)[leaf]="<editable>"
    return v


def nonempty(s):
    return isinstance(s,str) and bool(s.strip())


def verify(n,rows,by_lines):
    file=rows[n-1]["file"]
    src=read(SOURCE/file)
    out=read(OUT/file)
    p=paths(src)
    require(paths(out)==p,"Editable field mismatch")
    require(normalized(src,p)==normalized(out,p),"Immutable fields changed")
    require(all(nonempty(value(out,k)) for k in p),"Empty text")
    require("lifeAreas" not in out["editorial"],"No lifeAreas")
    require(src["editorial"]["artwork"]==out["editorial"]["artwork"],"Artwork changed")
    a=read(ROOT/"audits"/f"{n:02}.json")
    require(a["number"]==n and a["sourceFile"]==file,"Audit identity")
    ws=a["witnesses"]
    witnesses={w["id"]:w for w in ws}
    require(len(ws)==len(witnesses)>=2,"Witness IDs")
    require(all(nonempty(w["title"]) and nonempty(w["accessed"]) and w["url"].startswith("https://")
                and w["layer"] in ("jing","zhuan","commentary") for w in ws),"Witness metadata")
    require({w["layer"] for w in ws}>={"jing","zhuan","commentary"},"Separate classical/tradition/commentary layers")
    anchors={x["id"]:x for x in a["anchors"]}
    require(len(anchors)==len(a["anchors"]) and all(x["witnessId"] in witnesses and nonempty(x["locator"]) and nonempty(x["gloss"]) for x in anchors.values()),"Evidence anchors")
    for k in ("nature","movement","timeAndPosition","limits","uncertainty"):
        require(nonempty(a["meaning"][k]),f"Meaning {k}")
    decisions={x["path"]:x for x in a["decisions"]}
    require(len(decisions)==len(a["decisions"]) and set(decisions)==p,"Full field audit")
    for k,d in decisions.items():
        require(d["decision"] in ("keep","revise","rewrite") and nonempty(d["reason"]),"Decision "+k)
        require(d["anchorIds"] and set(d["anchorIds"])<=anchors.keys(),"Unsupported "+k)
        require((value(src,k)==value(out,k))==(d["decision"]=="keep"),"Decision/content mismatch "+k)
    scenarios=a["scenarios"]
    require({x["kind"] for x in scenarios}=={"static","main","changing-line","emerging"} and len(scenarios)==4,"Scenario coverage")
    for s in scenarios:
        main=s["main"]
        cp=s["changingPositions"]
        require(type(main) is int and 1<=main<=64 and isinstance(cp,list) and len(set(cp))==len(cp) and all(type(x) is int and 1<=x<=6 for x in cp),"Scenario input")
        require(nonempty(s["observation"]),"Scenario explanation")
        lines=rows[main-1]["lines"][:]
        for i in cp:
            lines[i-1]^=1
        require(s["emerging"]==(by_lines[tuple(lines)] if cp else None),"Wrong emerging hexagram")
        if s["kind"]=="static":
            require(main==n and not cp,"Static role")
        elif s["kind"] in ("main","changing-line"):
            require(main==n and bool(cp),"Main role")
            if s["kind"]=="changing-line":
                require(len(cp)==1,"One line example")
        else:
            require(main!=n and s["emerging"]==n,"Emerging role")
    require([x["position"] for x in a["lineChecks"]]==list(range(1,7)) and all(nonempty(x["observation"]) for x in a["lineChecks"]),"Six independent signals")
    require(nonempty(a["reviews"]["faithfulness"]) and nonempty(a["reviews"]["editorial"]),"Review notes")
    require(a["acceptance"]=="PASS_WORKER","Worker acceptance")
    log=(ROOT/"review-log"/f"{n:02}.md").read_text(encoding="utf-8").strip()
    require(log.splitlines()[-1:]==["PASS"],"Review status")


def run(action,n=None):
    d=read(STATE)
    r=d["hexagrams"]
    require(d["version"]=="source-revision-1.0" and type(d["enabled"]) is bool,"State version")
    require([x["number"] for x in r]==list(range(1,65)),"Queue order")
    if action=="pause":
        d["enabled"]=False
    if not d["enabled"] and action!="start":
        require(action in ("signal","pause"),"Paused")
        rows,by_lines=index()
        for row in r:
            if row["status"]=="completed":
                verify(row["number"],rows,by_lines)
        result="TOKA_SOURCE_WAIT paused"
    else:
        rows,by_lines=index()
        d["enabled"]=True
        for row in r:
            i=row["number"]
            if row["status"]!="completed":
                break
            verify(i,rows,by_lines)
        else:
            require(action=="signal","Already completed")
            require(set(OUT.glob("*.json"))=={OUT/x["file"] for x in rows},"Output set")
            return "TOKA_SOURCE_DONE total=64"
        require(all(x["status"]=="pending" for x in r[i:]),"Out of order")
        status, retry=row["status"],row["reworks"]
        require(type(retry) is int and 0<=retry<=MAX_REWORKS,"Retry")
        require(status!="pending" or retry==0,"Pending retry")
        require(status!="rework" or retry>0,"Rework count")
        require(status!="blocked" or retry==MAX_REWORKS,"Premature block")
        if action not in ("signal","start"):
            require(i==n,"Stale request")
            if action=="claim":
                require(status in ("pending","rework"),"Already claimed")
                status="in_progress"
            elif action=="reset":
                require(status in ("blocked","in_progress"),"No claim to reset")
                if status=="blocked":
                    retry=0
                status="rework" if retry else "pending"
            else:
                require(status=="in_progress","Missing claim")
                if action=="finish":
                    verify(i,rows,by_lines)
                    status="completed"
                    if d.get("pauseAfter")==i:
                        d["enabled"]=False
                        del d["pauseAfter"]
                elif action=="fail":
                    log=(ROOT/"review-log"/f"{i:02}.md").read_text(encoding="utf-8").strip()
                    require(len(log.splitlines())>1 and log.endswith(f"FAIL attempt={retry}"),"Missing failure evidence")
                    if retry<MAX_REWORKS:
                        retry+=1
                        status="rework"
                    else:
                        status="blocked"
                else:
                    raise ValueError(action)
            row.update(status=status,reworks=retry)
        code=dict(pending="NEXT",in_progress="WAIT",completed="ROUND_DONE",rework="REWORK",blocked="BLOCKED")[status]
        result=f"TOKA_SOURCE_{code} hex={i:02}"
        if status=="rework":
            result+=f" retry={retry}"
    if action!="signal":
        write(STATE,d)
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["signal","start","pause","claim","finish","fail","reset"])
    parser.add_argument("number",type=int,nargs="?")
    args=parser.parse_args()
    print(run(args.action,args.number))
