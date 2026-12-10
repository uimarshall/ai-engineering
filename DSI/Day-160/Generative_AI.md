# Generative AI: A Beginner's Tutorial

## 1. What is Generative AI?

**Generative AI** is a category of artificial intelligence that _creates new content_ — text, images, audio, code, video — instead of just analyzing or classifying existing data.

Traditional ("discriminative") AI answers questions like: _"Is this email spam?"_ or _"What animal is in this photo?"_

Generative AI answers: _"Write me an email,"_ or _"Draw me a picture of a cat."_

### 1.1 How does it work? (The core idea, simply)

Modern generative AI is mostly built on a architecture called a **Transformer** (introduced in the 2017 paper _"Attention Is All You Need"_). The single key idea is:

> **Predict the next piece of content, then repeat.**

A text model like ChatGPT is trained on billions of sentences. Given the partial sentence _"The capital of France is"_, the model learned from data that the most likely next word is _"Paris"_. During **training**, the model adjusts its internal numbers (parameters — often billions or trillions of them) to get better at this prediction.

During **generation** (called _inference_), you give the model a **prompt**, and it generates one token (word fragment) at a time, feeding each new token back in as input — like autocomplete on steroids.

### 1.2 Key vocabulary

| Term              | Meaning                                                                           |
| ----------------- | --------------------------------------------------------------------------------- |
| **LLM**           | Large Language Model — a text-focused generative model (e.g., GPT-style models)   |
| **Token**         | A small chunk of text (often ~¾ of a word) that the model reads/writes            |
| **Prompt**        | The text you give the model to start generation                                   |
| **Inference**     | Running a trained model to generate output                                        |
| **Fine-tuning**   | Further training a model on specific data to specialize it                        |
| **Temperature**   | A knob controlling randomness: low = predictable, high = creative                 |
| **RAG**           | Retrieval-Augmented Generation — grounding a model in your own documents          |
| **Hallucination** | When a model confidently states something false — always verify important outputs |

### 1.3 Types of generative models

- **Text** — LLMs (conversation, summarization, translation, code)
- **Image** — diffusion models (e.g., Stable Diffusion-style models; "text-to-image")
- **Audio** — text-to-speech, music generation
- **Video** — text-to-video
- **Code** — models specialized for writing/debugging code

---

## 2. Getting Started: Two Practical Routes

### Route A: Call a hosted API (easiest)

You send your prompt over the internet to a model provider (e.g., an OpenAI-compatible API) and get text back. You need an API key.

### Route B: Run an open model locally (private, free after setup)

Libraries like **Ollama** or **Hugging Face Transformers** let you run open-weight models (e.g., Llama, Mistral, Qwen) on your own machine — great for privacy and no per-token cost.

---

## 3. Practical Examples

All Python code is in `generative_ai_examples.py` — each example is fully commented.

### Example 1 — Hello, LLM (API route)

Send a prompt, get a completion. Shows the chat-message format and how **temperature** changes creativity.

### Example 2 — Structured extraction

Ask the model to extract data from messy text as **JSON**. This is one of the most useful real-world patterns: turn unstructured text into structured data your program can use.

### Example 3 — Simple RAG (chat with your own documents)

Retrieval-Augmented Generation in ~40 lines:

1. Split your document into chunks.
2. Convert each chunk to a vector (an _embedding_) that captures its meaning.
3. When the user asks a question, find the most similar chunks (using cosine similarity).
4. Paste those chunks into the prompt and let the model answer using them.

This grounds the model in _your_ data and greatly reduces hallucinations.

### Example 4 — Text embeddings & similarity

See how "king − man + woman ≈ queen" works with real vectors: do arithmetic on meaning.

### Example 5 — A tiny generative model, from scratch

A character-level model trained on any text file with plain numpy. Watch a model _learn to generate_ in 30 lines — the same "predict the next token" idea as ChatGPT, minus the scale.

---

## 4. Tips for Working with Generative AI

1. **Be specific in prompts.** "Explain photosynthesis to a 10-year-old in 3 bullet points" beats "explain photosynthesis."
2. **Use temperature deliberately.** 0 for factual/structured tasks, 0.7–1.0 for brainstorming.
3. **Ask for structured output** (JSON, tables) and validate it — models are much more reliable this way.
4. **Always verify factual outputs.** Models hallucinate; cite sources for anything important.
5. **Give examples (few-shot).** Showing 2–3 input→output examples before your real task dramatically improves results.
6. **Mind your data.** Don't paste secrets, personal data, or confidential code into third-party APIs without checking policy; use local models for sensitive work.
7. **Keep humans in the loop** for anything consequential (medical, legal, financial).

---

## 5. Where to Go Next

- **Prompt engineering** — system prompts, role assignment, chain-of-thought
- **Fine-tuning** — specialize open models on your data (LoRA/QLoRA)
- **Agents & tool use** — models that call search, code, databases
- **Multimodal models** — text + image + audio in one model
- **Evaluation** — how to measure whether outputs are actually good

---

_Generated as a beginner tutorial with runnable Python examples. See `generative_ai_examples.py`._
