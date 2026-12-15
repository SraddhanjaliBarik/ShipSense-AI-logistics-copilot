import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "shipsense"))
import tools  # noqa: E402

rows = [json.loads(line) for line in (ROOT / "evals" / "qa.jsonl").read_text().splitlines() if line.strip()]

hit1 = hit3 = 0
for r in rows:
    res = tools.search_policies(r["q"], k=3)
    sections = [x["section"] for x in res]
    ok1 = bool(sections) and sections[0] == r["expect"]
    ok3 = r["expect"] in sections
    hit1 += ok1
    hit3 += ok3
    if not ok3:
        print("MISS:", r["q"], "->", sections)

n = len(rows)
print(f"hit@1 = {hit1}/{n} ({100 * hit1 / n:.0f}%)")
print(f"hit@3 = {hit3}/{n} ({100 * hit3 / n:.0f}%)")