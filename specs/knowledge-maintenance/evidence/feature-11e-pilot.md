# Feature 11E Disposable Pilot

Date: 2026-08-30

## Scope

The pilot used a temporary Git repository at
`/private/tmp/feature-11e-pilot.E3HrJc`. `init` created the normal wiki
scaffold. The optional flow fragment was then copied manually to
`synthesis/process-flow.md`; the referenced source note was copied to
`sources/example-note.md`. No package code copied the optional asset.

## Commands and results

All commands were run from the temporary repository:

```text
python3 .../obsidian_wiki.py init --quiet                         exit 0
python3 .../obsidian_wiki.py lint --quiet                         exit 0
python3 .../obsidian_wiki.py lint --json                          exit 0
python3 .../obsidian_wiki.py query --json 'process flow evidence'  exit 0
```

The JSON lint report contained three expected warnings for the manually added
pages (missing index entry and orphan-page findings); it contained no errors.
The query command returned a support packet and did not append to `log.md`.

## Hash evidence

Before and after each read-only helper command, the SHA-256 manifest of every
non-`.git` file was captured. The whole-wiki manifest hash was identical:

```text
before  3de42691f937572ecd18df681d1abc8776768107696b080a3ec4abe9994265fa
after   3de42691f937572ecd18df681d1abc8776768107696b080a3ec4abe9994265fa
```

The page, `index.md`, and `log.md` hashes were unchanged:

```text
synthesis/process-flow.md  097d87fb6ca46c1ecad55869584f26ea8d22990d22b11ad5496b7f5aac644b54
index.md                   27f2fc1ef73189ac22361d107566cf98dc06a75d74f56c7d57e75ec7a8990d14
log.md                     a6ed06d5ba14b90368af41526c83f3364027e7bcd02616976cc014f5c3651d23
receipts                   none present
```

The flow page retained the authored direct, inference, hypothesis, and
unresolved examples byte-for-byte. No model, network, parser, inference, or
automatic authorship path was used.

## Disposition

Pilot passed the Feature 11E no-mutation and static-authoring gates. The
expected orphan/index warnings are a fixture limitation, not a flow-feature
failure.
