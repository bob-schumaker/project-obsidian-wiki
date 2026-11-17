---
type: pilot-evidence
status: passed
created: 2026-11-17
---

# Feature 17 Source-Citation Authoring Pilot

## Scope

This disposable, synthetic authoring pilot checked the documentation and
optional-template contract. It used no real sources, names, credentials, or
private locators. The temporary repository was removed at completion. The
helper, default scaffold, install behavior, and external services were not
changed or used by the pilot.

## Checks and Results

- Initialized a clean temporary Git repository with `project-wiki init`.
  Initialization succeeded, and none of the three Feature 17 optional
  templates appeared in the generated wiki.
- Authored one synthetic source note with separate URL, local-document, wiki,
  Slack, Jira-alias, and Jira-host entries. The examples included a URL
  fragment, a local-availability caveat, wiki title/section identity, Slack
  workspace/channel/thread/time identity, and a source whose unsafe direct
  locator was omitted.
- Created distinct same-name candidate cards for two synthetic Alex Kim
  identities. A new source-grounded role and affiliation supplied the reason
  to retain them as separate identities; the ambiguity record documents that
  evidence and resolution.
- Checked representative source, entity, and concept pages for explicit
  entity wikilinks and matching `Referencing notes` entries. The source and
  entity references were updated together.
- Ran `project-wiki lint --json` on the disposable wiki after the seeded
  README references were corrected. It exited successfully with no findings.

## Validation

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s skills/project-wiki/tests`
  — passed, 207 tests.
- `PRE_COMMIT_HOME=/tmp/project-wiki-precommit-cache pre-commit run --files ...`
  — Markdown lint passed for the changed files after correcting the seeded
  README references.
- `git diff --check` — passed after the final edits.

## Limits

The pilot is authoring evidence, not a new parser or validator. Citation and
entity-reference completeness remains a human-reviewed authoring
responsibility. It does not establish source authority or verify external
identity.
