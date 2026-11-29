# ROADMAP

<!-- Vocabulary: use "Done" (never "Implemented"). Status terms: Done | In Progress | Planned | Blocked. -->

**What's next.** This file holds only work that has not happened yet, at index level. It does
not describe what shipped or how the code works today.

| Looking for | Read |
| ------------- | ------ |
| Detail on an open bug | [KNOWN_ISSUES.md](KNOWN_ISSUES.md) |
| Detail on a candidate enhancement | [ENHANCEMENTS.md](ENHANCEMENTS.md) |
| Detail on an open question | [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) |
| What already shipped | [CHANGELOG.md](../CHANGELOG.md) |
| How the code works now | [README.md](../README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [AGENTS.md](../AGENTS.md) |
| Ideas considered and dropped | "Decisions taken and not taken" in [AGENTS.md](../AGENTS.md) |

The tables below are **pointers, not summaries** — ID, title, rating, link. Nothing is
described twice.

An item's whole life is a move: it enters here and its supporting file together, and on
completion is deleted from both, with the record written into the CHANGELOG release being
prepared, or `[Unreleased]` where none is. An
item dropped rather than built moves to "Decisions taken and not taken". IDs are never
reused. Nothing here looks backward — completed phases are CHANGELOG releases.

**Last Updated**: 2026-11-29 (roadmap reset after a fresh review)

## Status

The plugin loads from the claude.ai account and is in real use. Next are four fixes to the
icon path, KI-14, KI-15, KI-16 and KI-20, each in its own PR. The rest is grouped edge cases in
the validator and the maintainer tools.

## Known Issues

Most severe first, and within a severity the most likely first. Both scales and full detail in [KNOWN_ISSUES.md](KNOWN_ISSUES.md).

| ID | Issue | Likelihood | Severity |
| ---- | ------- | ---------- | ---------- |
| [KI-14](KNOWN_ISSUES.md#ki-14) | Catalog keys do not become working icon arguments | Almost Always | High |
| [KI-15](KNOWN_ISSUES.md#ki-15) | AWS and Kubernetes icons draw a white glyph with no fill by default | Likely | High |
| [KI-16](KNOWN_ISSUES.md#ki-16) | --refresh on the current Desktop would drop 91 stencil names | Likely | High |
| [KI-17](KNOWN_ISSUES.md#ki-17) | The validator can report clean on a file it did not fully read | Rare | High |
| [KI-18](KNOWN_ISSUES.md#ki-18) | Validator geometry differs from draw.io in edge cases | Rare | High |
| [KI-19](KNOWN_ISSUES.md#ki-19) | Maintainer tools can report success without doing the work | Rare | High |
| [KI-20](KNOWN_ISSUES.md#ki-20) | Several Azure catalog rows show a different product | Likely | Medium |
| [KI-21](KNOWN_ISSUES.md#ki-21) | Label checks test the midpoint of the longest segment, not draw.io's label spot | Likely | Medium |
| [KI-22](KNOWN_ISSUES.md#ki-22) | Icon reference checks miss some broken names | Rare | Medium |
| [KI-23](KNOWN_ISSUES.md#ki-23) | Helper text and style values are not escaped | Rare | Medium |
| [KI-24](KNOWN_ISSUES.md#ki-24) | Gaps in the drawio test suite | Likely | Low |
| [KI-25](KNOWN_ISSUES.md#ki-25) | The worked examples break the conventions they teach | Likely | Low |
| [KI-26](KNOWN_ISSUES.md#ki-26) | Label text is measured wrongly for some markup | Rare | Low |

## Enhancements

Highest priority first. Priority definitions and full detail in [ENHANCEMENTS.md](ENHANCEMENTS.md).

| ID | Enhancement | Priority | Effort |
| ---- | ------------- | ---------- | -------- |

## Open Questions

Decisions first, then verification gaps, then accepted risks. Kind definitions and the
reasoning behind each in [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md).

| ID | Question | Kind |
| ---- | ---------- | ------ |
