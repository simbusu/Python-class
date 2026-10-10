"""Checks content.py:
  - every reference solution passes all of its tests
  - every quiz question marked check=True prints exactly the correct option
  - ids are unique and answers are valid indexes
Run:  python validate_content.py
"""
import sys
from content import UNITS
from runner import run_code, grade


def main():
    problems = 0
    errors = 0
    seen_units = set()
    for u in UNITS:
        assert u["id"] not in seen_units, "duplicate unit id " + u["id"]
        seen_units.add(u["id"])
        for qi, q in enumerate(u["quiz"], 1):
            if not (0 <= q["answer"] < len(q["options"])):
                print(f"{u['id']} Q{qi}: answer index out of range"); errors += 1
            if len(set(q["options"])) != len(q["options"]):
                print(f"{u['id']} Q{qi}: duplicate options"); errors += 1
            if q.get("check"):
                r = run_code(q["code"])
                got = r["stdout"].rstrip("\n").rstrip()
                want = q["options"][q["answer"]]
                if got != want:
                    print(f"{u['id']} Q{qi}: output {got!r} != correct option {want!r}  {r['stderr']}"); errors += 1
                others = [o for i, o in enumerate(q["options"]) if i != q["answer"] and o == got]
                if others:
                    print(f"{u['id']} Q{qi}: another option equals the output"); errors += 1
        ids = set()
        for p in u["problems"]:
            assert p["id"] not in ids, f"duplicate problem id {u['id']}/{p['id']}"
            ids.add(p["id"])
            problems += 1
            passed, total, details = grade(p["solution"], p)
            if passed != total:
                errors += 1
                print(f"{u['id']}/{p['id']} {p['title']}: solution passes {passed}/{total}")
                for d in details:
                    if not d["ok"]:
                        print("   ", d)
            # the starter code must NOT already pass every test
            sp, st, _ = grade(p["starter"], p)
            if sp == st:
                print(f"{u['id']}/{p['id']}: starter code already passes all tests"); errors += 1
    nq = sum(len(u["quiz"]) for u in UNITS)
    print(f"Checked {len(UNITS)} units, {nq} quiz questions, {problems} problems: {errors} problem(s) found")
    return errors


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
