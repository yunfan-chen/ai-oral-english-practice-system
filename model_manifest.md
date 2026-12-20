# Model and Runtime Manifest

Record of the components and versions used in the reported offline evaluation.
Update the commit/version hash when any component is re-run.

## 1. Hardware and software

| Item | Value |
|---|---|
| GPU | NVIDIA RTX 3090, 24 GB VRAM |
| RAM | 64 GB |
| Server OS | Ubuntu 20.04 |
| Serving language | Python 3.8 |
| Deep learning framework | PyTorch 2.0 |
| Web service | FastAPI, WebSocket full-duplex channel |
| Front-end | Native HTML/CSS/JavaScript; AudioWorkletProcessor, chunk size 4096 |

## 2. Speech recognition (ASR)

| Component | Model / runtime | Notes |
|---|---|---|
| Base model | OpenAI Whisper-large-v3 | Radford et al., 2023 |
| Baseline A | Whisper-large-v3 (PyTorch, unadapted) | served without adaptation |
| Baseline B | Whisper-large-v3-turbo | OpenAI, 2024 |
| Baseline C | Distil-Whisper-large-v3 | Ganesh et al., 2024 |
| Serving runtime | faster-whisper engine on CTranslate2 | SYSTRAN 2024; OpenNMT CTranslate2 2024 |
| Fine-tuning | LoRA adapter, rank r=8, alpha=16, target modules q_proj / v_proj | 3 epochs, learning rate 1e-4 |
| LoRA data | LJSpeech clips 1–11,000 (read English speech) | held-out set clips 11,001–13,100 (2,100 clips) |
| VAD | voice activity threshold 0.5 | 3 consecutive frames below threshold close the turn |

## 3. Role-conditioned language model (LLM)

| Component | Model | Notes |
|---|---|---|
| Base LLM | ChatGLM3-6B-32k | LoRA fine-tuned through LLaMA-Factory |
| Fine-tuning data | Alpaca-format sets, 439 items total | 79 teacher self-cognition, 81 teacher style, 80 persona self-cognition, 199 persona dialogue turns |
| Split | No train/validation/test split | the material was used entirely for fine-tuning; no evaluation in this paper uses these items |

## 4. Retrieval (RAG)

| Component | Model | Notes |
|---|---|---|
| Embedding | BGE-M3 | Chen et al., 2024; multi-lingual, multi-granularity |
| Late-interaction baseline | ColBERTv2 | Santhanam et al., 2022 |
| Re-ranking | BERT cross-encoder reranker | Nogueira and Cho, 2019; on top of ColBERTv2 recall |
| Chunking | 512-token parent chunks; 128 / 256 / 512-token children | parent chunk ID recorded for mapping back |
| Query expansion | semantic decomposition into sub-questions | reciprocal rank fusion across views |
| Retrieved context | top 3 passages | passed to the generator |

## 5. Speech synthesis (TTS)

| Component | Model | Notes |
|---|---|---|
| Proposed | Fine-tuned GPT-SoVITS | 100 LJSpeech clips from indices 1–11,000; disjoint from the 2,100-clip held-out set |
| Comparison A | VITS2 | Kim et al., 2023 |
| Comparison B | Bark | Suno AI, 2023, multilingual generative TTS |
| Comparison C | GPT-SoVITS (unadapted) | RVC-Boss, 2024 |
| UTMOS | T05 / voicemos challenge 2024 predictor | Baba et al., 2024; predicted naturalness, not a human rating |

## 6. Datasets

| Dataset | Role | Redistribution |
|---|---|---|
| LJSpeech (Ito & Johnson, 2017) | ASR fine-tuning and held-out evaluation; 100 clips for TTS fine-tuning | public, https://keithito.com/LJ-Speech-Dataset/ |
| 40 English papers + 12 course handouts | retrieval benchmark source documents | full handout text not redistributable; identifier and derived question only |
| 300 benchmark questions | retrieval and answer evaluation | complete item-level records available from the corresponding author on reasonable request; schema, rubric and worked examples in S1 |

## 7. Evaluation agreement reported in the paper

- Answer accuracy: binary judgment per question; two authors scored independently
  against the reference key-point list; disagreements resolved by discussion to a
  single label; no third adjudicator.
- Agreement statistic reported in the manuscript: κ = 0.81 on the full 300 items
  before adjudication; a 100-item blinded re-scoring is reported separately with its
  own agreement and adjudicated result.
- The answers were presented in random order with the system condition removed; the
  scorers are the authors, so this is not treated as full blinding.
