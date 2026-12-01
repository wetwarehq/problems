# Problem and problem class

Formal definitions for the records in [`problems/`](problems). They follow Ramón Casares, *Problem Theory* (PT, [doi:10.6084/m9.figshare.4956353](https://doi.org/10.6084/m9.figshare.4956353), v1 2017-05-01). They also follow the corrections he lists on the [PT page](https://www.ramoncasares.com/papers/PT.html), which he made after *Gödel Incompleteness and Turing Completeness* (GT, [doi:10.6084/m9.figshare.25434994](https://doi.org/10.6084/m9.figshare.25434994)). Section numbers (§) refer to PT. Background and the full corpus index: [wetwareorg/research `ramon-casares/`](https://github.com/wetwareorg/research/tree/main/ramon-casares).

## 1. Problem

A problem is **freedom plus a condition** (PT §2).

```text
π = x? P(x)          x ∈ S  the freedom (the candidate set),  P : S → B  the condition      (§3.1.4)
Σπ = { s ∈ S | P(s) }   the solutions of π
π solvable   ⇔  Σπ ≠ ∅                                                                    (§3.2.14)
π expressible ⇔  P is effectively calculable (a total, decidable predicate)                 (§3.1.6)
```

Two problems are equal when they have the same solutions (§3.2.8). A problem is the set "by intension" and Σπ is the same set "by extension" (PT page).

**Predicate vs condition.** PT used the two words as synonyms. After GT, Casares separates them: "program halting is a condition that cannot be expressed as a predicate" (PT page). In this repo a **predicate** is a condition that can be computed in finite time for every candidate, i.e. a checker. Every problem has a condition, but only expressible problems have a predicate.

## 2. Resolution

```text
ℜ : π ↦ ℜ(π) ⊆ S, effectively calculable;   ℜ valid for π  ⇔  ℜ(π) = Σπ                 (§3.5.1)
π resolvable  ⇔  some valid ℜ exists  ⇔  Σπ is recursively enumerable                        (§3.5.4, §4.4.4)
type(ℜ) ∈ { routine, trial, analogy, meta-trial, meta-analogy }                               (§3.3–§3.6)
Mπ = ℜ? [ ℜ(π) = Σπ ]  the metaproblem;   Mπ solvable  ⇔  π resolvable                        (§3.5.12)
```

- **routine**: the solutions are already known, Rπ = Σπ (§3.3.1).
- **trial**: test candidates of S against P one by one (§3.3.2).
- **analogy**: translate π into another problem, resolve that, and translate the solutions back, A ∘ T ∘ Tₐ (§3.4.12).
- **meta-trial / meta-analogy**: resolve the metaproblem Mπ by trial or by analogy, then apply the resolution found.

## 3. Problem class

PT names classes of problems but does not define the term "problem class". This repo defines it:

> A **problem class** is a set of problems 𝒞 ⊆ 𝒫, given by a property of ⟨S, P⟩ that is stated in the class's definition.

An individual problem is one condition over one candidate set. A class is a set of problems. Facts about a class (for example "every member is resolvable") are not facts about any one solution.

### 3.1 Reference classes

These are PT's five places of the problem space (§4.5.11–§4.5.13, with the Church–Turing thesis assumed, which PT marks with *):

```text
S̄  ⊂  F  ⊂  E  ⊂  R  ⊂  𝒫
S̄  not solvable      Σπ = ∅
F  finite            |Σπ| < ℵ₀
E  expressible       Σπ recursive (P decidable)
R  resolvable        Σπ recursively enumerable
𝒫  all problems
```

Each inclusion is proper. The five places S̄, F∖S̄, E∖F, R∖E and 𝒫∖R partition 𝒫, and none of them is empty (§4.5.13). E ⊂ R is Post's recursive ⊂ r.e. (§4.4.8), so some problems can be resolved but not checked. The halting problem is the standard example: it is solvable and resolvable but not expressible (§4.5.6).

Every record's `class` field gives exactly one of these places, the smallest one known to contain the problem:

| `class` | place | the record must have |
|---|---|---|
| `not-solvable` | S̄ | a predicate; `solutions.known = []`, `complete = true` |
| `finite` | F∖S̄ | a predicate; the full non-empty solution list, `complete = true` |
| `expressible` | E∖F | a predicate; a sample of solutions, `complete = false` |
| `resolvable` | R∖E | a condition with no predicate; at least one valid resolution |
| `unresolvable` | 𝒫∖R | a condition with no predicate; no resolution |

Further classes (for example polynomial-time Eᵖ ⊆ E and Rᵖ ⊆ R, §4.5.15) can be added. Each must be defined as a subset of one of these places.

## 4. Record

A problem record is one JSON file `problems/<id>.json`, checked against [`schema/problem.schema.json`](schema/problem.schema.json) by [`check.py`](check.py).

| Field | Meaning |
|---|---|
| `id`, `title` | file stem and a human title |
| `freedom` | S: the candidate set and its **encoding**. GT puts the data encoding inside Turing completeness, so a problem over "programs" must say how programs are written |
| `condition` | P. `kind: predicate` when it is decidable, with an optional `python` lambda that `check.py` runs. Otherwise `kind: condition`, with a `stop` test and budget for any resolution that searches it |
| `class` | the place from §3.1, plus the `basis` (a proof or citation) for it |
| `solutions` | `known` solutions and whether the list is `complete` |
| `resolutions` | known resolutions. Each has a `type` from §2 and, when it is code, the `revision` (commit: 40-hex SHA-1 or 64-hex SHA-256, as this repo uses) of the code and checker it used |
| `analogies` | problems this one reduces to, giving the forward map Tₐ and the back map A |
| `sources` | citations |

`check.py` can test a predicate only on a finite prefix `bound` of S. A bounded check cannot certify membership in `not-solvable` or `finite` (that needs the `basis` proof), but it can refute it.
