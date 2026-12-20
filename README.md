# Reproducibility Package

Companion code, prompts, configurations, evaluation scripts and supplementary-material
templates for the manuscript:

> *An AI-Based Oral English Practice System with Four Human–AI Feedback Loops and an
> Instructor-Facing Decision Rule for Engineering Courses*

## 1. Package layout

```
release_package/
├── README.md
├── requirements.txt
├── model_manifest.md            # model / runtime versions actually used
├── configs/
│   ├── asr_config.yaml         # ASR LoRA, VAD, runtime settings
│   ├── rag_config.yaml         # chunking, embedding, retrieval, rerank settings
│   ├── tts_config.yaml         # TTS fine-tuning and synthesis settings
│   └── probe_config.yaml       # non-native probe recording settings
├── prompts/
│   ├── teacher_dialogue.md      # role-conditioned teacher reply prompt
│   ├── roleplay.md              # persona role-play prompt
│   ├── pdf_qa.md                # retrieval-grounded document Q&A prompt
│   ├── search_judgment.md       # decide whether web search is needed
│   └── decomposition.md         # query decomposition prompt
├── scripts/
│   ├── stats.py                 # Wilson / bootstrap / McNemar / Cohen's h
│   ├── eval_asr.py              # ASR WER, delay and paired comparison
│   ├── eval_tts.py              # TTS UTMOS, round-trip WER, delay
│   ├── eval_rag.py              # Recall@3, Precision@3, F1, answer accuracy
│   └── eval_termprobe.py         # term-level round-trip accuracy
├── supplementary/
    ├── S1/                      # retrieval benchmark schema, rubric, worked examples (full item records on request)
    └── S2/                      # LLM fine-tuning sets, full author-written 439 items in Alpaca format
```

## 2. What this package does and does not contain

The scripts and configurations implement the **component-level offline evaluation**
reported in the paper: ASR word error rate and delay, TTS predicted naturalness and
round-trip WER, RAG retrieval and answer accuracy, and the term-level round-trip test.

The package does **not** include:

- The 40 English papers and 12 course handouts, which are not redistributable. For the
  benchmark those items are identified by handout identifier only (see S1 schema).
- The complete 300-item benchmark records (gold evidence passages, reference answers) are
  available from the corresponding author on reasonable request for non-commercial research
  use, under a short agreement that prohibits redistribution of the handout material; this
  public package ships the S1 schema, rubric and worked examples only. The author-written
  fine-tuning sets (439 items) are released in full in S2.
- Real student interaction logs. No data from enrolled students were collected in the study.
- Trained model weights. The fine-tuned LoRA adapter and synthesiser weights are not
  redistributed here; see `model_manifest.md` and the manuscript Data Availability Statement.

## 3. Environment

- OS: Ubuntu 20.04 (training/eval server); Windows front-end development.
- Python 3.8 on the serving environment; the evaluation scripts in `scripts/` only
  require Python 3.10+ with `numpy` and `pyyaml`.
- Hardware: one NVIDIA RTX 3090 (24 GB), 64 GB RAM.
- Install the light evaluation dependencies:

```bash
pip install -r requirements.txt
```

Heavy model dependencies (PyTorch, Transformers, faster-whisper, FlagEmbedding,
OpenAI Whisper, GPT-SoVits) are listed in `requirements.txt` with comments and are
only needed if you run the inference components themselves.

## 4. Implementing the evaluation procedure

All evaluation scripts read JSON/CSV manifests placed in `supplementary/S1` or
`supplementary/S2`. Replace the example records with the actual benchmark items
before running the tables in the manuscript. The scripts implement the evaluation
procedure; the example manifests are format samples only: their values are illustrative
and must not be treated as logs from which the reported intervals or tests are recomputed.

```bash
# ASR: WER and delay per configuration, paired bootstrap vs baseline
python scripts/eval_asr.py --manifest supplementary/S1/asr_manifest.json

# TTS: UTMOS, round-trip WER, delay
python scripts/eval_tts.py --manifest supplementary/S1/tts_manifest.json

# RAG: Recall@3 / Precision@3 / F1 / answer accuracy, McNemar and Cohen's h
python scripts/eval_rag.py --benchmark supplementary/S1/questions_example.json \
    --frameworks supplementary/S1/rag_flat_example.json supplementary/S1/rag_proposed_example.json

# Term probe: term-level round-trip accuracy by type
python scripts/eval_termprobe.py --manifest supplementary/S1/termprobe_example.json
```

Outputs print 95% intervals: Wilson intervals for item-level proportions and paired
bootstrap intervals (2,000 resamples) for differences, matching the manuscript.

## 5. Supplementary materials

- **S1 — Retrieval benchmark.** `questions_schema.json` defines the record fields;
  `questions_example.json` shows the format with three illustrative items, each carrying
  the gold evidence passages and the reference answer with its key-point list;
  `taxonomy.csv` lists the item categories; `scoring_rubric.md` defines the binary
  answer-accuracy judgment, annotator procedure and agreement statistic reported in the
  paper. The `*_example.json` evaluation manifests show the record format the scripts
  read.
- **S2 — LLM fine-tuning sets.** `alpaca_schema.json` defines the instruction/input/
  output record; the `teacher_self_cognition.json`, `teacher_style.json` and
  `persona_roleplay.json` files carry the full author-written sets released in this package.
  Counts match Appendix A: 79 teacher self-cognition, 81 teacher style, 80 persona
  self-cognition, 199 persona dialogue turns (439 items total).

## 6. Provenance and limits

- The evaluation is offline and component-level. The manuscript does not report
  learning gains, feedback validity, instructor adoption, or instructional adaptation;
  L3 and L4 loops are implemented and instrumented but were not evaluated in a course.
- Answer-level faithfulness, unsupported-claim rate and source attribution in the
  manuscript were annotated by the authors under the rubric in S1, not by independent
  raters.
- If you re-run any component, record the exact model commit/version in
  `model_manifest.md` and keep the segment-level logs the statistics are computed from.
