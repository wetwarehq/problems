 Welcome to the problem space of Wetware 🦋

A problem is freedom plus a condition, `π = x? P(x)`. This repo holds one JSON record per problem and gives each record a **problem class**, using Ramón Casares's *Problem Theory*.

| Path | What it is |
|---|---|
| [`DEFINITION.md`](DEFINITION.md) | formal definitions of problem, resolution and problem class, and the five reference classes S̄ ⊂ F ⊂ E ⊂ R ⊂ 𝒫 |
| [`schema/problem.schema.json`](schema/problem.schema.json) | JSON Schema for a record |
| [`problems/`](problems) | records, one problem per file, one example for each class |
| [`check.py`](check.py) | checks the records against the schema and the class rules, and runs each predicate up to its bound |

```sh
python3 check.py --selftest   # Python 3.8+, standard library only; CI runs the same
```

To add a problem, write `problems/<id>.json` and give it the smallest class known to contain it, with the `basis` for that class. Then run the checker.

Background: [wetwareorg/research `ramon-casares/`](https://github.com/wetwareorg/research/tree/main/ramon-casares) ([WET-158](https://linear.app/mchu001/issue/WET-158/indexramon-casares)).
