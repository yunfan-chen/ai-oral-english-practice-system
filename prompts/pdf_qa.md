# PDF / course-document Q&A prompt (L2 retrieval grounding)

Purpose:
Generate an answer from the retrieved parent chunks, with a cited passage for each claim,
so the answer can be checked against the source document.

Placeholders:
- `{question}`: the student's question, in its original wording.
- `{context}`: up to three retrieved parent chunks, each tagged with a passage ID,
  e.g. `[P1]`, `[P2]`, `[P3]`.
- `{history}`: optional recent context from the same session.

Constraints:
- Answer in English.
- Base every statement on the chunks in `{context}`. If a statement cannot be tied to a
  chunk, remove it rather than add it.
- After each claim, tag the passage it rests on, e.g. `[P1]`. Do not cite a passage you
  did not use.
- If none of the chunks answers the question, reply that the course material does not
  cover it, and say what the chunks do cover in one sentence. Do not use outside knowledge.
- Keep the answer at the level the handout states; do not add conclusions the chunks do
  not support.

Prompt body:

```text
Question: {question}
Retrieved passages:
{context}
Session history: {history}

Answer the question using only the passages above. Tag each claim with its passage ID.
If the passages do not answer the question, say so plainly. Do not add outside knowledge.
```
