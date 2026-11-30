"""Checks the Streamlit app when someone changes their mind after the picks are shown:
picks stay on screen with an "answers changed" note (no new AI call until they click),
and newly typed text can change an answer, even one they picked by hand.
Claude is replaced by a fake, so this costs nothing. Run: python tests/test_picks_follow_changes_streamlit.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app  # noqa: E402
import analytics  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

calls = []


def fake_recommend(text, **kw):
    calls.append(kw)
    return {"picks": [], "message": f"fake picks for mood={kw.get('mood')}", "assumptions": ""}


app.recommend_shows = fake_recommend
analytics.track = lambda *a, **k: None

failures = 0


def check(name, ok):
    global failures
    print(("PASS " if ok else "FAIL ") + name)
    failures += not ok


STALE = "You changed your answers"
base = "Date night with my partner. Something romantic that might make us cry, a musical, $150 max per ticket."
at = AppTest.from_file(str(ROOT / "streamlit_app.py"), default_timeout=30)
at.run()
at.text_area[0].set_value(base).run()
check("description fills mood = cry", at.selectbox(key="mood").value == "cry")
at.button[0].click().run()
check("picks shown after Find", any("mood=cry" in i.value for i in at.info) and len(calls) == 1)

at.text_area[0].set_value(base + " Actually my mom is coming instead, and we'd rather laugh. A play is fine.").run()
check("added text updates who / mood / type",
      (at.selectbox(key="who").value, at.selectbox(key="mood").value, at.radio(key="show_type").value) == ("family", "laugh", "Play"))
check("old picks stay, with an 'answers changed' note", any(STALE in w.value for w in at.warning) and any("mood=cry" in i.value for i in at.info))
check("no AI call until Find is clicked", len(calls) == 1)

at.selectbox(key="mood").set_value("be wowed").run()
text = at.text_area[0].value
at.text_area[0].set_value(text.replace("romantic", "romantc")).run()
check("fixing a typo keeps the mood picked by hand", at.selectbox(key="mood").value == "be wowed")
at.text_area[0].set_value(at.text_area[0].value + " Something that will make us cry.").run()
check("new text changes the mood picked by hand", at.selectbox(key="mood").value == "cry")

at.button[0].click().run()
check("Find again gives new picks and clears the note",
      len(calls) == 2 and not any(STALE in w.value for w in at.warning) and any("mood=cry" in i.value for i in at.info)
      and calls[-1].get("who") == "family")

print(f"\n{failures} check(s) failed." if failures else "\nAll Streamlit change checks passed.")
sys.exit(1 if failures else 0)
