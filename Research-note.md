# Version-aware replay of one ONS GDP revision
**Research note v0.1 | Nicholas Templeman, CSOAI Ltd | [ORCID](https://orcid.org/0009-0001-3869-1068) | 22 December 2026**

Computational preparation included AI assistance. The note describes a limited historical example, not a peer-reviewed publication.

## Question
Can an offline reader reconstruct the displayed changes in one ONS processing correction even if the original and corrected editions arrive in reverse order? We test the version-binding and comparison of the published measurements, not the underlying economic measurement pipeline.

## Materials and method
Take two preserved ONS bulletin renderings for *GDP first quarterly estimate, UK: January to March 2026*, Table 3. Extract the five displayed quarter rows and four displayed metrics per edition. The original is at the publisher's historical previous/v1 route; the corrected reading was captured from the publisher's mutable canonical route at the recorded date. Exact public source and extract digests are in source-pins.json. Table values represent three million-pound fields and one displayed percentage; differences of printed percentages are percentage-point differences. No rates were recalculated from rounded figures. The same 14 May printed release date does not distinguish the two editions. Exact extract digest selects edition before deterministic decimal arithmetic. The separately observed expected result is outside the output path.

## Result
20 compared cells: 11 changed, 9 unchanged. Gross operating surplus including and excluding alignment changes in each quarter; one reported growth figure changes (Q1 2025: –0.3% to –0.4%). In Q1 2026 the published gross surplus decreases from £169,205m to £169,181m, with published alignment £138m unchanged and displayed excluding-alignment growth 1.1% unchanged. ONS says the correction did not affect total GDP. Outputs are identical under either arrival order. One-byte input change, duplicate edition and missing edition fail on a clean run without generating output.

## What an outside checker can establish
An account-free recipient can regenerate one CSV from the frozen numerical extracts and report the measured runtime, result hash and first difference if any. This demonstrates a reproducible comparison of one publicly sourced correction. Twenty cells in one event are not twenty independent corrections. The exercise does not attest source authenticity, select a current GDP series, evaluate MEOK, judge the UK economy or validate other release versions. Nothing here constitutes independent reproduction until an external checker actually executes and reports. This is an author-side public research draft. No third-party invitation or CODECHECK request has been made.
