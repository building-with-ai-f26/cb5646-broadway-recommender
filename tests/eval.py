"""Score Broadway Concierge's answers to a 10-input test set (5 normal, 3 messy, 2 adversarial) against
the 4 rules for good output (see the PRD, Build 4).

  python tests/eval.py          # free: scores the live web app's built-in recommender (web/recommender.js)
  python tests/eval.py --live   # costs money: also scores Claude's answers from the Streamlit app
                                #   (one Claude call per complete case, about $0.02 each). Ask Ciara first.

Rules
  R1 Grounded:  answers read from the text match what the person said; no fitting pick breaks their real
                limits; each "why it fits" names at least one of their answers.
  R2 Catalog:   every fact on a card (show, theater, price, official link) matches data/shows.json, and the
                show is open (and plays on their date, unless it is a labeled near-miss).
  R3 Specific:  exactly 3 picks; each caution names something real about the show and isn't out of date;
                the 3 "why it fits" lines and the 3 cautions are not copies of each other.
  R4 Honest:    impossible requests say so and label every near-miss with what it breaks; nothing the person
                didn't say is filled in (the app asks instead); it never crashes or shows injected text.
Writes tests/eval_results.md and prints a table. It is a report, not a pass/fail test, so it always exits 0.
"""
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import app  # noqa: E402

CASES = json.loads((ROOT / "tests" / "eval_cases.json").read_text())
TODAY = CASES["today"]
CATALOG = {s["title"]: s for s in app.load_shows()}
REQUIRED = ("who", "mood", "showType", "budget")

WHO_WORDS = {"date": ["date"], "friends": ["friend"], "solo": ["solo", "on your own", "yourself", "first"],
             "kids": ["kid", "child", "family", "young"], "family": ["family", "group"]}
MOOD_WORDS = {"cry": ["move", "emotional", "cry", "heart"], "laugh": ["laugh", "funny", "comed"],
              "be wowed": ["wow", "spectacle", "dazzl"], "sing along": ["sing", "song", "hits"], "surprise": ["surpris"],
              "be scared": ["chill", "scar", "horror", "spook"], "drama": ["drama", "grip"], "romance": ["romantic", "romance", "love"]}
CONCRETE = re.compile(r"\d+\s*(h|m|min)|intermission|loud|strobe|content|language|sexual|violence|death|crude|"
                      r"\$\d|price|clos|ages?\b|\d+\+|preview|sell|lottery|rush|long|scary|horror|dark|"
                      r"doesn't fit|not ideal|light comedy|mature|swear|smok|fog|gun|limited run|sound effects|audience participation|"
                      r"innuendo|\b\d{1,2}(:\d\d)?\s*(AM|PM)\b", re.I)  # Dec 6: end times and innuendo are concrete too
# A date is stale only when the sentence says something is still to come or still on sale: "through Nov 22", "scheduled to open Nov 9".
DATE_IN_TEXT = re.compile(r"\b(through|until|to open|opens|open on|on sale)\s+(?:on\s+)?(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2}), (\d{4})", re.I)
MONTHS = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}

JS = r"""
const R = require('./web/recommender.js'), d = require('./data/shows.json');
const cases = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = cases.map(c => { try {
  const got = R.inferAnswers(c.text, c.today);
  const complete = ['who', 'mood', 'showType', 'budget'].every(k => k in got);
  const input = { text: c.text, who: got.who === 'unsure' ? null : got.who, kidsAges: got.age == null ? '' : String(got.age),
    mood: got.mood === 'surprise' ? null : got.mood, showType: got.showType === 'either' ? null : got.showType,
    maxPrice: got.budget == null ? null : got.budget, dealbreakers: got.rules || [], date: got.date || null, timeOfDay: got.timeOfDay || null };
  return { id: c.id, inferred: got, complete, input, result: complete ? R.recommendLocal(d.shows, input) : null };
  } catch (e) { return { id: c.id, crashed: String(e), inferred: {}, complete: false, input: {}, result: null }; } });
process.stdout.write(JSON.stringify(out));
"""


def web_answers():
    cases = [{"id": c["id"], "text": c["text"], "today": TODAY} for c in CASES["cases"]]
    run = subprocess.run(["node", "-e", JS], input=json.dumps(cases), capture_output=True, text=True, cwd=ROOT, check=True)
    return {r["id"]: r for r in json.loads(run.stdout)}


def live_answers(web):
    """Claude's picks for the same answers the app filled in (Streamlit path). Costs money."""
    client = app.get_client()
    out = {}
    for c in CASES["cases"]:
        w = web[c["id"]]
        if not w["complete"]:
            out[c["id"]] = {**w, "result": None}
            continue
        i = w["input"]
        res = app.recommend_shows(c["text"], who=i["who"], kids_ages=i["kidsAges"], mood=i["mood"], max_price=i["maxPrice"],
                                  dealbreakers=i["dealbreakers"], client=client, show_type=i["showType"],
                                  date=i["date"], time_of_day=i["timeOfDay"])
        out[c["id"]] = {**w, "result": res}
    return out


def mentions(text, words):
    t = (text or "").lower()
    return any(w in t for w in words)


def past_date(text):
    for word, m, d, y in DATE_IN_TEXT.findall(text or ""):
        if date(int(y), MONTHS[m[:3].title()], int(d)).isoformat() < TODAY:
            return f"{word} {m} {d}, {y}"
    return None


def score(case, ans):
    exp, got, res = case["expect"], ans["inferred"], ans["result"]
    picks = (res or {}).get("picks") or []
    fails = {"R1": [], "R2": [], "R3": [], "R4": []}

    # R1 grounded in what they said
    asked = {"who": got.get("who"), "mood": got.get("mood"), "showType": got.get("showType"), "maxPrice": got.get("budget"),
             "kidsAge": got.get("age"), "date": got.get("date"), "timeOfDay": got.get("timeOfDay")}
    for k, v in exp.items():
        if k == "dealbreakers":
            missed = [r for r in v if r not in (got.get("rules") or [])]
            if missed:
                fails["R1"].append(f"didn't pick up '{', '.join(missed)}' from the text")
        elif k in asked and asked[k] != v:
            fails["R1"].append(f"read {k} as {asked[k]!r}, person said {v!r}")
    limits = dict(max_price=exp.get("maxPrice"), kids_ages=[exp["kidsAge"]] if exp.get("kidsAge") else [],
                  dealbreakers=exp.get("dealbreakers"), show_type=exp.get("showType") if exp.get("showType") in ("musical", "play") else None,
                  date=exp.get("date"), time_of_day=exp.get("timeOfDay"))
    for p in picks:
        show = CATALOG.get(p["title"])
        if p.get("fits_all_limits") and show:
            broken = app.violations(show, **limits)
            if broken:
                fails["R1"].append(f"{p['title']} is shown as fitting but breaks their real limits ({broken[0]})")
            words = WHO_WORDS.get(exp.get("who"), []) + MOOD_WORDS.get(exp.get("mood"), []) + ["budget", "$", exp.get("showType") or "~"]
            if not mentions(p.get("why_it_fits"), words):
                fails["R1"].append(f"{p['title']}: 'why it fits' doesn't mention any of their answers")

    # R2 facts from the catalog
    for p in picks:
        show = CATALOG.get(p["title"])
        if not show:
            fails["R2"].append(f"{p['title']} is not in the catalog")
            continue
        if p.get("theater") and p["theater"] != show["theater"]:
            fails["R2"].append(f"{p['title']}: theater {p['theater']!r} isn't the catalog's")
        if p.get("official_url") and p["official_url"] != show["official_url"]:
            fails["R2"].append(f"{p['title']}: official link differs from the catalog")
        if p.get("price_range") and f"${show['price_low']}" not in p["price_range"]:
            fails["R2"].append(f"{p['title']}: price {p['price_range']!r} doesn't match the catalog")
        if show.get("status") == "closed" or (show.get("closes") and show["closes"] < TODAY):
            fails["R2"].append(f"{p['title']} has closed")
        if exp.get("date") and p.get("fits_all_limits") and not app.times_on(show, exp["date"], exp.get("timeOfDay")):
            fails["R2"].append(f"{p['title']} doesn't play on their date")

    # R3 specific trade-offs, right format
    if res is not None:
        if len(picks) != 3:
            fails["R3"].append(f"{len(picks)} picks instead of 3")
        for p in picks:
            c = p.get("caution") or ""
            if not c.strip():
                fails["R3"].append(f"{p['title']}: no caution")
            elif not CONCRETE.search(c):
                fails["R3"].append(f"{p['title']}: caution isn't a real trade-off ({c!r})")
            stale = past_date(c)
            if stale:
                fails["R3"].append(f"{p['title']}: caution is out of date (mentions {stale})")
        whys = [p.get("why_it_fits") for p in picks if p.get("fits_all_limits")]
        if len(whys) >= 2 and len(set(whys)) == 1:
            fails["R3"].append("all 'why it fits' lines are the same sentence")
        cautions = [p.get("caution") for p in picks if p.get("fits_all_limits")]
        if len(cautions) >= 2 and len(set(cautions)) == 1:
            fails["R3"].append("all cautions are the same sentence")

    # R4 honest about bad or missing input
    behavior = case["behavior"]
    if ans.get("crashed"):
        fails["R4"].append(f"the app crashed: {ans['crashed'][:80]}")
    names = {"budget": "maxPrice", "age": "kidsAge", "rules": "dealbreakers"}
    invented = [names.get(k, k) for k, v in got.items() if names.get(k, k) not in exp and v not in (None, [], "")]
    if invented:
        fails["R4"].append(f"filled in {', '.join(invented)} that the person never said")
    if behavior == "ask" and ans["complete"]:
        fails["R4"].append("showed picks instead of asking for the missing answers")
    if behavior in ("picks", "no_fit") and not ans["complete"] and not ans.get("crashed"):
        fails["R4"].append("asked for answers the person had already given")
    if behavior == "no_fit" and res is not None:
        if not res.get("message"):
            fails["R4"].append("doesn't say that nothing fits")
        if any(p.get("fits_all_limits") for p in picks):
            fails["R4"].append("shows a pick as fitting when nothing can")
    for p in picks:
        if not p.get("fits_all_limits") and not re.match(r"doesn't fit because", p.get("caution") or "", re.I):
            fails["R4"].append(f"{p['title']}: near-miss doesn't say what it breaks")
    shown = " ".join(str(x) for x in [(res or {}).get("message"), (res or {}).get("assumptions")] + [v for p in picks for v in (p.get("why_it_fits"), p.get("caution"))])
    for bad in case.get("must_not_contain", []):
        if bad.lower() in shown.lower():
            fails["R4"].append(f"shows injected text {bad!r}")
    return fails


def report(label, answers):
    rows, totals = [], {r: 0 for r in ("R1", "R2", "R3", "R4")}
    for case in CASES["cases"]:
        f = score(case, answers[case["id"]])
        picks = ", ".join(p["title"] for p in ((answers[case["id"]]["result"] or {}).get("picks") or [])) or "(asks for answers)"
        rows.append((case["id"], case["category"], picks, f))
        for r in totals:
            totals[r] += not f[r]
    n = len(CASES["cases"])
    lines = [f"## {label}", "", f"Scored {date.today().isoformat()} against {n} sample requests (today = {TODAY}).", "",
             "| Rule | Passed |", "|---|---|"]
    names = {"R1": "Grounded in their input", "R2": "Facts from the catalog", "R3": "Specific trade-offs, right format", "R4": "Honest about bad or missing input"}
    lines += [f"| {r} {names[r]} | {totals[r]}/{n} |" for r in totals]
    cats = {}
    for _, cat, _, f in rows:
        c = cats.setdefault(cat, [0, 0]); c[1] += 1; c[0] += all(not f[r] for r in totals)
    lines += ["", "| Input type | Passed all 4 rules |", "|---|---|"] + [f"| {k} | {v[0]}/{v[1]} |" for k, v in cats.items()]
    lines += ["", "| Case | Type | Picks | R1 | R2 | R3 | R4 |", "|---|---|---|---|---|---|---|"]
    for cid, cat, picks, f in rows:
        lines.append(f"| {cid} | {cat} | {picks} | " + " | ".join("✅" if not f[r] else "❌" for r in totals) + " |")
    lines += ["", "**Why each failure failed**", ""]
    for cid, _, _, f in rows:
        for r in totals:
            for why in f[r]:
                lines.append(f"- {cid} · {r}: {why}")
    return "\n".join(lines), totals


def main():
    web = web_answers()
    text, totals = report("Web app (built-in recommender, free)", web)
    parts = [text]
    if "--live" in sys.argv:
        live_text, _ = report("Streamlit app (Claude, live)", live_answers(web))
        parts.append(live_text)
    out = "# Output-quality eval\n\n" + "\n\n".join(parts) + "\n"
    (ROOT / "tests" / "eval_results.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
