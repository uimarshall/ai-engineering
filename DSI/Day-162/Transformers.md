# Transformers in Generative AI: A Beginner's Tutorial

> **What you will learn:** what generative AI is, why the **Transformer** is the
> engine behind almost all of it, how attention actually works (with math you can
> follow), and how to run real transformer code yourself — from a from-scratch
> attention demo to training a miniature GPT-style model.

---

## 1. What is Generative AI?

**Generative AI** is a category of artificial intelligence that _creates new content_ — text, images, audio, code, video — instead of just analyzing or classifying existing data.

Traditional ("discriminative") AI answers questions like: _"Is this email spam?"_ or _"What animal is in this photo?"_

Generative AI answers: _"Write me an email,"_ or _"Draw me a picture of a cat."_

### 1.1 The core idea, simply

Modern generative AI is mostly built on an architecture called the **Transformer** (introduced in the 2017 paper _"Attention Is All You Need"_). The single key idea is:

> **Predict the next piece of content, then repeat.**

A text model like ChatGPT is trained on billions of sentences. Given the partial sentence _"The capital of France is"_, the model learned from data that the most likely next _token_ is _"Paris"_. During **training**, the model adjusts its internal numbers (parameters — often billions of them) to get better at this prediction.

During **generation** (called _inference_), you give the model a **prompt**, and it generates one token at a time, feeding each new token back in as input — like autocomplete on steroids.

### 1.2 Key vocabulary

| Term              | Meaning                                                                           |
| ----------------- | --------------------------------------------------------------------------------- |
| **Transformer**   | The neural-network architecture (based on _attention_) powering modern GenAI      |
| **LLM**           | Large Language Model — a text-focused generative model (e.g., GPT-style models)   |
| **Token**         | A small chunk of text (often ~¾ of a word) that the model reads/writes            |
| **Embedding**     | A list of numbers (vector) representing a token or word's meaning                 |
| **Attention**     | The mechanism that lets tokens "look at" and weigh other tokens                   |
| **Prompt**        | The text you give the model to start generation                                   |
| **Inference**     | Running a trained model to generate output                                        |
| **Fine-tuning**   | Further training a model on specific data to specialize it                        |
| **Temperature**   | A knob controlling randomness: low = predictable, high = creative                 |
| **RAG**           | Retrieval-Augmented Generation — grounding a model in your own documents          |
| **Hallucination** | When a model confidently states something false — always verify important outputs |

---

## 2. The Transformer: The Engine of Generative AI

Before 2017, sequence models (translation, text generation) used **RNNs/LSTMs**, which read text one word at a time, left to right, carrying a single "memory" forward. That design was slow to train and forgot long-range context.

The Transformer (Vaswani et al., 2017, _"Attention Is All You Need"_) replaced recurrence with **attention**, and its decoder-only descendants (GPT, Llama, Qwen, etc.) became the large language models behind today's generative AI.

### 2.1 Tokens and embeddings: how text becomes numbers

A neural network cannot read text — it only processes numbers. So the first step is tokenization:

```javascript
"The cat sat"  -->  ["The", " cat", " sat"]  -->  [872, 3412, 8871]
```

Each token ID is then converted into an **embedding**: a list of a few hundred to a few thousand numbers that the model learns to interpret as that token's "meaning coordinates." Tokens with similar meanings end up with similar embeddings.

### 2.2 Self-attention: the key idea

> **Attention lets every token look at every other token in the sentence and decide which ones matter for understanding it.**

Consider: _"The animal didn't cross the street because it was too tired."_ What does _"it"_ refer to? You resolve it by paying attention to the other words. Self-attention gives the model the same ability, mathematically.

Each token produces three vectors:

- **Query (Q)** — "what am I looking for?"
- **Key (K)** — "what do I contain / what can I offer?"
- **Value (V)** — "what information do I carry?"

The attention score between token A and token B is the dot product **Q_A · K_B** (roughly: how well what A is looking for matches what B offers). Scores are scaled, turned into percentages with **softmax**, and used to mix the Value vectors:

```javascript
Attention(Q, K, V) = softmax( QKᵀ / √d_k ) · V
```

That single formula is the heart of the Transformer. `√d_k` scaling keeps the numbers in a stable range.

**Multi-head attention** simply runs several of these in parallel (different "lenses": grammar, meaning, position, etc.) and concatenates the results.

### 2.3 Positional encoding

Attention itself has no notion of word order — it sees a bag of tokens. So the model adds **positional encodings** (a fixed or learned pattern per position) to the embeddings, telling it where each token sits in the sequence.

### 2.4 The full block, stacked

One Transformer block contains:

1. **Multi-head self-attention** (tokens exchange information)
2. **LayerNorm + residual connection** (training stability)
3. **Feed-forward network** (per-token thinking: a small MLP applied to each position)
4. **LayerNorm + residual connection**

Stack this block 12–96+ times and you have a modern LLM. Decoder-only models (GPT family) also use **causal masking**: during training, each token may only attend to earlier tokens, never future ones — matching how text is actually generated.

### 2.5 Training vs. inference

- **Training:** show the model trillions of tokens from text; for every position, ask it to predict the next token; measure the error (**cross-entropy loss**) and nudge all parameters to reduce it. Repeat for weeks on thousands of GPUs. This is why training frontier models costs millions of dollars — and why _using_ a pretrained model is nearly free.
- **Inference (generation):** feed the prompt, get a probability distribution over the vocabulary for the next token, sample one token (see §2.6), append it, and repeat — one token at a time. This loop is why generation is slower than reading.

### 2.6 Sampling knobs: temperature, top-k, top-p

At each step, the model outputs a probability for every possible next token. How we pick changes the output's character:

- **Greedy / temperature → 0:** always pick the most likely token. Deterministic, factual — but can be repetitive.
- **Temperature:** divides the log-probabilities before softmax. Low (~0.2–0.7) = focused; high (>1) = flattens the distribution, more randomness and creativity.
- **Top-k:** only sample from the k most likely tokens.
- **Top-p (nucleus):** sample from the smallest set of tokens whose probabilities sum to p (e.g., 0.9).

Rule of thumb: **extraction/summarization → temperature 0**; **brainstorming/creative writing → 0.7–1.0**.

---

## 3. Getting Started: Two Practical Routes

### Route A: Call a hosted API (easiest)

You send your prompt over the internet to a model provider (e.g., an OpenAI-compatible API) and get text back. You need an API key.

### Route B: Run an open model locally (private, free after setup)

Libraries like **Ollama** or **Hugging Face Transformers** let you run open-weight models (e.g., Llama, Mistral, Qwen) on your own machine — great for privacy and no per-token cost.

---

## 4. Practical Examples

All Python code is in `generative_ai_examples.py` — each example is fully commented line by line. Dependencies: `numpy` (examples 3–6), `openai` (examples 1–2), `transformers` + `torch` (example 7), `torch` (example 8).

### Example 1 — Hello, Generative AI (API route)

Send a prompt, get a completion. Shows the chat-message format and how **temperature** changes creativity.

### Example 2 — Structured extraction

Ask the model to extract data from messy text as **JSON** — one of the most useful real-world patterns: unstructured text in, structured data out.

### Example 3 — Mini-RAG (chat with your own documents)

Retrieval-Augmented Generation in ~40 lines:

1. Split your document into chunks.
2. Convert each chunk to a vector (an _embedding_) that captures its meaning.
3. When the user asks a question, find the most similar chunks (cosine similarity).
4. Paste those chunks into the prompt so the model answers from _your_ data.

### Example 4 — Word arithmetic with embeddings

See how "king − man + woman ≈ queen" works: arithmetic on meaning with real vectors.

### Example 5 — A tiny generative model, from scratch

A character-level model trained on a text snippet with plain numpy — the same "predict the next token" idea as ChatGPT, minus the scale.

### Example 6 — Self-attention from scratch ⭐

The centerpiece tying this tutorial together: implement **Q, K, V, scaled dot-product attention** in ~40 lines of numpy on a real sentence, and print the attention weights so you can _see_ which words attend to which. Run it — it needs no API key and no downloads.

### Example 7 — Generate with a real pretrained transformer (Hugging Face)

Load `gpt2` (small, free, downloads automatically) and generate text with different temperature / top-p settings. This is the same inference loop described in §2.5–2.6, using a library instead of hand-written code.

### Example 8 — Train a miniature GPT-style transformer (PyTorch)

A compact but genuine decoder-only transformer (embedding → positional encoding → multi-head causal attention → feed-forward → head) trained for a few hundred steps on a tiny corpus to predict the next character. Watch loss fall and generated text improve — the exact training recipe of §2.5, scaled down to run on a laptop in seconds.

---

## 5. Tips for Working with Generative AI

1. **Be specific in prompts.** "Explain photosynthesis to a 10-year-old in 3 bullet points" beats "explain photosynthesis."
2. **Use temperature deliberately.** 0 for factual/structured tasks, 0.7–1.0 for brainstorming.
3. **Ask for structured output** (JSON, tables) and validate it — models are much more reliable this way.
4. **Always verify factual outputs.** Models hallucinate; check anything important.
5. **Give examples (few-shot).** Showing 2–3 input→output examples before your real task dramatically improves results.
6. **Mind your data.** Don't paste secrets or confidential code into third-party APIs without checking policy; use local models for sensitive work.
7. **Keep humans in the loop** for anything consequential (medical, legal, financial).

---

## 6. Where to Go Next

- **Attention in depth** — read _"Attention Is All You Need"_ and Jay Alammar's _"The Illustrated Transformer"_
- **Prompt engineering** — system prompts, role assignment, chain-of-thought
- **Fine-tuning** — specialize open models on your data (LoRA/QLoRA)
- **Agents & tool use** — models that call search, code, databases
- **Multimodal models** — text + image + audio in one architecture (vision transformers, diffusion)
- **Evaluation** — how to measure whether outputs are actually good

---

## 7. Quick Reference

| Concept              | One-line summary                                                            |
| -------------------- | --------------------------------------------------------------------------- |
| Tokenization         | Text → small chunks (tokens) → integer IDs                                  |
| Embedding            | Integer ID → learned vector of meaning                                      |
| Self-attention       | Tokens exchange information via Q·K matching, weighted mixing of V          |
| Causal mask          | Each token may only see earlier tokens (decoder models)                     |
| Multi-head attention | Several attention "lenses" run in parallel                                  |
| Feed-forward         | Per-token MLP that processes the mixed information                          |
| Training             | Minimize next-token prediction error (cross-entropy) over huge text corpora |
| Inference            | Repeatedly sample the next token and append it                              |
| Temperature / top-p  | Control randomness vs. focus during sampling                                |

---

_Generated as a beginner tutorial on Transformers in Generative AI with runnable, fully commented Python examples. See `generative_ai_examples.py`._
