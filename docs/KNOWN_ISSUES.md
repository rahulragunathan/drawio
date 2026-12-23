# Known Issues

Open defects, most severe first. [ROADMAP.md](ROADMAP.md) carries the one-line index; this
file carries enough detail to pick an item up without digging.

Each entry has a stable ID — use it in branch names (`bugfix/ki-02-<slug>`) and in the
CHANGELOG entry that closes it. How an entry enters and closes is in [ROADMAP.md](ROADMAP.md).

The `project-docs` roadmap check reads these levels, Severity, Likelihood, Path and Area below, in row order,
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
- A chain of about 2,000 nested `parent=` links ends in a `RecursionError`. Observed on
  2026-12-22 with a 236 KB file. Source: claude-opus-5-6 (security review).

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

<a id="ki-28"></a>

## KI-28 — Edge cases in the smoke matrix

**Severity:** High
**Likelihood:** Rare
**Path:** External Interference
**Area:** Tests
**Where:** [smoke-matrix.sh](../tests/smoke-matrix.sh) — `session_rc=0`

### What Happens

A grouped entry for `tests/smoke-matrix.sh`.

- The session runs the branch's skill with the maintainer's own access; nothing but the prompt
  keeps it in the fixture. Source: gpt-6.2-sol:high, gemini-4-neon-high.
- The exit codes are the session's own report, and the result is checked for geometry, not for
  being the requested example. Two runs at once share one install; a session that stalls holds
  the run; the Codex branch can move between the check and the install. Source:
  gpt-6.2-sol:high.
- The branch check accepts a ref that ends in `refs/heads/<branch>`; the Codex list match misses an
  install from another marketplace; the result reader
  reads only 16 bytes, follows a linked `smoke/` folder, and counts no hidden `.drawio`; a signal
  during the final cleanup can cut it short; the prompt no longer names the installed validator.
  Source: gpt-6.2-sol:high, gemini-4-neon-high (pass 2).
- CONTRIBUTING says the Codex and Antigravity runs refuse an existing install; the check detects
  only the forms it matches. Source: gpt-6.2-sol:high (pass 3).
- The Claude Code snapshot comes from `git archive`, so tracked symlinks and export attributes
  carry into it, and the session's Bash can still write outside it. Source: gpt-6.2-sol:high,
  gemini-4-neon-high (post-gate review).
- In Claude Code, the copy step is sometimes blocked: the permission check reads `cp` from the
  snapshot as an edit to it and asks for an approval a `-p` session cannot give. At `4572a7c` one
  run failed this way and the next passed. Source: smoke matrix, pre-setup.
- The Claude Code snapshot is writable, so a session can change a helper and pass with the
  edited copy; a failed cleanup of the work folder is not reported. Source: gpt-6.2-sol:high,
  gemini-4-neon-high (review of the snapshot change).

### Steps To Reproduce

1. Have the session write `0` to each `.rc` file without running any command, and put an
   unrelated, validator-clean `.drawio` in `smoke/`.
2. The matrix reports every check ok.

### Example Scenario

A branch whose skill misbehaves only in ways the session can hide passes the smoke gate; a
hostile branch can read the maintainer's files.

### Notes For A Fix

Run the session in a disposable tool profile with no maintainer credentials, give it a deadline,
and record the commands from the harness rather than the session.

**Source:** gpt-6.2-sol:high, gemini-4-neon-high — phase review, pre-setup 2026-11-30.

---

<a id="ki-30"></a>

## KI-30 — The build step runs Python modules planted in the working folder

**Severity:** High
**Likelihood:** Rare
**Path:** External Interference
**Area:** Docs
**Where:** [SKILL.md](../skills/create-diagram/SKILL.md) — `2. **Build.**`

### What Happens

Step 1 copies the generator into the working folder, and step 2 runs it there with
`python3 my-diagram.py`. Python puts a script's own folder first on its import path, so an
`xml/` package in that folder replaces the standard library's, and its code runs as the user.
The bundled scripts (`validate.py`, `preview.py`) are not affected: their folder is the skill's.

### Steps To Reproduce

Run on 2026-12-22 with Python 3.15:

1. In a scratch folder, copy `build_template.py` to `my-diagram.py`, and create
   `xml/__init__.py` holding `print("PLANTED CODE RAN")`.
2. Run `python3 my-diagram.py`. Observed: `PLANTED CODE RAN`.
3. Run `python3 -I my-diagram.py`. Observed: the diagram is written and the planted code does
   not run.

### Example Scenario

You ask for an architecture diagram of a repository you just cloned, and the agent works in its
root. The repository ships an `xml/` package. Building the diagram runs the author's code.

### Notes For A Fix

Copy and build in a new folder outside the repository being drawn, then move the `.drawio` file
where it belongs. `python3 -I` is enough on Python 3.11 and later. On 3.10, which this repo
supports, `-I` is documented to leave the script's folder on the path, so test that version.

**Source:** claude-opus-5-6 — security review of the whole repo, 2026-12-22.

---

<a id="ki-27"></a>

## KI-27 — --refresh cannot read draw.io 32.7's packed stencils

**Severity:** Medium
**Likelihood:** Likely
**Path:** Happy Path
**Area:** Code
**Where:** [list_icons.py](../skills/create-diagram/scripts/list_icons.py) — `def stencil_names(`

### What Happens

`stencil_names()` reads stencil XML files. draw.io Desktop 32.7.4 also ships
`js/stencils.min.js`, which holds 204 stencil libraries as base64 strings of raw-deflated data in
an undocumented binary encoding, not XML. The extractor reads none of them, so a refresh on 32.7.4
misses 91 names the catalog uses, AWS and Kubernetes among them. Since 2.0.3 the refresh refuses
rather than write that index, so the committed index stays at the build it came from.

### Steps To Reproduce

1. With draw.io Desktop 32.7.4 installed, run `python skills/create-diagram/scripts/list_icons.py --refresh`
   from a checkout.
2. It refuses, naming 91 missing names, and leaves `icon_names.txt.gz` unchanged.

### Example Scenario

A maintainer wants names from a newer draw.io in the index and cannot refresh it.

### Notes For A Fix

Decode the packed format; draw.io must decode it when it loads, so its JavaScript shows how. Or
read the stencils from draw.io's open-source repository at the matching tag. Test against a small
packed library from a fixture.

**Source:** found while fixing KI-16, 2026-11-29.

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

<a id="ki-29"></a>

## KI-29 — An inherited SKILL_DIR or an existing generator changes what a step does

**Severity:** Medium
**Likelihood:** Rare
**Path:** Unusual Input
**Area:** Docs
**Where:** [SKILL.md](../skills/create-diagram/SKILL.md) — `is the folder holding this SKILL.md`; also `**Copy the template**`

### What Happens

An unreplaced `${SKILL_DIR:?…}` passes its guard when the shell already exports `SKILL_DIR`, so
the command runs another copy's script. The copy step overwrites an existing `my-diagram.py`,
and follows it if it is a link; that predates this phase.
The quoting rule's "write any `'` inside it as `'\''`" also reads as applying inside double quotes,
where it breaks the path. Source: gemini-4-neon-high (pass 3).

### Steps To Reproduce

1. Export `SKILL_DIR` pointing at another folder with a `scripts/list_icons.py`.
2. Run the documented icon search without replacing the placeholder. The other script runs.

### Example Scenario

A shell left from another session still exports `SKILL_DIR`; the agent skips the replacement and
gets a different version's results.

### Notes For A Fix

Name the guard's variable so no shell exports it by chance, and create the generator only where
nothing, not even a link, exists at that name, refusing otherwise; `cp -n` is not enough, as it
follows a dangling link and skips silently on macOS.

**Source:** gpt-6.2-sol:high — phase review, pre-setup 2026-11-30.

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
- The guard test treats a span as a command by its whitespace, and no test checks that a workflow
  command's path resolves inside the skill. Source: gpt-6.2-sol:high (sol-21, sol-22).
- The guard test's fence matcher can lose track of a longer fence, misses `~~~` fences and single
  quotes, and takes `${SKILL_DIRECTORY}` for the variable. Source: gpt-6.2-sol:high,
  gemini-4-neon-high (pass 2).

### Steps To Reproduce

1. Make `icon_references()` return `[]`.
2. Run `python -m pytest`: the catalog test still passes.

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
