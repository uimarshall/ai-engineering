# Overview of LangChain — A Practical, Beginner-Friendly Tutorial

The examples are intended to form an offline companion script, `langchain_overview.py`.

> **Note:** The examples below contain pre-existing indentation and syntax errors. They are preserved for reference and need correction before they can be run.

- **Level:** Beginner (basic Python and familiarity with `pip install`)
- **Time:** Approximately 60–90 minutes to read, 10 minutes to run
- **Python:** 3.10+ (recent LangChain releases may require 3.11+)
- **Cost:** The examples are intended to run offline against a fake chat model.

## Table of contents

- What LangChain actually is (and isn't)
- The mental model: everything is a Runnable
- Setup: code block 1
- Messages — the currency of chat models
- Prompts — turning variables into messages
- Chains (LCEL) — composing steps with |
- Structured output — getting JSON, not prose
- Memory — making a chatbot remember
- Retrieval & RAG — answering from your own documents
- Tools & agents — letting the model take actions
- Measuring: cost, latency, context window
- Putting it together
- When NOT to use LangChain
- Business use cases
- Common errors & fixes
- v1 migration cheat sheet + import cheat sheet
- Exercises

## 1. What LangChain actually is (and isn't)

The problem it solves
Say you want a support bot that (a) looks up your help-center articles, (b) answers in JSON so your app can render a card, and (c) remembers the conversation.

Naively you write:

```python
resp = openai.chat.compose(...) # 40 lines of prompt string building
docs = my_vector_db.search(...) # another SDK, another auth pattern
prompt = f"...{docs}..." # f-strings everywhere
raw = call_model(prompt) # no retries, no streaming
data = json.loads(raw) # crashes 5% of the time on stray text
```

Now swap OpenAI → Anthropic and you rewrite half of it. Add streaming and you rewrite the rest. Add a second model for the cheap steps and it becomes unmaintainable.

LangChain is a set of standard interfaces that make those pieces swappable and composable. It is not a model. It ships no intelligence of its own — it's the plumbing between your data, your prompts, and whatever LLM you pay for.

### Analogy for beginners

If an LLM is an engine, LangChain is the chassis, gearbox and dashboard. You can drive without them, but every time you change the engine you'd rebuild the car.

### The package map (v1.x)

Since v1 the packages were deliberately split up. Knowing which is which saves you hours of import errors:

Package What lives there You need it?

- langchain-core Messages, prompts, Runnables (LCEL), @tool, base model classes, in-memory vector store Always
- langchain create_agent, middleware, init_chat_model For agents
- langchain-openai, langchain-anthropic, … The actual provider SDK adapters One per provider you use
- langchain-text-splitters RecursiveCharacterTextSplitter etc. For RAG
- langchain-classic Old chains (LLMChain), retrievers, OutputFixingParser, hub Only for legacy code
- langgraph The stateful graph engine that create_agent is built on Installed automatically
- langsmith Tracing / evaluation UI (SaaS) Optional, very useful

### The seven building blocks

Every LangChain tutorial ever is a re-shuffle of these seven. This note covers all of them.

```text
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ 1. MODELS │ │ 2. PROMPTS │ │ 3. PARSERS │
│ chat/LLM/ │──▶│ templates + │──▶│ text → dict, │
│ embeddings │ │ variables │ │ → Pydantic │
└──────────────┘ └──────────────┘ └──────────────┘
│ │
▼ ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ 4. CHAINS │ │ 5. MEMORY │ │ 6. RETRIEVAL │
│ LCEL `|` │ │ history per │ │ split → embed│
│ composition │ │ session │ │ → search │
└──────────────┘ └──────────────┘ └──────────────┘
│
▼
┌──────────────────────────────────────────────┐
│ 7. TOOLS & AGENTS — the model decides what │
│ to call, LangChain executes and loops back │
└──────────────────────────────────────────────┘
```

## 2. The mental model: everything is a Runnable

This single idea unlocks the whole library. Prompts, models, parsers, retrievers, functions — they all implement the same tiny interface, called a Runnable:

Method Meaning Typical use

- .invoke(x) one input → one output a single request
- .batch([x1, x2, …]) many inputs → many outputs bulk processing 10k rows
- .stream(x) yields output chunks typing effect in a UI
- .ainvoke / .abatch / .astream async versions FastAPI backends

Because the interface is identical, you can glue them with the pipe operator |:

```python
chain = prompt | model | parser
result = chain.invoke({"question": "hi"}) # dict in → dict out
```

Read | as "feed the output of the left into the right." It's the Unix pipe, for LLM calls. A chain made this way is itself a Runnable — so chains nest inside chains, and you get .batch() and .stream() for free at any level. That composition style is called LCEL (LangChain Expression Language).

## 3. Setup: code block 1

Install (do this once):

```powershell
pip install -U langchain langchain-core langchain-text-splitters

# pick ONE provider adapter — only needed for the "real model" snippets:

pip install -U langchain-openai
```

Everything below runs without a provider package and without an API key, because block 2 defines a fake chat model. That is not a toy trick — mocking the LLM is how professional teams unit-test LLM apps.

### Code block 1 — imports, config, plot helper

```python
# ----------------------------------------------------------------------------

# BLOCK 1 - Imports, project config, and a small plotting helper

# ----------------------------------------------------------------------------

import hashlib # to build deterministic toy embeddings (block 9)
import json # to show/parse JSON strings
import math # for rounding token estimates
import os # environment variables (API keys, when you go live)
import re # regex tokenizer for the toy embedding
import textwrap # pretty-printing long prompts
from pathlib import Path
from typing import Any, Optional

import numpy as np
import matplotlib.pyplot as plt
from pydantic import BaseModel, Field

# All figures get written to ./plots/ so they survive after plt.show() closes.

PLOTS_DIR = Path("plots")
PLOTS_DIR.mkdir(parents=True, exist_ok=True)

def savefig(fig, filename: str) -> Path:
"""Save a figure to ./plots/<filename> at print-friendly resolution."""
path = PLOTS_DIR / filename
fig.savefig(path, dpi=150, bbox_inches="tight") # save BEFORE show()
print(f"[saved] {path}")
return path

def banner(title: str) -> None:
"""Visual separator so the console output of 16 demos stays readable."""
print("\n" + "=" _ 78)
print(f" {title}")
print("=" _ 78)

def approx_tokens(text: str) -> int:
"""Rough token count: ~4 characters per token for English text.

    Good enough for cost intuition. For billing-grade accuracy use `tiktoken`
    (OpenAI) or the provider's tokenizer.
    """
    return max(1, math.ceil(len(text) / 4))
```

Why savefig before show: plt.show() blocks and then destroys the figure object in script mode. Calling savefig first means you always get a file on disk, which matters when you run this headless (CI, Docker, a remote box).

## 4. Messages — the currency of chat models

Modern LLMs are chat models: you send a list of messages, each with a role, and get back one message.

Class Role Who writes it Example

- SystemMessage system you (the developer) "You are a terse support agent."
- HumanMessage user the end user "How do I get a refund?"
- AIMessage assistant the model "Within 5 business days."
- ToolMessage tool LangChain, after running a tool {"temp_c": 18}

Two details beginners trip on:

- The system message is your main steering wheel. Tone, rules, output format, refusal policy — all live there. It is not "optional setup".
- AIMessage can carry tool_calls, not just text. That's how the model asks LangChain to run a function (section 10).

### Code block 2 — an offline fake chat model

```python
# ----------------------------------------------------------------------------

# BLOCK 2 - A fake chat model, so the whole tutorial runs offline & for free

# ----------------------------------------------------------------------------

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

class KeywordFakeLLM(BaseChatModel):
"""Deterministic stand-in for a real chat model.

    How it works: scan the LAST human message for keywords, return the first
    matching canned reply. No network, no API key, no cost, fully repeatable.

    Why this is a professional habit, not a shortcut:
      * unit tests for prompt chains must be deterministic
      * you can develop the whole app before the budget is approved
      * swapping in a real model later is a ONE-LINE change
    """

    # Fields (BaseChatModel is a Pydantic model, so these are typed fields)
    rules: list = []                     # [(keyword, reply), ...] order matters
    default_reply: str = "I'm not sure about that one."

    @property
    def _llm_type(self) -> str:
        """Identifier LangChain uses in traces."""
        return "keyword-fake"

    def _pick_reply(self, messages: list[BaseMessage]) -> str:
        """Find the last human message, lowercase it, match the first rule."""
        text = ""
        for msg in reversed(messages):
            if isinstance(msg, HumanMessage):
                text = msg.content if isinstance(msg.content, str) else str(msg.content)
                break
        lowered = text.lower()
        for keyword, reply in self.rules:
            if keyword.lower() in lowered:
                return reply
        return self.default_reply

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: Optional[list[str]] = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        """Core method every custom chat model must implement."""
        message = AIMessage(content=self._pick_reply(messages))
        return ChatResult(generations=[ChatGeneration(message=message)])
```

### Code block 3 — your first messages

```python
# ----------------------------------------------------------------------------

# BLOCK 3 - Messages and a first model call

# ----------------------------------------------------------------------------

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

def demo_messages() -> None:
banner("BLOCK 3 - Messages and a first call")

    # Build a conversation. Order matters; the system message goes first.
    conversation = [
        SystemMessage(content="You are a terse support agent for AcmeCloud."),
        HumanMessage(content="How do I get a refund?"),
    ]

    # A rule-based fake model: 'refund' -> the canned answer below.
    llm = KeywordFakeLLM(
        rules=[
            ("refund", "Refunds are processed within 5 business days."),
            ("shipping", "Standard shipping takes 3-5 business days."),
        ],
        default_reply="Could you rephrase that?",
    )

    response: AIMessage = llm.invoke(conversation)   # list[BaseMessage] -> AIMessage
    print("type(response)  :", type(response).__name__)
    print("response.content:", response.content)

# Run it immediately so this block is useful on its own:

demo_messages()
```

Expected output:

```text
type(response) : AIMessage
response.content: Refunds are processed within 5 business days.
```

### What just happened, line by line

- llm.invoke(conversation) — the same invoke you met in section 2. A chat model is a Runnable whose input is str | list[BaseMessage] and whose output is AIMessage.
- AIMessage, not a string — the model returns a message object with metadata (response_metadata, usage_metadata, tool_calls). You almost always want the object, then pull .content at the end.
- A plain string works too: llm.invoke("How do I get a refund?") gets wrapped in a HumanMessage for you.

### Streaming and batching

```python
for chunk in llm.stream("How do I get a refund?"):
print(chunk.content, end="", flush=True)
```

stream() yields AIMessageChunk objects as they arrive — that's how you build the typewriter effect. batch() runs N inputs concurrently, which is the single biggest speedup for bulk jobs (classification of 50k tickets, summarisation of 5k contracts). Both come free on any Runnable, and both need zero extra code.

Going live: replace KeywordFakeLLM(...) with

```python
from langchain.chat_models import init_chat_model
llm = init_chat_model("gpt-4o-mini", model_provider="openai", temperature=0)
```

init_chat_model reads OPENAI_API_KEY from the environment and returns a fully configured chat model. Identical interface — that's the whole point of the abstraction.

## 5. Prompts — turning variables into messages

Never build prompts with f-strings once you have more than one. ChatPromptTemplate gives you variables, role structure, validation, and partials (pre-filled variables).

### Code block 4 — a reusable prompt chain

```python
# ----------------------------------------------------------------------------

# BLOCK 4 - Prompt templates + LCEL chain (+ batch and partials)

# ----------------------------------------------------------------------------

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

def demo_prompt_chain() -> None:
banner("BLOCK 4 - Prompt template + chain + batch")

    # A prompt template is a Runnable: dict-in -> list[BaseMessage]-out.
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         "You are a {role} at {company}. Answer in at most 2 sentences."),
        ("human", "{question}"),
    ])
    print("input variables:", sorted(prompt.input_variables))

    llm = KeywordFakeLLM(rules=[
        ("refund",   "Refunds land back on your card within 5 business days of approval."),
        ("invoice",  "I've re-sent the invoice to your billing email."),
    ])

    # LCEL: prompt -> model -> string. Read '|' as "then".
    chain = prompt | llm | StrOutputParser()

    answer = chain.invoke({
        "role": "support agent",
        "company": "AcmeCloud",
        "question": "How do I get a refund?",
    })
    print("\nanswer:", answer)

    # .batch() -> run many inputs concurrently (one line, huge speedup)
    questions = ["How do I get a refund?", "I need my invoice.", "Do you ship to Mars?"]
    bulk = prompt | llm | StrOutputParser()
    for q, a in zip(questions, bulk.batch([
        {"role": "support agent", "company": "AcmeCloud", "question": q} for q in questions
    ])):
        print(f"  Q: {q}\n  A: {a}")

    # .partial() pre-fills variables you never want the caller to change -
    # the standard way to pin tone/brand rules.
    support_chain = prompt.partial(role="support agent", company="AcmeCloud") | llm | StrOutputParser()
    print("\npartial  :", support_chain.invoke({"question": "How do I get a refund?"}))

demo_prompt_chain()
```

### Formula-style breakdown of what a prompt template produces

For prompt.invoke({"role": "support agent", "company": "AcmeCloud", "question": "How do I get a refund?"}):

```text
output = [ SystemMessage(content = "You are a {role} at {company}. ..."),
HumanMessage(content = "{question}") ]
↓ substitute
[ SystemMessage("You are a support agent at AcmeCloud. Answer in at most 2 sentences."),
HumanMessage("How do I get a refund?") ]
```

Three practical rules of thumb:

- Put behaviour in the system message, data in the human message. Injecting user text into the system prompt is the classic prompt-injection footgun.
- partial() beats string concatenation for brand voice and policy — one place to change, and it's testable.
- FewShotPromptTemplate (or just listing example turns in from_messages) beats "please follow the style" — models imitate examples far more reliably than they follow adjectives.

## 6. Chains (LCEL) — composing steps with |

Beyond a straight line, LCEL lets you fan out, pass data through, and inject plain Python.

Piece What it does Real use

- RunnableParallel(a=..., b=...) run branches at the same time, return a dict summarise + classify + count, one pass
- RunnablePassthrough() forward the input untouched keep the original question for the RAG prompt
- RunnableLambda(fn) wrap any Python function as a step cheap filters, regex, DB lookups

### Code block 5 — one ticket, three branches in parallel

```python
# ----------------------------------------------------------------------------

# BLOCK 5 - Parallel composition: one input, several outputs

# ----------------------------------------------------------------------------

from langchain_core.runnables import RunnableLambda, RunnableParallel, RunnablePassthrough

def demo_parallel() -> None:
banner("BLOCK 5 - RunnableParallel / Passthrough / Lambda")

    llm = KeywordFakeLLM(rules=[
        # ORDER MATTERS: the classify prompt contains the word "category",
        # so that rule must come first or it would match on 'invoice'.
        ("category", "billing"),
        ("invoice",  "Customer was charged twice for order #4411 and wants it fixed."),
    ])

    summarise = (
        ChatPromptTemplate.from_template("Summarise in one sentence:\n{text}")
        | llm | StrOutputParser()
    )
    classify = (
        ChatPromptTemplate.from_template("Return the category (billing/shipping/technical) for:\n{text}")
        | llm | StrOutputParser()
    )

    # Three branches, one dict in, one dict out. On a real model these three
    # LLM calls run CONCURRENTLY, so wall-clock time ~= the slowest branch.
    pipeline = RunnableParallel(
        summary=summarise,
        category=classify,
        char_count=RunnableLambda(lambda d: len(d["text"])),   # plain Python
        original=RunnablePassthrough(),                        # untouched input
    )

    ticket = "My invoice is wrong and I was charged twice for order #4411."
    out = pipeline.invoke({"text": ticket})

    for key, value in out.items():
        print(f"{key:>10}: {str(value)[:70]}")

demo_parallel()
```

The RunnablePassthrough() line is the one people forget. In RAG you need the retrieved context and the original question in the same prompt — {"context": retriever | format_docs, "question": RunnablePassthrough()} is the canonical pattern, and you'll see it again in block 9.

## 7. Structured output — getting JSON, not prose

Free-form text is useless to your app. You want {"category": "billing", "priority": 1} so you can route a ticket. There are two eras of doing this, and you should know both because you'll meet both in codebases.

### Code block 6 — the classic way: Pydantic + output parser

```python
# ----------------------------------------------------------------------------

# BLOCK 6 - Structured output with a Pydantic schema + output parser

# ----------------------------------------------------------------------------

from langchain_core.output_parsers import PydanticOutputParser

class Ticket(BaseModel):
"""The shape your downstream code (a router, a database, an API) expects."""
customer: str = Field(description="Full name of the customer")
category: str = Field(description="One of: billing, shipping, technical")
priority: int = Field(description="1 = urgent, 2 = normal, 3 = low", ge=1, le=3)
wants_refund: bool = Field(description="True if the customer asks for money back")

def demo_structured() -> None:
banner("BLOCK 6 - Structured output (parser approach)")

    parser = PydanticOutputParser(pydantic_object=Ticket)

    # get_format_instructions() renders the JSON schema as instructions the
    # model can follow. Inspect it once - it is the most under-read string
    # in all of LangChain.
    fmt = parser.get_format_instructions()
    print("--- format instructions sent to the model (truncated) ---")
    print(textwrap.shorten(fmt, 260))

    prompt = ChatPromptTemplate.from_messages([
        ("system", "Extract the ticket fields.\n{format_instructions}"),
        ("human", "{text}"),
    ]).partial(format_instructions=fmt)

    llm = KeywordFakeLLM(rules=[
        ("extract the ticket", json.dumps({
            "customer": "Dana Lee",
            "category": "billing",
            "priority": 1,
            "wants_refund": True,
        })),
    ])

    # prompt -> model -> parse into a Ticket object (raises if JSON is bad)
    chain = prompt | llm | parser
    ticket: Ticket = chain.invoke({"text": "I'm Dana Lee. Charged twice, I want my money back. URGENT."})

    print("\nparsed type :", type(ticket).__name__)
    print("as dict     :", ticket.model_dump())
    print("routing to  :", ticket.category, "priority", ticket.priority)

    # Production snippet (needs an API key) - let the provider enforce the
    # schema instead of trusting the model to hand-write valid JSON:
    #
    #   from langchain_openai import ChatOpenAI
    #   structured_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0) \
    #                        .with_structured_output(Ticket)
    #   ticket = structured_llm.invoke("I'm Dana Lee. Charged twice, refund please.")
    #   # -> Ticket(customer='Dana Lee', category='billing', priority=1, wants_refund=True)
    #
    # Inside an agent (LangChain v1):
    #   from langchain.agents import create_agent
    #   from langchain.agents.structured_output import ToolStrategy
    #   agent = create_agent("gpt-4o-mini", tools=[...], response_format=ToolStrategy(Ticket))

demo_structured()
```

Why temperature=0 matters here. Extraction is a lookup task, not a creative one. Randomness is a bug. Set temperature=0 for classification, extraction, routing, and evaluation — save higher values for brainstorming and copywriting.

Validation is the real win. Field(ge=1, le=3) means priority: 7 raises immediately in your process instead of silently sending a customer to a queue that doesn't exist. Always validate at the boundary between "model said something" and "the business acts on it".

## 8. Memory — making a chatbot remember

HTTP is stateless, and so is a chat model. "Memory" in LangChain is a plain object that stores messages, keyed by a session id, injected into the prompt on every turn.

### Code block 7 — per-session history

```python
# ----------------------------------------------------------------------------

# BLOCK 7 - Conversation memory (short-term history per session)

# ----------------------------------------------------------------------------

from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.prompts import MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory

def demo_memory() -> None:
banner("BLOCK 7 - Memory with RunnableWithMessageHistory")

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a support agent. Greet returning customers by name."),
        MessagesPlaceholder(variable_name="history"),   # <- replay past turns here
        ("human", "{question}"),
    ])

    llm = KeywordFakeLLM(rules=[
        ("refund", "Refunds take 5 business days."),
        ("name",   "Welcome back, Dana - happy to help."),
    ])
    chain = prompt | llm | StrOutputParser()

    # session_id -> history object. Swap for Redis/Postgres in production;
    # the interface is the same. This dict is in-process, so a restart
    # wipes it - a classic "works on my laptop" bug.
    store: dict[str, InMemoryChatMessageHistory] = {}

    chat = RunnableWithMessageHistory(
        chain,
        get_session_history=lambda session_id: store.setdefault(
            session_id, InMemoryChatMessageHistory()
        ),
        input_messages_key="question",
        history_messages_key="history",
    )

    cfg = {"configurable": {"session_id": "dana-123"}}     # <- who is talking
    print("turn 1:", chat.invoke({"question": "Hi, this is Dana about that refund."}, config=cfg))
    print("turn 2:", chat.invoke({"question": "What did I ask about earlier?"}, config=cfg))

    # A different session id = a different memory. Sessions are isolated.
    cfg2 = {"configurable": {"session_id": "omar-999"}}
    print("omar 1:", chat.invoke({"question": "Hello, my name is Omar."}, config=cfg2))

    print("\nmessages stored for dana-123:", len(store["dana-123"].messages))
    for m in store["dana-123"].messages:
        print("   ", type(m).__name__, "->", str(m.content)[:60])

demo_memory()
```

Note what is not happening: the model has no memory. Every call re-sends the whole history as messages, and you pay input tokens for all of it. That has two consequences:

- Cost grows quadratically over a long chat (turn n resends ~n turns). Block 15 plots this.
- You must cap it. Practical options, cheapest first: keep the last k turns → summarise old turns into one message → put facts in an external store and retrieve them (that's "long-term memory"). LangChain v1 ships trim_messages() for the first and SummarizationMiddleware for the second.

## 9. Retrieval & RAG — answering from your own documents

RAG = Retrieval-Augmented Generation: look up relevant text, paste it into the prompt, and tell the model to answer only from that text. It's how you get answers about your refund policy instead of the model's guess.

```text
your docs ──▶ split into chunks ──▶ embed ──▶ vector store
│
user question ──▶ embed ──▶ similarity search ────┘
│
top-k chunks ──▶ prompt ──▶ LLM ──▶ answer + citations
```

The intuition: an embedding maps text to a vector so that similar meaning ⇒ close vectors. "How do I get my money back" and "refund policy" share almost no words but land near each other — that's what keyword search can't do.

### The similarity formula, piece by piece

Cosine similarity between query vector q and document vector d:

```text
                q · d                 Σᵢ qᵢ dᵢ

sim(q, d) = ───────────── = ───────────────────────
‖q‖ · ‖d‖ √(Σᵢ qᵢ²) · √(Σᵢ dᵢ²)
```

- Numerator q · d — the dot product: large when the vectors point the same way.
- Denominator ‖q‖·‖d‖ — divides out length, so a long document isn't automatically "more similar" than a short one.
- Range: −1 … +1 (in practice 0 … 1 for text). You rank documents by this score and keep the top k.
- If both vectors are pre-normalised (length 1), the denominator is 1 and similarity collapses to a plain dot product — which is why my toy embedding divides by its norm.

### Code block 8 — chunks, embeddings, a vector store, a retriever

```python
# ----------------------------------------------------------------------------

# BLOCK 8 - Retrieval: split -> embed -> store -> search

# ----------------------------------------------------------------------------

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter

class HashingEmbeddings(Embeddings):
"""A tiny offline embedding model: the 'hashing trick' + L2 normalisation.

    Real embedding models (OpenAI, Cohere, sentence-transformers, bge-*)
    are trained, so synonyms land close together. This one only sees shared
    WORDS - which is exactly why it makes a great teaching example: when
    retrieval fails here, it fails for a reason you can see.
    """

    def __init__(self, dim: int = 256):
        self.dim = dim

    def _embed(self, text: str) -> list[float]:
        vec = np.zeros(self.dim, dtype=float)
        for token in re.findall(r"[a-z0-9]+", text.lower()):
            # Deterministic bucket per token (md5 so it is stable across runs,
            # unlike Python's randomised hash()).
            idx = int(hashlib.md5(token.encode()).hexdigest(), 16) % self.dim
            vec[idx] += 1.0
        norm = np.linalg.norm(vec)
        return (vec / norm).tolist() if norm else vec.tolist()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(t) for t in texts]

    def embed_query(self, text: str) -> list[float]:
        # Must return vectors in the SAME space as embed_documents, otherwise
        # similarity is meaningless - the #1 custom-embedding mistake.
        return self._embed(text)

HELP_CENTER = """
Refunds are processed within 5 business days after we receive the returned item.
Refunds are issued to the original payment method only.

Standard shipping takes 3 to 5 business days. Express shipping takes 1 day and
costs 12 USD. We currently ship to the EU, UK, US and Canada.

Single sign-on (SSO) is available on the Enterprise plan and supports SAML 2.0
and OIDC. Admins enable it from Settings > Security.

You can cancel your subscription at any time from the Billing page. The current
period is not refunded, but access continues until the period ends.

Our support team replies to emails within 24 hours on business days.
""".strip()

def demo_retrieval() -> tuple[InMemoryVectorStore, HashingEmbeddings]:
banner("BLOCK 8 - Split, embed, index, retrieve")

    # 1. SPLIT. Chunk size is a real trade-off: too small = fragments lose
    #    context; too big = you pay for irrelevant tokens and dilute the signal.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=180,         # characters here (defaults are in characters)
        chunk_overlap=30,       # overlap = insurance against cutting a fact in half
        separators=["\n\n", "\n", ". ", " "],
    )
    chunks = splitter.split_text(HELP_CENTER)
    print(f"{len(HELP_CENTER)} chars -> {len(chunks)} chunks")
    for i, c in enumerate(chunks):
        print(f"  [{i}] {c[:70]!r}")

    # 2. EMBED + 3. INDEX. InMemoryVectorStore = numpy in RAM; perfect for
    #    demos and <10k chunks. Production: pgvector, Qdrant, Pinecone, FAISS.
    embeddings = HashingEmbeddings()
    store = InMemoryVectorStore(embedding=embeddings)
    store.add_documents([Document(page_content=c, metadata={"source": "help_center"}) for c in chunks])

    # 4. RETRIEVE. as_retriever() turns the store into a Runnable - so it
    #    pipes straight into a prompt, and supports .batch() for free.
    retriever = store.as_retriever(search_kwargs={"k": 2})

    question = "How long do refunds take?"
    hits = retriever.invoke(question)
    print(f"\nquestion: {question}")
    for rank, doc in enumerate(hits, 1):
        print(f"  hit {rank}: {doc.page_content[:80]!r}")

    return store, embeddings

demo_retrieval()
```

### Code block 9 — the RAG chain

```python
# ----------------------------------------------------------------------------

# BLOCK 9 - The RAG chain: retrieve -> stuff into prompt -> answer

# ----------------------------------------------------------------------------

def demo_rag(store: InMemoryVectorStore) -> None:
banner("BLOCK 9 - RAG chain")

    retriever = store.as_retriever(search_kwargs={"k": 2})

    def format_docs(docs: list[Document]) -> str:
        """Flatten retrieved chunks into one string for the prompt."""
        return "\n\n".join(d.page_content for d in docs)

    rag_prompt = ChatPromptTemplate.from_messages([
        ("system",
         "Answer ONLY using the context below. "
         "If the context does not contain the answer, say 'I don't know'.\n\n"
         "Context:\n{context}"),
        ("human", "{question}"),
    ])

    llm = KeywordFakeLLM(rules=[
        ("refund",  "Refunds are processed within 5 business days after we receive the item."),
        ("shipping","Standard shipping takes 3-5 business days; express takes 1 day."),
        ("sso",     "SSO is available on the Enterprise plan and supports SAML 2.0 and OIDC."),
    ])

    # The canonical RAG composition. Note the two keys:
    #   context  -> retriever | format_docs   (fanned out to a vector search)
    #   question -> RunnablePassthrough()     (the user's original string)
    rag_chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | rag_prompt
        | llm
        | StrOutputParser()
    )

    for q in ["How long do refunds take?", "Do you support SSO?", "What is your CEO's salary?"]:
        print(f"\nQ: {q}")
        print(f"A: {rag_chain.invoke(q)}")

    # Inspection tip: print what actually got stuffed into the prompt. Most
    # "the model is hallucinating" bugs are really "retrieval returned junk".
    retrieved = retriever.invoke("How long do refunds take?")
    print("\n--- context actually sent to the model ---")
    print(textwrap.shorten(format_docs(retrieved), 300))

store, \_embeddings = demo_retrieval()
demo_rag(store)
```

Two lines carry all the engineering value here:

- "Answer ONLY using the context… if not, say I don't know." Retrieval will sometimes return nothing useful. Without this instruction the model quietly answers from its own memory — the most common cause of "our RAG bot makes things up".
- RunnablePassthrough() keeps the raw question available while context goes off and does vector search. This dict-of-runnables pattern is the idiom to memorise.

Chunking quick guide (there's no universal right answer; measure):

Content chunk_size overlap Why

- Support FAQs (short Q&A) 300–500 chars 10–15% keep one answer intact
- Long policy / legal PDFs 800–1200 chars 100–200 preserve clause context
- Source code 40–60 lines, split on functions 0 never split mid-function
- Tables / invoices 1 row or 1 record 0 splitting rows destroys meaning

## 10. Tools & agents — letting the model take actions

A tool is a Python function with a name, a description, and a typed signature. The model reads the description and decides whether to call it. An agent is the loop that keeps running "model → maybe call tool → model → …" until the model stops asking for tools.

The tool docstring is the prompt. Vague docstring ⇒ the model calls the wrong tool. Write it for a smart colleague who has never seen your codebase.

### Code block 10 — defining a tool

```python
# ----------------------------------------------------------------------------

# BLOCK 10 - Tools: @tool turns a function into something an LLM can call

# ----------------------------------------------------------------------------

from langchain.tools import tool

@tool
def get_weather(city: str) -> str:
"""Get the current weather for a city.

    Use this whenever the user asks about temperature, rain, or conditions
    in a specific place. Returns a short human-readable string.
    """
    # Hard-coded so the demo needs no network. A real tool would call an API.
    fake_api = {"paris": "18C and cloudy", "tokyo": "26C and sunny", "oslo": "4C, light snow"}
    return fake_api.get(city.lower().strip(), f"No weather data for {city}")

def demo_tools() -> None:
banner("BLOCK 10 - Tool definition and direct invocation")

    print("name       :", get_weather.name)
    print("description:", get_weather.description.splitlines()[0])
    print("input schema:", get_weather.args_schema.model_json_schema()["properties"])

    # You can (and should) call a tool directly in tests - no LLM involved.
    print("\ndirect call:", get_weather.invoke({"city": "Paris"}))
    print("bad input  :", get_weather.invoke({"city": "Atlantis"}))

demo_tools()
```

### Code block 11 — an agent running the loop

```python
# ----------------------------------------------------------------------------

# BLOCK 11 - create_agent: the model chooses the tool, LangChain runs the loop

# ----------------------------------------------------------------------------

from langchain.agents import create_agent

class ScriptedAgentLLM(BaseChatModel):
"""A fake model that plays a perfect tool-calling script.

    Turn 1: emit an AIMessage containing a tool_call (no text).
    Turn 2: after LangChain returns the ToolMessage, produce the final answer.

    This is how you test agent wiring in CI without spending money.
    """

    tool_name: str = "get_weather"
    tool_args: dict = {"city": "Paris"}

    @property
    def _llm_type(self) -> str:
        return "scripted-agent"

    def bind_tools(self, tools: Any, **kwargs: Any):
        """Agents call this to advertise tools. We accept and ignore them."""
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        last = messages[-1]
        if isinstance(last, ToolMessage):
            # The tool already ran - hand its output back to the user.
            msg = AIMessage(content=f"According to the weather service: {last.content}")
        else:
            # Ask for the tool. The 'id' is how the reply gets matched up.
            msg = AIMessage(
                content="",
                tool_calls=[{
                    "name": self.tool_name,
                    "args": self.tool_args,
                    "id": "call_1",
                    "type": "tool_call",
                }],
            )
        return ChatResult(generations=[ChatGeneration(message=msg)])

def demo_agent() -> None:
banner("BLOCK 11 - create_agent (offline fake model)")

    agent = create_agent(
        model=ScriptedAgentLLM(tool_args={"city": "Paris"}),
        tools=[get_weather],
        system_prompt="You are a helpful assistant. Use tools when needed.",
    )

    result = agent.invoke({"messages": [{"role": "user", "content": "What's the weather in Paris?"}]})

    print("--- full agent trace ---")
    for msg in result["messages"]:
        kind = type(msg).__name__
        if getattr(msg, "tool_calls", None):
            calls = [(c["name"], c["args"]) for c in msg.tool_calls]
            print(f"{kind:<16} -> tool_calls {calls}")
        else:
            print(f"{kind:<16} -> {str(msg.content)[:70]}")

    print("\nfinal answer:", result["messages"][-1].content)

    # Real provider version (needs an API key) - identical shape:
    #
    #   from langchain.agents import create_agent
    #   agent = create_agent(
    #       model="gpt-4o-mini",
    #       tools=[get_weather],
    #       system_prompt="You are a helpful assistant.",
    #   )
    #   out = agent.invoke({"messages": [{"role": "user", "content": "Weather in Paris?"}]})
    #
    # Production extras that come free from LangGraph underneath:
    #   * checkpointing      -> conversations persist across requests
    #   * streaming          -> agent.stream(..., stream_mode="updates")
    #   * human-in-the-loop  -> HumanInTheLoopMiddleware for risky tools
    #   * time travel        -> rewind and replay a run

demo_agent()
```

### The agent loop, as pseudocode

This will save you hours of confusion later:

```text
messages = [system, human]

repeat (max ~10-25 iterations):
ai = model.invoke(messages) # model sees everything so far
messages.append(ai)

    if ai.tool_calls is empty:           # model is done talking
        break

    for call in ai.tool_calls:
        result    = run_tool(call.name, call.args)     # YOUR python function
        messages.append(ToolMessage(result, call.id))

return messages[-1].content # or structured_response
```

Everything surprising about agents follows from those six lines:

Symptom Cause Fix

- Loops forever tool errors return strings the model can't act on return clean errors / add wrap_tool_call middleware
- Bills explode each iteration resends the whole history cap iterations, summarise, pick a cheaper model
- Picks the wrong tool the docstring is vague rewrite it for a stranger; add "use this when…"
- Answers without tools the tool isn't needed for that phrasing tighten system_prompt; add examples
- Won't call a tool at all the model doesn't support tool calling use one that does, or fall back to plain prompting

### Middleware — v1's big new idea

Rather than hacking the agent loop, v1 exposes hooks around it. This is the feature that made LangChain worth using again for serious apps:

Hook Runs Typical use

- before_agent / after_agent once load memory, save results
- before_model every LLM call trim/summarise context, redact PII
- wrap_model_call around every LLM call pick model by difficulty, retry
- wrap_tool_call around every tool call error handling, rate limits
- after_model after every response guardrails, validation

Prebuilt ones ship in the box:

```python
from langchain.agents import create_agent
from langchain.agents.middleware import (
PIIMiddleware, SummarizationMiddleware, HumanInTheLoopMiddleware,
)

agent = create_agent(
model="gpt-4o-mini",
tools=[read_email, send_email],
middleware=[
PIIMiddleware("email", strategy="redact", apply_to_input=True),
SummarizationMiddleware(model="gpt-4o-mini", trigger={"tokens": 4000}),
HumanInTheLoopMiddleware(interrupt_on={
"send_email": {"allowed_decisions": ["approve", "edit", "reject"]},
}),
],
)
```

For anything that touches money, customers, or infrastructure, the human-approval middleware is worth the ten minutes it takes to set up. It's the difference between an agent that drafts an email and one that sends 400 of them.

## 11. Measuring: cost, latency, context window

An LLM app has three budgets, and beginners only notice the first:

- Money — tokens in + tokens out, every single call
- Latency — you cannot make a 400ms model call instant; you can stop making five of them
- Context window — the hard cap on total tokens; exceed it and the API errors out

### The cost formula, broken down

```text
cost_usd = (input_tokens / 1_000_000) × price_in_per_1M + (output_tokens / 1_000_000) × price_out_per_1M
```

- input_tokens — everything you send: system prompt + history + retrieved chunks + the user's message. Re-sent on every call.
- output_tokens — what the model writes. Typically 3–5× more expensive per token than input.
- The multiplier — prices are per million tokens, hence /1_000_000. For a single call the number looks like noise ($0.0002); multiply by your daily volume and it stops looking like noise.

Where beginners lose money: resending 4,000 tokens of retrieved context on all 8 agent iterations = 32,000 input tokens for one user question. Retrieval on the first turn only, plus caching, is often a 10× saving.

### Code block 12 — three figures that make the trade-offs visible

```python
# ----------------------------------------------------------------------------

# BLOCK 12 - Visualising retrieval quality, cost/latency, and context growth

# ----------------------------------------------------------------------------

def plot_similarity_heatmap() -> None:
"""Which document does each question actually retrieve? See it directly."""
queries = [
"How do I get a refund?",
"How long is shipping?",
"Do you support SSO login?",
"How do I cancel my subscription?",
]
docs = [
"Refunds are processed within 5 business days.",
"Standard shipping takes 3 to 5 business days.",
"Single sign-on (SSO) supports SAML 2.0 and OIDC.",
"Cancel your subscription from the billing page.",
"Support replies to emails within 24 hours.",
]

    emb = HashingEmbeddings()
    q_vecs = np.array(emb.embed_documents(queries))   # (4, 256)
    d_vecs = np.array(emb.embed_documents(docs))      # (5, 256)
    sims = q_vecs @ d_vecs.T                          # (4, 5) cosine similarity

    fig, ax = plt.subplots(figsize=(9, 4.5))
    im = ax.imshow(sims, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(len(docs)))
    ax.set_xticklabels([f"doc {i+1}" for i in range(len(docs))], fontsize=9)
    ax.set_yticks(range(len(queries)))
    ax.set_yticklabels([textwrap.shorten(q, 28, placeholder="...") for q in queries], fontsize=9)

    for i in range(len(queries)):
        for j in range(len(docs)):
            ax.text(j, i, f"{sims[i, j]:.2f}", ha="center", va="center",
                    fontsize=8, color="white" if sims[i, j] > 0.5 else "black")

    ax.set_title("Toy embedding: query (rows) x document (cols) cosine similarity")
    fig.colorbar(im, ax=ax, label="cosine similarity")
    fig.tight_layout()
    savefig(fig, "01_similarity_heatmap.png")
    plt.show()

def plot_cost_latency() -> None:
"""Same feature, three architectures. Compare money and wall-clock time."""
price_in, price_out = 0.15, 0.60 # USD per 1M tokens (illustrative)
base_ms, ms_per_out = 300, 8 # ~ per model call, per output token

    # (input_tokens, output_tokens) per model call
    scenarios = {
        "one-shot":        {"steps": [(900, 150)], "tool_ms": 0},
        "3-step LCEL":     {"steps": [(900, 120), (1200, 180), (1500, 120)], "tool_ms": 0},
        "agent + 2 tools": {"steps": [(900, 80), (1100, 60), (1300, 60), (1500, 140)], "tool_ms": 100},
    }

    names, cost_per_1k, latency_s = [], [], []
    for name, spec in scenarios.items():
        single = sum(i * price_in / 1e6 + o * price_out / 1e6 for i, o in spec["steps"])
        cost_per_1k.append(single * 1000)                       # scale to be visible
        latency_s.append(
            sum(base_ms + ms_per_out * o for i, o in spec["steps"]) / 1000
            + spec["tool_ms"] / 1000
        )
        names.append(name)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].bar(names, cost_per_1k, color="#4C72B0")
    axes[0].set_title("Cost per 1,000 requests (USD)")
    axes[1].bar(names, latency_s, color="#DD8452")
    axes[1].set_title("Latency per request (seconds)")
    for ax, values, fmt in ((axes[0], cost_per_1k, "${:.2f}"), (axes[1], latency_s, "{:.1f}s")):
        for rect, v in zip(ax.patches, values):
            ax.text(rect.get_x() + rect.get_width() / 2, v, fmt.format(v),
                    ha="center", va="bottom", fontsize=9)
        ax.grid(axis="y", alpha=0.3)
    fig.suptitle("Same feature, three architectures: always measure both axes")
    fig.tight_layout()
    savefig(fig, "02_cost_vs_latency.png")
    plt.show()

def plot_context_growth() -> None:
"""Why long chats get expensive - and what trimming does about it."""
turns, system_tokens, per_turn = 30, 150, 110
hard_cap, summary_tokens = 1200, 250

    unbounded, trimmed = [], []
    running = system_tokens
    for _ in range(turns):
        running += per_turn
        unbounded.append(running)

    running = system_tokens
    for _ in range(turns):
        running += per_turn
        if running > hard_cap:
            # SummarisationMiddleware behaviour: old turns collapse to a summary
            running = summary_tokens + per_turn
        trimmed.append(running)

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(range(1, turns + 1), unbounded, label="no trimming (grows forever)", color="#C44E52")
    ax.plot(range(1, turns + 1), trimmed, label="summarise when > cap", color="#55A868")
    ax.axhline(hard_cap, linestyle="--", color="grey", linewidth=1, label="context ceiling")
    ax.set_xlabel("conversation turn")
    ax.set_ylabel("input tokens sent to the model")
    ax.set_title("Input tokens per turn: unbounded history vs summarisation")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    savefig(fig, "03_context_growth.png")
    plt.show()

plot_similarity_heatmap()
plot_cost_latency()
plot_context_growth()
```

What to notice in each figure:

- Heatmap: the correct document is the darkest cell in each row — and the scores are low (~0.3) because a hashed bag-of-words sees no synonyms. With a trained embedding model those diagonals get much brighter. If you only look at one number in a RAG system, look at retrieval hit-rate, not at the final answer.
- Cost/latency: 4 model calls and 2 tools beat 3 chained calls on latency here but cost more — and the numbers are per 1,000 requests. This is why "use an agent" is an engineering decision, not a default.
- Context growth: without trimming, turn 30 costs ~3.5× turn 5, for zero added quality. The sawtooth is what SummarizationMiddleware buys you.

## 12. Putting it together

```python
# ----------------------------------------------------------------------------

# BLOCK 13 - main(): run every demo in dependency order

# ----------------------------------------------------------------------------

def main() -> None:
demo*messages() # block 3
demo_prompt_chain() # block 4
demo_parallel() # block 5
demo_structured() # block 6
demo_memory() # block 7
store, * = demo_retrieval() # block 8
demo_rag(store) # block 9
demo_tools() # block 10
demo_agent() # block 11
plot_similarity_heatmap() # block 12
plot_cost_latency()
plot_context_growth()
print("\nDone. Figures written to ./plots/")

if **name** == "**main**":
main()
```

Run it:

```powershell
python langchain_overview.py
```

You should see 11 console demos and three PNGs in ./plots/. No API key, no network, no cost.

### The one-line swap to a real model

Every demo above works with a real LLM by changing one constructor:

```python
# llm = KeywordFakeLLM(rules=[...]) # offline

llm = init_chat_model("gpt-4o-mini", model_provider="openai", temperature=0)
```

and for the agent:

```python
# agent = create_agent(model=ScriptedAgentLLM(...), tools=[get_weather], ...)

agent = create_agent(model="gpt-4o-mini", tools=[get_weather], system_prompt="...")
```

If that's genuinely all you change, the abstraction paid for itself. If it isn't, that's real information — your app was coupled to a fake.

## 13. When NOT to use LangChain

Honest engineering advice, because over-abstraction is a real cost:

Situation Better choice

- One prompt, one model, one response plain openai/anthropic SDK, ~10 lines
- You need every provider-specific knob (caching hints, logprobs, thinking budgets) native SDK; you'll fight the abstraction
- Latency budget is tight and you need a hand-tuned single call native SDK
- A binary you must ship with zero Python deps native SDK or a hosted API
- Your team is new to LLMs and the abstraction hides the failure modes start native, adopt LangChain at the second provider or the third chain
- Everything is a stateful multi-step workflow with retries and branching LangGraph directly — create_agent is LangGraph under the hood

Use LangChain when you have ≥2 of: multiple providers, retrieval + tools + structured output in one app, a need for uniform tracing/evals (LangSmith), or a team that must share one idiom.

## 14. Business use cases

Business problem Block it needs What "good" looks like

- Support ticket triage — route 40k tickets/day to billing/shipping/tech Structured output (7) + batch() p95 routing latency < 2s; <1% schema failures; audited categories
- Internal policy Q&A — "how many holiday days do I get in Germany?" RAG (9) + citations answers link the source paragraph; refuses when the doc isn't there
- Contract / invoice extraction — 500 PDFs → a table RAG-free, structured output + validation field-level accuracy target; human review queue for low confidence
- Sales email personalisation — 2k prospects Prompt template + batch() brand voice pinned via partial(); A/B tested on reply rate
- Ops copilot — "restart the staging cluster", "what's last night's error rate?" Tools + agent + HumanInTheLoopMiddleware every destructive action needs approval; full tool-call audit log
- Onboarding chatbot — multi-turn, remembers the employee Memory (8) + RAG (9) history capped; facts in a store, not in the prompt
- Regulated-industry assistant (health/finance) PIIMiddleware + guardrails + eval suite PII redacted before egress; refusal behaviour tested, not hoped for

The pattern across all seven: the LLM is one component in a system that has to be validated, budgeted, logged, and reversible. LangChain gives you the seams to put those in.

## 15. Common errors & fixes

Error / symptom Cause Fix

- ModuleNotFoundError: langchain.chains v0.2 import in a v1 install pip install langchain-classic then from langchain_classic.chains import ...
- ImportError: cannot import name 'create_react_agent' agent builder moved from langchain.agents import create_agent
- OpenAIError: api key must be set no OPENAI_API_KEY export OPENAI_API_KEY=... or set os.environ[...] before init_chat_model
- ValueError: model does not support tool calling wrong model family check the provider's tool-calling list, or use structured output instead
- Tool never gets called vague docstring / no trigger in prompt rewrite the docstring as "Use this when…", add an example turn
- ValidationError: priority ... less than or equal to 3 model returned out-of-range JSON good! keep the validation; add a retry with the error text fed back
- Agent loops 20 times then dies tool returns an exception string it can't use wrap_tool_call middleware returning a clean ToolMessage
- context_length_exceeded history + retrieved chunks > window trim/summarise, reduce k, shrink chunk_size
- Retrieval returns irrelevant chunks embedding model mismatch, or chunks too big same model for docs and queries; smaller chunks; add a reranker
- Bot hallucinates confidently no "answer only from context" rule; retrieval returned junk add the rule and inspect the retrieved text before blaming the model
- Costs 10× the estimate history + context re-sent on every agent iteration cache retrieval, summarise, cap iterations, cheaper model for easy steps
- Random results between runs temperature > 0 on extraction/classification temperature=0
- Secrets in prompts/traces user text pasted into logs or traced PIIMiddleware, scrub traces, don't log full prompts in prod

## 16. v1 migration cheat sheet + import cheat sheet

### What changed in v1 (the short version)

v0.2 habit v1 way

- langgraph.prebuilt.create_react_agent from langchain.agents import create_agent
- prompt= argument system_prompt=
- pre/post-model hooks middleware (before_model, after_model)
- LLMChain, ConversationChain LCEL prompt | model | parser (or langchain-classic)
- RetrievalQA RAG chain from block 9 (or langchain-classic)
- Retriever imports from langchain.retrievers langchain-classic.retrievers
- PromptedOutputParser / prompted structured output ToolStrategy / ProviderStrategy
- config["configurable"] for context context= argument on invoke
- Pydantic/dataclass agent state TypedDict (AgentState) only
- response.content only also response.content_blocks (provider-agnostic)
- Python 3.9 3.10+ (3.11+ on newer releases)

### Import cheat sheet — memorise these nine lines

```python
    from langchain.chat_models import init_chat_model # models
    from langchain.messages import HumanMessage, SystemMessage, AIMessage # messages
    from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
    from langchain_core.output_parsers import StrOutputParser, PydanticOutputParser
    from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda
    from langchain.tools import tool # tools
    from langchain.agents import create_agent # agents
    from langchain_core.vectorstores import InMemoryVectorStore # retrieval
    from langchain_text_splitters import RecursiveCharacterTextSplitter
```

## 17. Exercises

- Easy — swap the model. Replace KeywordFakeLLM in block 4 with init_chat_model("gpt-4o-mini"). Confirm the chain body did not change. That's the payoff of the abstraction.
- Easy — break the prompt. Delete the ("system", ...) message from block 9's rag_prompt. Ask "What is your CEO's salary?" Notice how the answer changes. Now you understand grounding.
- Medium — measure the chunk trade-off. In block 8, try chunk_size 80, 180, 400. For each, print the retrieved chunk for "How long do refunds take?" and count how many chunks contain half a sentence. Pick a winner and justify it.
- Medium — cap the agent. Add an iteration guard to block 11 (raise if len(messages) > 10) and print the loop count. Then reason about the worst-case input-token spend.
- Hard — add a tool + guardrail. Give the agent a send_email(to, body) tool that returns "SENT", then add HumanInTheLoopMiddleware on it. Explain in two sentences why this is not optional in production.
- Hard — build the eval set. Write 20 question/expected-answer pairs against HELP_CENTER, run the RAG chain, and score "did context contain the answer" and "did the reply match". Retrieval hit-rate first; answer quality second. This single exercise separates people who ship LLM features from people who demo them.

### Where to go next

- LangSmith — set LANGSMITH_TRACING=true and get a full trace of every step, token count and latency. Do this before you have a bug you can't explain.
- LangGraph — when create_agent isn't enough: explicit nodes, conditional edges, multi-agent hand-offs, durable checkpoints.
- Evaluation — build the eval set from exercise 6. Prompt changes without a regression suite are guesswork with a credit card attached.
- Caching — identical prompt prefixes are billable; prompt caching (OpenAI/Anthropic) and a semantic cache cut cost hard.
- Guardrails — input filtering, output validation, and refusal tests, especially for anything customer-facing.
