# Search-judgment prompt

Purpose:
Decide, before retrieval or search, whether the student's question needs a web search
on top of the course material. The decision is binary and is parsed by the tool agent.

Placeholders:
- `{question}`: the student's transcribed turn.
- `{history}`: recent turns from the session.

Rules:
- Return `TRUE` only when the question asks for information that may be current,
  version-specific, or outside the course handouts (e.g. a recent standard number, a
  product specification, a current event).
- Return `FALSE` when the question is about course material, grammar, vocabulary, or a
  concept that the handouts or retrieved passages can answer.
- Return one word only: `TRUE` or `FALSE`, with no explanation.

Prompt body:

```text
History: {history}
Question: {question}

Does this question require a web search in addition to course material? Reply with TRUE
or FALSE only.
```

Parsed output:
- The tool agent reads the trimmed reply and matches it against `TRUE` / `FALSE`; any
  other value is treated as `FALSE` and logged as an unparsed judgment.
