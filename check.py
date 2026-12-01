#!/usr/bin/env python3
"""Check every problems/*.json record against schema/problem.schema.json and DEFINITION.md.

    python3 check.py            # check the records
    python3 check.py --selftest # also check that broken records are rejected

Standard library only.
"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SCHEMA = json.loads((ROOT / "schema" / "problem.schema.json").read_text())
PREDICATE_CLASSES = ("not-solvable", "finite", "expressible")
CONDITION_CLASSES = ("resolvable", "unresolvable")
TYPES = {"object": dict, "array": list, "string": str, "integer": int, "boolean": bool}


def validate(value, schema, path="$"):
    """The subset of JSON Schema that schema/problem.schema.json uses."""
    errs = []
    if "enum" in schema and value not in schema["enum"]:
        return [f"{path}: {value!r} not in {schema['enum']}"]
    t = schema.get("type")
    if t and (not isinstance(value, TYPES[t]) or (t == "integer" and isinstance(value, bool))):
        return [f"{path}: expected {t}"]
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errs.append(f"{path}: empty")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errs.append(f"{path}: {value!r} does not match {schema['pattern']}")
    if isinstance(value, int) and "minimum" in schema and value < schema["minimum"]:
        errs.append(f"{path}: below {schema['minimum']}")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errs.append(f"{path}: fewer than {schema['minItems']} items")
        for i, item in enumerate(value):
            errs += validate(item, schema.get("items", {}), f"{path}[{i}]")
    if isinstance(value, dict):
        props = schema.get("properties", {})
        errs += [f"{path}: missing {k}" for k in schema.get("required", []) if k not in value]
        if schema.get("additionalProperties") is False:
            errs += [f"{path}: unknown field {k}" for k in value if k not in props]
        for k, v in value.items():
            if k in props:
                errs += validate(v, props[k], f"{path}.{k}")
    return errs


def run(src):
    return eval(src, {"__builtins__": {}}, {})


def semantics(rec, ids):
    """The rules of DEFINITION.md §3.1 and §4."""
    errs = []
    cls, cond, sol = rec["class"], rec["condition"], rec["solutions"]
    if cls in PREDICATE_CLASSES and cond["kind"] != "predicate":
        errs.append(f"class {cls} is expressible, so its condition must be a predicate")
    if cls in CONDITION_CLASSES:
        if cond["kind"] != "condition":
            errs.append(f"class {cls} is not expressible, so it has no predicate")
        if "python" in cond:
            errs.append("a condition that is not a predicate cannot have a python checker")
        if "stop" not in cond:
            errs.append("a condition that is not a predicate needs a stop test")
        if sol["complete"]:
            errs.append(f"class {cls} has infinitely many solutions (finite sets are recursive)")
    if cls == "not-solvable" and (sol["known"] or not sol["complete"]):
        errs.append("not-solvable needs known = [] and complete = true")
    if cls == "finite" and (not sol["known"] or not sol["complete"]):
        errs.append("finite needs the full non-empty solution list with complete = true")
    if cls == "expressible" and (not sol["known"] or sol["complete"]):
        errs.append("expressible (E∖F) needs a non-empty sample with complete = false")
    if cls == "resolvable" and not rec["resolutions"]:
        errs.append("resolvable needs at least one valid resolution")
    if cls == "unresolvable" and rec["resolutions"]:
        errs.append("unresolvable cannot list a valid resolution")
    for a in rec["analogies"]:
        if a["to"] not in ids or a["to"] == rec["id"]:
            errs.append(f"analogy to unknown or self problem {a['to']!r}")
    if "python" in cond:
        if "bound" not in cond or "python" not in rec["freedom"]:
            return errs + ["a python checker needs condition.bound and freedom.python"]
        try:
            pred, enum = run(cond["python"]), run(rec["freedom"]["python"])
            for s in sol["known"]:
                if pred(s) is not True:
                    errs.append(f"known solution {s!r} fails the predicate")
            hits = [c for c in map(enum, range(cond["bound"])) if pred(c) is True]
        except Exception as e:  # noqa: BLE001 - report any failure of record code
            return errs + [f"python failed: {e!r}"]
        if sol["complete"]:
            errs += [f"{h!r} satisfies the predicate but is not a known solution" for h in hits if h not in sol["known"]]
    return errs


def check(records):
    ids = [r.get("id") for r in records.values()]
    failures = {}
    for name, rec in records.items():
        errs = validate(rec, SCHEMA)
        if not errs:
            if rec["id"] != name:
                errs.append(f"id {rec['id']!r} differs from file stem {name!r}")
            if ids.count(rec["id"]) > 1:
                errs.append(f"duplicate id {rec['id']!r}")
            errs += semantics(rec, set(ids))
        if errs:
            failures[name] = errs
    return failures


def selftest(records):
    """Each mutation breaks one rule; every one must be rejected."""
    def m(name, f):
        recs = copy.deepcopy(records)
        f(recs[name])
        return recs
    cases = {
        "missing field": m("square-equals-double", lambda r: r.pop("basis")),
        "unknown class": m("square-equals-double", lambda r: r.update({"class": "easy"})),
        "wrong solution": m("square-equals-double", lambda r: r["solutions"]["known"].append(3)),
        "incomplete list": m("square-equals-double", lambda r: r["solutions"].update({"known": [0]})),
        "solvable marked not-solvable": m("square-equals-double", lambda r: r.update(
            {"class": "not-solvable", "solutions": {"known": [], "complete": True}})),
        "halting given a predicate": m("halting", lambda r: r["condition"].update({"kind": "predicate"})),
        "halting marked complete": m("halting", lambda r: r["solutions"].update({"complete": True})),
        "metaproblem resolved": m("halting-metaproblem", lambda r: r["resolutions"].append(
            {"type": "trial", "description": "x"})),
        "dangling analogy": m("even-natural", lambda r: r["analogies"].append(
            {"to": "nope", "forward": "x", "back": "x"})),
    }
    missed = [k for k, recs in cases.items() if not check(recs)]
    for k in missed:
        print(f"SELFTEST MISSED: {k}")
    print(f"selftest: {len(cases) - len(missed)}/{len(cases)} broken records rejected")
    return not missed


def main():
    records = {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "problems").glob("*.json"))}
    failures = check(records)
    for name, errs in failures.items():
        for e in errs:
            print(f"FAIL {name}: {e}")
    print(f"{len(records) - len(failures)}/{len(records)} records hold")
    ok = not failures
    if "--selftest" in sys.argv[1:]:
        ok = selftest(records) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
