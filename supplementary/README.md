# Supplementary Materials Status

## S1 — Retrieval benchmark

The schema, taxonomy and scoring rubric are final and self-contained. The example files
(`questions_example.json`, the `*_example.json` evaluation manifests) show the record
format with three illustrative items.

**Access.** This public package contains the schema, taxonomy, rubric and three
illustrative items only. The complete 300-item records (source-document identifier, gold
evidence passages, reference answer with key-point list, taxonomy) are available from the
corresponding author on reasonable request for non-commercial research use, under a short
agreement that prohibits redistribution of the handout material. For the twelve restricted
course handouts, only the handout identifier and the derived question are shared; handout
body text is not redistributed.

The 100-item answer-level annotations (faithfulness, unsupported, attributed) are added
only on that subset, under the rubric in `scoring_rubric.md`.

## S2 — LLM fine-tuning sets

The Alpaca schema and the full author-written fine-tuning sets are released in this package.
The files (`teacher_self_cognition.json`, `teacher_style.json`, `persona_roleplay.json`)
carry the complete sets.

**Access.** The complete fine-tuning sets (79 teacher self-cognition, 81 teacher style,
80 persona self-cognition, 199 consecutive persona dialogue turns; 439 items total) are
released in full here. The 199 turns are consecutive turns inside the scenarios and keep
their turn index. The material is original, contains no personal data or third-party
copyrighted text, and was used only for fine-tuning; there is no held-out split.

## What is not in this package

- No learner, enrolled student or third-party participant interaction data were
  collected; the only voice recordings are the two authors' own probe recordings.
- The example manifests carry a small number of illustrative records whose values are
  filled to match the manuscript figures; they are format samples only, not logs from
  which the reported intervals or test statistics can be recomputed. The reported numbers
  must be reproduced from the actual run logs and item-level records, which are available
  from the corresponding author on reasonable request rather than shipped in this package.
- The 40 English papers and 12 handouts are not redistributable; only identifiers and
  derived questions are shared.
- Trained adapter/synthesiser weights are not redistributed here; the base model
  licence constraint is stated in `model_manifest.md`.
