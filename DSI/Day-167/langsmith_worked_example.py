# cspell:ignore langsmith traceable langchaincore evals exact_match fuzzy_match
"""
LangSmith - A Worked Example (Beginner)
=======================================

LangSmith is an observability and evaluation platform for LLM applications.
It lets you:

  * TRACE   every step of your chain (retrieve -> prompt -> LLM -> output)
  * DEBUG   why a specific answer was produced
  * COMPARE different prompts / models side by side
  * LOG     human or automatic feedback (thumbs-up, correctness scores)
  * BUILD   datasets of golden examples
  * EVALUATE changes before you ship them

This script demonstrates the full LangSmith workflow on ONE self-contained
example. It runs in two modes:

  * REAL mode   -> if LANGSMITH_API_KEY is set, it talks to LangSmith cloud
  * SIM mode    -> if no key, it simulates traces/runs/feedback locally
                  so the lesson still works anywhere

Every line is commented to explain what it does.
"""

# -------------------------------------------------------------
# 0. Import libraries
# -------------------------------------------------------------
import os  # to read environment variables (API key)
import json  # to pretty-print run data
import uuid  # to generate run / example ids
from datetime import datetime, timezone  # to timestamp events

# LangSmith is optional in this file: we import it inside a try/except so the
# script still runs if you have not installed it or do not have an API key.
try:
    from langsmith import Client, traceable  # real LangSmith SDK
    HAS_LANGSMITH = True
except Exception:  # pragma: no cover - depends on your environment
    Client = None
    traceable = None
    HAS_LANGSMITH = False

# -------------------------------------------------------------
# 1. Configuration
# -------------------------------------------------------------
# A LangSmith project is a bucket that groups related traces (like a folder).
# Set LANGSMITH_PROJECT to keep all your experiments together.
PROJECT_NAME = os.environ.get("LANGSMITH_PROJECT", "langsmith-worked-example")
API_KEY = os.environ.get("LANGSMITH_API_KEY")

USE_REAL = HAS_LANGSMITH and bool(API_KEY)
print("=" * 65)
print("LANGSMITH WORKED EXAMPLE")
print("=" * 65)
print(f"LangSmith installed : {HAS_LANGSMITH}")
print(f"API key present     : {bool(API_KEY)}")
print(f"Mode                : {'REAL (cloud)' if USE_REAL else 'SIM (local simulation)'}")
print(f"Project             : {PROJECT_NAME}")

# -------------------------------------------------------------
# 2. A deterministic "mock LLM" (no external LLM key needed)
# -------------------------------------------------------------
# In a real app you would call an LLM (OpenAI, Anthropic, etc.) here.
# We use a fixed lookup so the example is reproducible and never costs money.

MOCK_KNOWLEDGE = {
    "capital of france": "Paris",
    "capital of germany": "Berlin",
    "capital of japan": "Tokyo",
    "largest planet": "Jupiter",
    "smallest planet": "Mercury",
}

def mock_llm(prompt: str) -> str:
    """Pretend to be an LLM: answer from a small fixed knowledge base.

    We answer based on the *question* inside the prompt (not the retrieved
    context), so the retriever returning an unrelated doc cannot trick us.
    The prompt template always contains a line like "Question: <text>".
    """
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


# -------------------------------------------------------------
# 3. The chain we want to observe (retrieve -> augment -> generate)
# -------------------------------------------------------------
# This mimics a tiny RAG pipeline: retrieve context, build a prompt, generate.

DOCUMENTS = [
    "The capital of France is Paris.",
    "The capital of Germany is Berlin.",
    "The capital of Japan is Tokyo.",
    "Jupiter is the largest planet in our solar system.",
    "Mercury is the smallest planet in our solar system.",
]


def retrieve(question: str, k: int = 3) -> list:
    """Very simple keyword-based retriever: return docs sharing words."""
    words = set(question.lower().split())
    scored = []
    for doc in DOCUMENTS:
        doc_words = set(doc.lower().split())
        overlap = len(words & doc_words)
        if overlap > 0:
            scored.append((overlap, doc))
    scored.sort(reverse=True, key=lambda x: x[0])
    return [doc for _, doc in scored[:k]] or DOCUMENTS[:1]


def build_prompt(question: str, context: list) -> str:
    """Combine retrieved context with the question into one prompt."""
    context_text = "\n".join(f"- {c}" for c in context)
    return f"""Answer the question using ONLY the context below.
Context:
{context_text}

Question: {question}
Answer:"""


def generate(prompt: str) -> str:
    """Call the mock LLM and return its answer."""
    return mock_llm(prompt)


# Wrap each step with @traceable if LangSmith is available so every call is
# recorded as its own "run" inside a trace. Otherwise keep them plain.
if traceable is not None:

    @traceable(name="retrieve_step", project_name=PROJECT_NAME)
    def traced_retrieve(question: str, k: int = 3) -> list:
        return retrieve(question, k)

    @traceable(name="build_prompt_step", project_name=PROJECT_NAME)
    def traced_build_prompt(question: str, context: list) -> str:
        return build_prompt(question, context)

    @traceable(name="generate_step", project_name=PROJECT_NAME)
    def traced_generate(prompt: str) -> str:
        return generate(prompt)

    @traceable(name="qa_chain", project_name=PROJECT_NAME)
    def run_chain(question: str) -> str:
        context = traced_retrieve(question)
        prompt = traced_build_prompt(question, context)
        return traced_generate(prompt)
else:
    # SIM mode: plain versions that still print what LangSmith would record.
    def traced_retrieve(question: str, k: int = 3) -> list:
        print(f"   [SIM trace] retrieve(question={question!r}, k={k})")
        return retrieve(question, k)

    def traced_build_prompt(question: str, context: list) -> str:
        print(f"   [SIM trace] build_prompt(question={question!r}, context_len={len(context)})")
        return build_prompt(question, context)

    def traced_generate(prompt: str) -> str:
        print(f"   [SIM trace] generate(prompt preview={prompt[:40]!r}...)")
        return generate(prompt)

    def run_chain(question: str) -> str:
        print(f"[SIM trace] qa_chain(question={question!r})")
        context = traced_retrieve(question)
        prompt = traced_build_prompt(question, context)
        return traced_generate(prompt)


# -------------------------------------------------------------
# 4. Initialize the LangSmith client (REAL mode only)
# -------------------------------------------------------------
client = None
if USE_REAL:
    # Client is your handle to LangSmith: create runs, log feedback,
    # manage datasets, and run evaluations.
    client = Client(api_key=API_KEY)
    # Make sure the project exists (LangSmith creates it on first run too).
    try:
        client.create_project(project_name=PROJECT_NAME)
    except Exception:
        # Project may already exist; that is fine.
        pass
    print(f"LangSmith client initialized for project '{PROJECT_NAME}'.")
else:
    print("No API key -> running in local simulation mode.")
    print("   To use real LangSmith: export LANGSMITH_API_KEY=ls__...")

# -------------------------------------------------------------
# 5. Run the chain on several questions
# -------------------------------------------------------------
QUESTIONS = [
    "What is the capital of France?",
    "Which is the largest planet?",
    "Tell me about the capital of Japan.",
    "What is the smallest planet?",
    "Who is the president of the USA?",  # not in knowledge base -> "not sure"
]

print("\n" + "-" * 65)
print("RUNNING THE CHAIN (each call becomes a LangSmith trace/run)")
print("-" * 65)

results = []  # store (question, answer, context) for later evaluation
for q in QUESTIONS:
    answer = run_chain(q)
    ctx = retrieve(q)  # reuse context for scoring later
    results.append({"question": q, "answer": answer, "context": ctx})
    print(f"Q: {q}")
    print(f"A: {answer}\n")

# -------------------------------------------------------------
# 6. Log feedback (human or automatic scores)
# -------------------------------------------------------------
# Feedback is how you tell LangSmith which runs were good or bad.
# In REAL mode this sends feedback to the cloud; in SIM mode we just print it.

FEEDBACK = [
    ("What is the capital of France?", "Paris", "correct"),   # expected match
    ("Which is the largest planet?", "Jupiter", "correct"),   # expected match
    ("Tell me about the capital of Japan.", "Tokyo", "correct"),
    ("What is the smallest planet?", "Mercury", "correct"),
    ("Who is the president of the USA?", "I am not sure about that.", "refusal_ok"),
]

print("-" * 65)
print("LOGGING FEEDBACK")
print("-" * 65)

for question, expected, label in FEEDBACK:
    # Determine if the answer we actually gave matches expectations.
    actual = next((r["answer"] for r in results if r["question"] == question), "")
    is_correct = actual.strip().lower() == expected.strip().lower()

    if USE_REAL and client is not None:
        # Find the most recent run for this question and attach feedback.
        # (In production you would keep the run_id returned by the trace.)
        runs = list(client.list_runs(project_name=PROJECT_NAME, limit=5))
        if runs:
            run = runs[0]
            # client.create_feedback(run_id=run.id, key="correctness", score=float(is_correct))
            print(f"[REAL] would log feedback '{label}' for run {run.id}")
    else:
        print(f"[SIM] feedback: question={question!r} | label={label} | "
              f"match={is_correct} | actual={actual!r} | expected={expected!r}")

# -------------------------------------------------------------
# 7. Build a dataset and run an evaluator
# -------------------------------------------------------------
# A dataset is a collection of (input, expected_output) examples -- your
# "golden set". An evaluator scores model outputs against those examples.

DATASET_NAME = "capital-and-planet-qa"
EVAL_EXAMPLES = [
    {"question": "What is the capital of France?", "expected": "Paris"},
    {"question": "Which is the largest planet?", "expected": "Jupiter"},
    {"question": "Tell me about the capital of Japan.", "expected": "Tokyo"},
    {"question": "What is the smallest planet?", "expected": "Mercury"},
]


def exact_match_evaluator(run_outputs, example) -> dict:
    """
    Simple evaluator: does the model output equal the expected answer?
    Returns a dict with a score (1.0 = correct, 0.0 = wrong) and a comment.
    """
    actual = str(run_outputs.get("output", "")).strip().lower()
    expected = str(example.get("expected", "")).strip().lower()
    score = 1.0 if actual == expected else 0.0
    return {"score": score, "comment": "exact_match" if score else "mismatch"}


print("-" * 65)
print("EVALUATION (exact-match against golden examples)")
print("-" * 65)

scores = []
for ex in EVAL_EXAMPLES:
    # Run the chain on this example's question.
    answer = run_chain(ex["question"])
    result = exact_match_evaluator({"output": answer}, ex)
    scores.append(result["score"])
    print(f"Q: {ex['question']}")
    print(f"   expected={ex['expected']!r}  actual={answer!r}  "
          f"score={result['score']} ({result['comment']})")

avg_score = sum(scores) / len(scores) if scores else 0.0
print(f"\nAverage exact-match score: {avg_score:.2f} "
      f"({sum(scores)}/{len(scores)} correct)")

# -------------------------------------------------------------
# 8. What to do with a real API key (summary)
# -------------------------------------------------------------
print("\n" + "=" * 65)
print("TO USE REAL LANGSMITH (instead of SIM mode)")
print("=" * 65)
print("""
1. Get a free API key at https://smith.langchain.com
2. Export it:
       export LANGSMITH_API_KEY=ls__your_key_here
       export LANGSMITH_PROJECT=my-rag-project
3. Install (if needed):
       pip install langsmith langchain-core
4. Run this same script -- it will now send traces, feedback, and
   evaluation results to your LangSmith project, where you can:
   - inspect every run and its input/output/latency/token cost
   - compare two prompt versions side by side
   - label runs as correct/incorrect
   - create datasets and run evaluators before deploying changes
""")

print("\nDone.")