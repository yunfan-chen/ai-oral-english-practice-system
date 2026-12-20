# Query decomposition prompt

Purpose:
Break a compound question into several simpler sub-questions or search angles so each
can be matched in the vector store or sent to the search tool.

Placeholders:
- `{question}`: the original question.
- `{history}`: recent session turns.

Rules:
- Keep each sub-question self-contained: it must be understandable without the original
  wording.
- Produce between one and three sub-questions; one is enough if the original is simple.
- Each sub-question on its own line, numbered or plain; no prose introduction.
- Do not answer the question here. Decomposition only.

Prompt body:

```text
History: {history}
Question: {question}

Break this question into one to three simpler sub-questions that each match a passage
in the course material. Put one sub-question per line.
```

Parsed output:
- The tool agent reads each non-empty line, strips numbering, and keeps lines that pass
  the regular-expression check for a complete English clause. Duplicates are removed.
