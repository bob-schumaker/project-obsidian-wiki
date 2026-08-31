# Flow Synthesis Authoring Guidance

Use the optional `meta/flow-synthesis.md` fragment only on a synthesis page.
It is a human authoring convention. The package does not parse, validate,
insert, reorder, infer, or generate flow content.

For each non-empty claim block, use one `Evidence`, one `Basis`, and one
`Description` line. Set `Evidence` to exactly one of:

- `direct` — the cited source explicitly states the claim.
- `inference` — the claim is derived by interpreting cited evidence.
- `hypothesis` — the claim is proposed but not established by the evidence.

Use ordinary wikilinks in `Basis`; direct claims should link to at least one
note under `sources/`. `Basis: none identified` is permitted only for a
hypothesis. Basis identifies support and is not an assertion of truth. Inline
citation syntax and machine validation are out of scope.

Number step headings as `#### 1. Step name`, `#### 2. Step name`, and so on for
readability. Omit inapplicable sections. Put missing evidence in `Unresolved
steps`; never turn an inferred or proposed step into a completed step.
