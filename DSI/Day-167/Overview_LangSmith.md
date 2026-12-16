# LangSmith — A Worked Example (Beginner)

> Companion code: `langsmith_worked_example.py`
>
> LangSmith is an **observability and evaluation platform for LLM applications**.
> Think of it as "Datadog / New Relic, but for your LLM chain": it records every
> step (retrieve → prompt → LLM → output), lets you score answers, build golden
> datasets, and evaluate changes before you ship them.

---

## 1. What Problem Does LangSmith Solve?

When you build an LLM app (chatbot, RAG, summarizer, agent), you quickly hit
questions like:

| Question                                               | Why it is hard without LangSmith                                                          |
| ------------------------------------------------------ | ----------------------------------------------------------------------------------------- |
| "Why did my app give _that_ answer?"                   | You only see the final text, not the retrieved docs, the prompt, or the LLM's raw output. |
| "Did my new prompt make things better or worse?"       | You have no side-by-side comparison of old vs new outputs on the same inputs.             |
| "Is answer #42 correct?"                               | No place to log a thumbs-up / correctness score tied to that exact run.                   |
| "Before I deploy this change, will it break anything?" | No dataset of golden examples to test against.                                            |

LangSmith answers all of these by **tracing**, **feedback logging**, **datasets**, and **evaluation**.

---

## 2. Core Concepts (Beginner-Friendly)

| Concept        | Plain-English meaning                                                                                                 |
| -------------- | --------------------------------------------------------------------------------------------------------------------- |
| **Project**    | A folder/bucket that groups related traces (e.g., "customer-support-bot").                                            |
| **Trace**      | One end-to-end user request, from start to finish.                                                                    |
| **Run**        | One step inside a trace (e.g., "retrieve documents", "call LLM"). Each run logs input, output, latency, tokens, cost. |
| **Feedback**   | A score or label you attach to a run (thumbs-up, correctness, helpfulness).                                           |
| **Dataset**    | A collection of (input, expected output) examples — your "golden tests".                                              |
| **Evaluator**  | A function that scores a run's output against an example (exact match, LLM-as-judge, etc.).                           |
| **Experiment** | Running your chain over a dataset and comparing results across versions.                                              |

```
User question
      │
      ▼
┌─────────────┐  trace (one request)
│ retrieve    ├─ run 1  (input: question, output: docs)
│ build prompt├─ run 2  (input: docs+question, output: prompt)
│ call LLM    ├─ run 3  (input: prompt, output: answer, tokens, cost)
└─────────────┘
      │
      ▼
   answer + feedback (correct / incorrect)
```

---

## 3. The Worked Example

We will build a tiny **question-answering chain**:

1. **Retrieve** relevant documents from a small knowledge base.
2. **Build a prompt** from the documents + question.
3. **Generate** an answer (using a mock LLM so no external API key is needed).

We then:

- Trace every step with LangSmith.
- Log feedback (correct / refusal-ok).
- Build a dataset of golden examples.
- Run an exact-match evaluator.

### 3.1 The chain (simplified)

```
question  ──▶ retrieve  ──▶ context
                      │
                      ▼
              build_prompt  ──▶ prompt
                      │
                      ▼
              generate (LLM)  ──▶ answer
```

---

## 4. The Code (Line-by-Line)

Below is the companion script `langsmith_worked_example.py`. It runs in two
modes:

- **REAL mode** — if `LANGSMITH_API_KEY` is set, it sends traces/feedback/evals to LangSmith cloud.
- **SIM mode** — if no key, it simulates traces/runs/feedback locally so the lesson still works anywhere.

```python
# 0. Imports ---------------------------------------------------------------
import os, json, uuid
from datetime import datetime, timezone

try:
    from langsmith import Client, traceable   # real LangSmith SDK
    HAS_LANGSMITH = True
except Exception:
    Client = None
    traceable = None
    HAS_LANGSMITH = False
# We import inside try/except so the script runs even if langsmith is not
# installed or you do not have an API key yet.

# 1. Configuration ---------------------------------------------------------
PROJECT_NAME = os.environ.get("LANGSMITH_PROJECT", "langsmith-worked-example")
API_KEY      = os.environ.get("LANGSMITH_API_KEY")
USE_REAL     = HAS_LANGSMITH and bool(API_KEY)

# 2. Mock LLM --------------------------------------------------------------
MOCK_KNOWLEDGE = {
    "capital of france": "Paris",
    "capital of germany": "Berlin",
    "capital of japan": "Tokyo",
    "largest planet": "Jupiter",
    "smallest planet": "Mercury",
}

def mock_llm(prompt: str) -> str:
    """Pretend to be an LLM. We read the question line out of the prompt so
    the retrieved context cannot trick us into returning the wrong answer."""
    question = ""
    for line in prompt.splitlines():
        if line.strip().lower().startswith("question:"):
            question = line.strip().split(":", 1)[1].strip().lower()
            break
    target = question if question else prompt.lower()
    for key, answer in MOCK_KNOWLEDGE.items():
        if key in target:
            return answer
    return "I am not sure about that."

# 3. Chain steps -----------------------------------------------------------
DOCUMENTS = [
    "The capital of France is Paris.",
    "The capital of Germany is Berlin.",
    "The capital of Japan is Tokyo.",
    "Jupiter is the largest planet in our solar system.",
    "Mercury is the smallest planet in our solar system.",
]

def retrieve(question, k=3):
    """Keyword-based retriever: return docs sharing words with the question."""
    words = set(question.lower().split())
    scored = []
    for doc in DOCUMENTS:
        doc_words = set(doc.lower().split())
        overlap = len(words & doc_words)
        if overlap > 0:
            scored.append((overlap, doc))
    scored.sort(reverse=True, key=lambda x: x[0])
    return [doc for _, doc in scored[:k]] or DOCUMENTS[:1]

def build_prompt(question, context):
    context_text = "\n".join(f"- {c}" for c in context)
    return f"""Answer the question using ONLY the context below.
Context:
{context_text}

Question: {question}
Answer:"""

def generate(prompt):
    return mock_llm(prompt)

# 4. Wrap steps with LangSmith tracing -------------------------------------
# @traceable records each call as a "run" inside a LangSmith trace (input,
# output, latency). If langsmith is not available we fall back to plain
# functions that print what would have been recorded.
if traceable is not None:
    @traceable(name="retrieve_step", project_name=PROJECT_NAME)
    def traced_retrieve(question, k=3):
        return retrieve(question, k)

    @traceable(name="build_prompt_step", project_name=PROJECT_NAME)
    def traced_build_prompt(question, context):
        return build_prompt(question, context)

    @traceable(name="generate_step", project_name=PROJECT_NAME)
    def traced_generate(prompt):
        return generate(prompt)

    @traceable(name="qa_chain", project_name=PROJECT_NAME)
    def run_chain(question):
        context = traced_retrieve(question)
        prompt = traced_build_prompt(question, context)
        return traced_generate(prompt)
else:
    def traced_retrieve(question, k=3):
        print(f"   [SIM trace] retrieve(question={question!r}, k={k})")
        return retrieve(question, k)

    def traced_build_prompt(question, context):
        print(f"   [SIM trace] build_prompt(...)")
        return build_prompt(question, context)

    def traced_generate(prompt):
        print(f"   [SIM trace] generate(...)")
        return generate(prompt)

    def run_chain(question):
        print(f"[SIM trace] qa_chain(question={question!r})")
        context = traced_retrieve(question)
        prompt = traced_build_prompt(question, context)
        return traced_generate(prompt)

# 5. LangSmith client (REAL mode only) ------------------------------------
client = None
if USE_REAL:
    client = Client(api_key=API_KEY)
    try:
        client.create_project(project_name=PROJECT_NAME)
    except Exception:
        pass  # project may already exist
    print(f"LangSmith client initialized for project '{PROJECT_NAME}'.")
else:
    print("No API key -> local simulation mode.")

# 6. Run the chain on several questions ------------------------------------
QUESTIONS = [
    "What is the capital of France?",
    "Which is the largest planet?",
    "Tell me about the capital of Japan.",
    "What is the smallest planet?",
    "Who is the president of the USA?",   # not in knowledge base
]

results = []
for q in QUESTIONS:
    answer = run_chain(q)
    results.append({"question": q, "answer": answer, "context": retrieve(q)})
    print(f"Q: {q}\nA: {answer}\n")

# 7. Log feedback ----------------------------------------------------------
FEEDBACK = [
    ("What is the capital of France?", "Paris", "correct"),
    ("Which is the largest planet?", "Jupiter", "correct"),
    ("Tell me about the capital of Japan.", "Tokyo", "correct"),
    ("What is the smallest planet?", "Mercury", "correct"),
    ("Who is the president of the USA?", "I am not sure about that.", "refusal_ok"),
]

for question, expected, label in FEEDBACK:
    actual = next((r["answer"] for r in results if r["question"] == question), "")
    is_correct = actual.strip().lower() == expected.strip().lower()
    if USE_REAL and client is not None:
        runs = list(client.list_runs(project_name=PROJECT_NAME, limit=5))
        if runs:
            # client.create_feedback(run_id=runs[0].id, key="correctness", score=float(is_correct))
            print(f"[REAL] would log feedback '{label}' for run {runs[0].id}")
    else:
        print(f"[SIM] feedback: {question!r} | label={label} | match={is_correct} | "
              f"actual={actual!r} | expected={expected!r}")

# 8. Dataset + evaluator ---------------------------------------------------
DATASET_NAME = "capital-and-planet-qa"
EVAL_EXAMPLES = [
    {"question": "What is the capital of France?", "expected": "Paris"},
    {"question": "Which is the largest planet?", "expected": "Jupiter"},
    {"question": "Tell me about the capital of Japan.", "expected": "Tokyo"},
    {"question": "What is the smallest planet?", "expected": "Mercury"},
]

def exact_match_evaluator(run_outputs, example) -> dict:
    """Score 1.0 if model output equals expected answer, else 0.0."""
    actual = str(run_outputs.get("output", "")).strip().lower()
    expected = str(example.get("expected", "")).strip().lower()
    score = 1.0 if actual == expected else 0.0
    return {"score": score, "comment": "exact_match" if score else "mismatch"}

scores = []
for ex in EVAL_EXAMPLES:
    answer = run_chain(ex["question"])
    result = exact_match_evaluator({"output": answer}, ex)
    scores.append(result["score"])
    print(f"Q: {ex['question']}  expected={ex['expected']!r}  "
          f"actual={answer!r}  score={result['score']} ({result['comment']})")

avg_score = sum(scores) / len(scores) if scores else 0.0
print(f"\nAverage exact-match score: {avg_score:.2f} ({sum(scores)}/{len(scores)})")
```

### What the script prints (SIM mode)

```
=================================================================
LANGSMITH WORKED EXAMPLE
=================================================================
LangSmith installed : True
API key present     : False
Mode                : SIM (local simulation)
...
-----------------------------------------------------------------
RUNNING THE CHAIN ...
-----------------------------------------------------------------
Q: What is the capital of France?
A: Paris
Q: Which is the largest planet?
A: Jupiter
...
-----------------------------------------------------------------
EVALUATION (exact-match against golden examples)
-----------------------------------------------------------------
Q: What is the capital of France?   expected='Paris'  actual='Paris'  score=1.0
...
Average exact-match score: 1.00 (4.0/4 correct)
```

Each `run_chain(...)` call becomes one **trace** containing three **runs**
(retrieve → build prompt → generate). The evaluation step then scores the
outputs against your golden examples.

---

## 5. How to Use Real LangSmith

1. Get a free API key at https://smith.langchain.com
2. Export it:
   ```bash
   export LANGSMITH_API_KEY=ls__your_key_here
   export LANGSMITH_PROJECT=my-rag-project
   ```
3. Install (if needed):
   ```bash
   pip install langsmith langchain-core
   ```
4. Run the same script. It will now:
   - send every trace/run to your LangSmith project,
   - let you inspect inputs/outputs/latency/token cost per run,
   - let you label runs correct/incorrect,
   - let you build datasets and run evaluators before deploying.

---

## 6. Key Takeaways

| Concept    | One-sentence summary                                   |
| ---------- | ------------------------------------------------------ |
| Trace      | One end-to-end user request.                           |
| Run        | One step inside a trace (retrieve, prompt, LLM call).  |
| Feedback   | A correctness/helpfulness label attached to a run.     |
| Dataset    | Your golden (input → expected output) examples.        |
| Evaluator  | A function that scores an output against an example.   |
| Experiment | Running your chain over a dataset to compare versions. |

**Beginner rule:** Never ship an LLM change without first running it against a
small dataset of golden examples and checking the scores in LangSmith. That is
how you know the change actually helped — and did not silently break something
else.

---

## 7. Next Steps

- Add more evaluators (LLM-as-judge, semantic similarity, toxicity).
- Curate a larger dataset from real user conversations.
- Use LangSmith's "compare experiments" view to test prompt A vs prompt B.
- Set up alerts for latency or cost spikes in production traces.
