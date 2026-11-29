# Known Issues

Open defects, most severe first. [ROADMAP.md](ROADMAP.md) carries the one-line index; this
file carries enough detail to pick an item up without digging.

Each entry has a stable ID — use it in branch names (`bugfix/ki-02-<slug>`) and in the
CHANGELOG entry that closes it. How an entry enters and closes is in [ROADMAP.md](ROADMAP.md).

`roadmap.py check` reads these levels, Severity, Likelihood, Path and Area below, in row order,
from the template bundled with `project-docs`. In a project's own copy the tables are for
reading: editing them changes nothing. Severity and Likelihood are required, and ROADMAP mirrors
them. Path and Area are optional for now; check validates them when present, and ROADMAP does not
mirror them.

**Steps To Reproduce** say how to make the defect happen, from a clean start. **Example
Scenario** says why it matters, in the project's own terms.

## Severity

| Level | Means |
| ------- | ------- |
| **Critical** | Loses or corrupts data, or sends wrong information to real recipients. |
| **High** | Silently produces a wrong result, or reports success without doing the work. |
| **Medium** | Wrong under conditions the operator can notice or work around. |
| **Low** | Cosmetic, or wrong in a field nothing consumes. |

**Severity is the consequence if it fires, and nothing about how often.**

## Likelihood

| Level | Means |
| ------- | ------- |
| **Almost Always** | Anyone following the documented workflow hits it. |
| **Likely** | Hit whenever a common condition holds — a second machine, an overlapping run, a particular option. |
| **Rare** | Needs an unusual trigger, or only bites in combination with another failure. |

**Judge the harm, not the code path.** A wrong value computed on every run is `Rare` when it only
misleads after something else has already failed, and **a defect that is always present but
harmful only in combination is `Rare`**. Conversely, if a documented step is what triggers it,
that is `Almost Always` for everyone who follows the step, however unusual it looks from outside.

**Rate both, because one number cannot carry both.** `Rare · Critical` and `Almost Always · Low`
are opposite kinds of work — the first is a landmine, the second is friction — and a single
rating hides which you are looking at. Both still get fixed.

## Path

| Level | Means |
| ------- | ------- |
| **Happy Path** | The documented workflow, run normally, with ordinary inputs. |
| **Unusual Input** | Odd but legal data: strange names, exotic formats, a rarely used option. |
| **External Interference** | Another process or user writing the same files, a crash or kill mid-run, a hostile local writer, a filesystem quirk. |

## Area

| Level | Means |
| ------- | ------- |
| **Code** | The defect is in code that runs. |
| **Docs** | The defect is in prose: a skill, a README, a comment. |
| **Tests** | The defect is in a test or its fixture. |

**Path is what kind of use reaches the defect; Area is what kind of file holds it.** A README step
that breaks the workflow is `Docs` on the `Happy Path`.

**A grouped entry** holds deferred findings that do not get an entry of their own (see
`external-review`, "Filing deferred known issues") and that share one unit and one kind of
defect. Its title names both (`Edge cases in install-link.sh`). It is rated by its most severe
member, and its **Where** cites the unit. Each section lists the members, one bullet or step
each, and each member keeps its own Source. When a member is fixed, remove it from the list;
close the entry when none is left.

---

<a id="ki-14"></a>

## KI-14 — Catalog keys do not become working icon arguments

**Severity:** High
**Likelihood:** Almost Always
**Path:** Happy Path
**Area:** Code
**Where:** [icons.md](../skills/create-diagram/references/icons.md) — `**Swap the first hyphen for a colon.**`

### What Happens

The catalog keys rows as `family-name`, and SKILL.md and `icons.md` say to swap the first
hyphen for a colon before passing the key to `icon_box()` or `icon_node()`. For many rows the
result is not the name the helper needs: `azure-aks` becomes `azure:aks`, which the helper
turns into `image=img/lib/azure2/aks`, while the row's file is
`compute/Kubernetes_Services.svg`; `aws-api-gateway` becomes `resIcon=mxgraph.aws4.api-gateway`,
while the row says `api_gateway`. `--search` prints the catalog key, not the callable name.
This was KI-01, found again by both reviewers.

### Steps To Reproduce

1. Run `list_icons.py --search aks` and swap the hyphen, as the docs say.
2. Build a diagram with `icon_box(..., icon="azure:aks")` and render it.
3. The icon is blank, and `UNKNOWN_ICON` warns.

### Example Scenario

An agent following the skill picks five Azure icons from the catalog, and two of them render
as empty boxes.

### Notes For A Fix

Make the helpers accept the catalog key as written, or make `--search` print the exact
argument, and test every catalog row through the helper and the validator. Then drop the
"swap the hyphen" text from SKILL.md and `icons.md`.

**Source:** gemini-4-neon-high (neon-c2-1, neon-c2-7), gpt-6.2-sol:high (sol-23) — repo review, roadmap reset 2026-11-29.

---

<a id="ki-15"></a>

## KI-15 — AWS and Kubernetes icons draw a white glyph with no fill by default

**Severity:** High
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [build_template.py](../skills/create-diagram/assets/build_template.py) — `strokeColor=#ffffff;{paint}`

### What Happens

For a wrapper family, `icon_style()` draws the glyph in white and adds a fill only when given
one:

```python
paint = f"fillColor={fill};" if fill else ""
if wrapper:
    return (
        f"{common}{label}strokeColor=#ffffff;{paint}"
```

`icon_node()` passes no fill, and `icons.md`'s own first example omits it, so the glyph is
white on draw.io's default white fill.

### Steps To Reproduce

1. Build `icon_node(40, 80, "Order Handler", icon="aws:lambda")` from `icons.md`'s example.
2. Render it: the tile is a blank white square.

### Example Scenario

A diagram's AWS icons look blank in the light render, and the validator reports nothing, since
the name is real.

### Notes For A Fix

Default the fill to the family's brand colour when none is given, or require `icon_fill` for a
wrapper family. Test the style string for each wrapper family with no fill passed.

**Source:** gemini-4-neon-high (neon-c2-2) — repo review, roadmap reset 2026-11-29.

---

<a id="ki-16"></a>

## KI-16 — --refresh on the current Desktop would drop 91 stencil names

**Severity:** High
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [list_icons.py](../skills/create-diagram/scripts/list_icons.py) — `if "--refresh" in argv:`

### What Happens

`--refresh` rebuilds `icon_names.txt.gz` from the stencil files inside draw.io Desktop. Build
32.7.4 packs many stencils into `js/stencils.min.js`, which the extractor does not read, so a
refresh against it writes an index missing 91 names, all `mxgraph` stencils such as the
`k8s-*` set. `--verify` already shows it: on this Mac it reports 91 unresolved names.

### Steps To Reproduce

1. With draw.io Desktop 32.7.4 installed, run `.venv/bin/python
   skills/create-diagram/scripts/list_icons.py --verify`.
2. It reports 91 unresolved names. `--refresh` would write the index without them.

### Example Scenario

The next maintainer refresh ships an index without the Kubernetes icons, and every diagram that
uses one gets an `UNKNOWN_ICON` warning for a name that renders fine.

### Notes For A Fix

Read the packed `js/stencils.min.js` as well, and refuse to write an index that drops names
`--verify` would report, so a refresh can never shrink the catalog silently. This was ENH-05.

**Source:** gpt-6.2-sol:high (sol-1) — repo review, roadmap reset 2026-11-29.

---

<a id="ki-17"></a>

## KI-17 — The validator can report clean on a file it did not fully read

**Severity:** High
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [validate.py](../skills/create-diagram/scripts/validate.py) — `def parse_drawio(`

### What Happens

A grouped entry: how a `.drawio` file is read.

- A compressed diagram, and XML that is not a diagram, parse to no cells and report zero
  violations. Source: gpt-6.2-sol:high (sol-2), gemini-4-neon-high (neon-c3-2). This was KI-02.
- A multi-page file merges its pages, so cell IDs collide and one page's shapes are checked
  against another's. Source: gpt-6.2-sol:high (sol-3), gemini-4-neon-high (neon-c3-3). This was
  KI-03.
- Cells wrapped in `<object>` or `<UserObject>`, grouped edges and relative vertices lose
  their coordinates or labels. Source: gpt-6.2-sol:high (sol-6), gemini-4-neon-high
  (neon-c3-9). This was KI-05 and KI-06.
- Malformed numbers or attributes crash the whole batch. Source: gpt-6.2-sol:high (sol-11),
  gemini-4-neon-high (neon-c3-8).

### Steps To Reproduce

1. Save any diagram from Desktop with compression on.
2. Run `validate.py` on it: "0 violations".

### Example Scenario

Desktop saves uncompressed by default and the skill writes one page, so this needs a file made
another way. When it happens, a broken diagram passes.

### Notes For A Fix

Decompress `<diagram>` content, refuse a file with no cells, and read pages apart.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-18"></a>

## KI-18 — Validator geometry differs from draw.io in edge cases

**Severity:** High
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [validate.py](../skills/create-diagram/scripts/validate.py) — `def edge_polyline(`

### What Happens

A grouped entry: shapes and routes the validator models differently from draw.io.

- Stub squaring can bend the wrong way, so the checks inspect a route draw.io does not draw.
  Source: gpt-6.2-sol:high (sol-4), gemini-4-neon-high (neon-c3-4). This was KI-04.
- An icon parented to a group is taken for decoration and skipped by the crossing check.
  Source: gpt-6.2-sol:high (sol-7), gemini-4-neon-high (neon-c3-1).
- The caption obstacle includes empty space beside the glyph, a false positive. Source:
  gpt-6.2-sol:high (sol-8), gemini-4-neon-high (neon-c3-5).
- A short container's title band is not clipped, and the title-band check can miss a real
  crossing. Source: gpt-6.2-sol:high (sol-9), gemini-4-neon-high (neon-c3-15). This was KI-07.

### Steps To Reproduce

1. Make an edge whose two anchors are misaligned on the same axis, with no waypoints.
2. draw.io draws a Z-bend; the validator checks an L-bend.

### Example Scenario

The skill always emits waypoints and parents icons to layer 1, so its own diagrams avoid these.
A diagram edited by hand can trip them.

### Notes For A Fix

Each member needs its own test against a render; KI-21 is the related label-position issue.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-19"></a>

## KI-19 — Maintainer tools can report success without doing the work

**Severity:** High
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [render_png.py](../skills/create-diagram/scripts/render_png.py) — `Wrote {out_path}`

### What Happens

A grouped entry: `render_png.py`, `tools/render_examples.py`, `preview.py` and `list_icons.py`.

- `render_png.py` reports "Wrote" whenever the CLI exits 0, without checking that a PNG
  appeared, and a filename starting with `-` reaches the CLI as an option. Source:
  gpt-6.2-sol:high (sol-13, sol-14), gemini-4-neon-high (neon-c2-4, neon-c2-8, neon-c2-12).
- `render_examples.py` passes when a generator writes no `.drawio`, leaves stale PNGs behind,
  hides export errors, and lets two examples overwrite one output. Source: gpt-6.2-sol:high
  (sol-27, sol-28), gemini-4-neon-high (neon-c4-1 to neon-c4-4, neon-c4-6).
- Outputs can follow a planted symlink. Source: gpt-6.2-sol:high (sol-15).
- `preview.py` crashes on compressed files and draws some styles differently from draw.io.
  Source: gpt-6.2-sol:high (sol-29, sol-30), gemini-4-neon-high (neon-c2-5, neon-c2-10).
- `list_icons.py` trusts archive sizes and member types, treats unknown flags as a search, and
  its refresh guard trusts any `.git`. Source: gpt-6.2-sol:high (sol-19, sol-20, sol-21,
  sol-24), gemini-4-neon-high (neon-c2-6, neon-c2-9, neon-c2-11). This was KI-12.

### Steps To Reproduce

1. Make a generator in `examples/` that writes nothing.
2. Run `tools/render_examples.py`: it reports success for the batch.

### Example Scenario

A renamed example stops producing output, and the sign-off review looks at last phase's PNGs.

### Notes For A Fix

Check each output exists and is newer than its input; fail a generator that writes nothing.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-20"></a>

## KI-20 — Several Azure catalog rows show a different product

**Severity:** Medium
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [icons.md](../skills/create-diagram/references/icons.md) — `databases/Azure_Database_MySQL_Server.svg`

### What Happens

Every path resolves, so the validator is satisfied, but some rows point at another service's
SVG: SQL Database at `Azure_Database_MySQL_Server.svg`, App Service at App Service
Certificates, Virtual Network at VNet gateways, and Container Apps and Application Gateway at
one shared file. The right SVGs ship with draw.io: `SQL_Database.svg`, `App_Services.svg`,
`Virtual_Networks.svg`, `Application_Gateways.svg`.

### Steps To Reproduce

1. Build `icon_box(..., icon="azure:databases/Azure_Database_MySQL_Server.svg")` from the
   "Azure SQL Database" row.
2. Render it: the MySQL logo appears.

### Example Scenario

An Azure diagram labels a box "SQL Database" under a MySQL icon, which a reviewer reads as a
mistake in the architecture.

### Notes For A Fix

Correct the rows in `icons.md`, then regenerate whatever reads the table, and add a test that
pins these rows to their files.

**Source:** gemini-4-neon-high (neon-c2-3), gpt-6.2-sol:high (sol-25) — repo review, roadmap reset 2026-11-29.

---

<a id="ki-21"></a>

## KI-21 — Label checks test the midpoint of the longest segment, not draw.io's label spot

**Severity:** Medium
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [validate.py](../skills/create-diagram/scripts/validate.py) — `def edge_label_center(`

### What Happens

`edge_label_center()` places an edge label at the midpoint of the route's longest segment.
draw.io places it halfway along the whole route, and applies the label's own `mxGeometry`
offset, so on L- and Z-routes `LABEL_OVERLAP`, `LABEL_BOX_OVERLAP` and the endpoint checks
test the wrong spot. `SHORT_LABELLED_EDGE` also compares a horizontal text width with a
vertical edge's length. The code calls this an approximation; SKILL.md's check table does not.
This was KI-08, found again.

### Steps To Reproduce

1. Make a labelled L-route whose long leg is far from its midpoint, and put a box where draw.io
   draws the label.
2. Validate: no warning. Render: the label sits on the box.

### Example Scenario

A label covers an unrelated box in the render while the validator reports clean.

### Notes For A Fix

Compute the arc-length midpoint and apply the stored offset, or narrow the claim in SKILL.md
to what the code does. Either needs a test against a real render.

**Source:** gpt-6.2-sol:high (sol-5, sol-10), gemini-4-neon-high (neon-c3-10, neon-c3-12) — repo review, roadmap reset 2026-11-29.

---

<a id="ki-22"></a>

## KI-22 — Icon reference checks miss some broken names

**Severity:** Medium
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [validate.py](../skills/create-diagram/scripts/validate.py) — `out.append(("remote", image))`

### What Happens

A grouped entry: `UNKNOWN_ICON`.

- Image names are matched without regard to case, so a path draw.io cannot load passes on a
  case-sensitive server. Source: gpt-6.2-sol:high (sol-22), gemini-4-neon-high (neon-c3-7).
  This was KI-09.
- A broken `data:` SVG passes, and the remote check can be bypassed by case or scheme.
  Source: gpt-6.2-sol:high (sol-16), gemini-4-neon-high (neon-c3-6, neon-c3-13).

### Steps To Reproduce

1. Use `image=img/lib/azure2/compute/function_apps.svg` (lower case).
2. Validate: no warning.

### Example Scenario

A hand-typed path renders on Desktop for macOS and breaks on a case-sensitive web host.

### Notes For A Fix

Match case exactly and suggest the right case; decode a `data:` URI and check it parses.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-23"></a>

## KI-23 — Helper text and style values are not escaped

**Severity:** Medium
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [build_template.py](../skills/create-diagram/assets/build_template.py) — `def sub(text, size=11):`

### What Happens

`sub()`, `desc()` and the style builders insert text and values as given, so a `<` or `&` in a
label, or a `;` in a style value, breaks the label or the style. Output encoding follows the
locale. Source: gpt-6.2-sol:high (sol-17), gemini-4-neon-high (neon-c1-8, neon-c2-13,
neon-c2-14).

### Steps To Reproduce

1. Build `box(..., sub("p < 0.05"))` and render it.
2. The label is cut off at the `<`.

### Example Scenario

A box describing a threshold loses half its text.

### Notes For A Fix

Escape text in the helpers that build HTML labels, reject `;` in style values, and write with
`encoding="utf-8"`.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-24"></a>

## KI-24 — Gaps in the drawio test suite

**Severity:** Low
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Tests
**Where:** [test_validate.py](../tests/test_validate.py) — `def test_every_catalog_icon_passes_the_validator`

### What Happens

A grouped entry: tests that pass with their behaviour removed, and gaps.

- `test_every_catalog_icon_passes_the_validator` passes if `icon_references()` returns nothing.
  Source: gemini-4-neon-high (neon-c4-8).
- Several validator tests never run `validate()` or the CLI exit code, and two light-dark and
  font-size tests pass with the parsing reverted. Source: gemini-4-neon-high (neon-c3-16,
  neon-c4-9 to neon-c4-13).
- Integration tests miss their artifact and have side effects on the machine; plugin and
  refresh tests miss regressions. Source: gpt-6.2-sol:high (sol-39, sol-40),
  gemini-4-neon-high (neon-c3-18). This was KI-13.

### Steps To Reproduce

1. Make `icon_references()` return `[]`.
2. Run `.venv/bin/python -m pytest`: the catalog test still passes.

### Example Scenario

A regression that turns off `UNKNOWN_ICON` ships with a green suite.

### Notes For A Fix

Assert on a non-empty result and on the exact violation each test names.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-25"></a>

## KI-25 — The worked examples break the conventions they teach

**Severity:** Low
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [build_three_tier_web.py](../skills/create-diagram/examples/build_three_tier_web.py) — `# CDN as future state — grey/dashed shape.`

### What Happens

`build_three_tier_web.py` breaks its own future-state arrow colour and label conventions, and
the examples contradict other rules SKILL.md states, so an agent copying an example copies the
exception too. Source: gpt-6.2-sol:high (sol-38), gemini-4-neon-high (neon-c2-16).

### Steps To Reproduce

1. Read the future-state arrows in `build_three_tier_web.py` against the "Locked conventions"
   in SKILL.md.

### Example Scenario

A new diagram copies the example's arrow and inherits the inconsistency.

### Notes For A Fix

Fix the examples and regenerate `renders/`; both example tests must stay clean.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.

---

<a id="ki-26"></a>

## KI-26 — Label text is measured wrongly for some markup

**Severity:** Low
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Code
**Where:** [validate.py](../skills/create-diagram/scripts/validate.py) — `def normalise_label(`

### What Happens

`normalise_label()` mishandles tags with attributes, `<br />`, other HTML entities and
tag-only labels, so the width estimate is wrong for them; the same logic is duplicated
elsewhere. Source: gpt-6.2-sol:high (sol-31), gemini-4-neon-high (neon-c3-11). This was KI-10.

### Steps To Reproduce

1. Label an edge `A<br />B`.
2. The estimated width counts the tag's text.

### Example Scenario

A two-line label is measured as one long line, and a label check fires on space that is free.

### Notes For A Fix

Parse with `html.parser` once, in one place, and test the four break spellings.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — repo review, roadmap reset 2026-11-29.
