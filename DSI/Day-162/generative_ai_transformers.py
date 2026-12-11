"""
generative_ai_examples.py
=========================
Practical, beginner-friendly examples of Generative AI & Transformer concepts.
Each function is a self-contained demo. Run with:  python generative_ai_examples.py

Dependencies (all optional - examples degrade gracefully):
  pip install numpy                       (examples 3, 4, 5, 6)
  pip install openai                      (examples 1, 2; needs OPENAI_API_KEY env var)
  pip install transformers torch          (example 7; downloads ~500 MB gpt2 model on first run)
  pip install torch                       (example 8)
"""

import json  # built-in library for parsing/serializing JSON data
import os  # built-in library for reading environment variables (like API keys)
import random  # built-in library for randomness (seeding our tiny model demo)


# ----------------------------------------------------------------------
# Example 1: Hello, Generative AI — calling a hosted LLM API
# ----------------------------------------------------------------------
def example1_llm_api():
    """Send a prompt to a hosted model and see how temperature changes output."""
    try:
        from openai import OpenAI  # import the official OpenAI Python client
    except ImportError:
        print("Example 1 skipped: run 'pip install openai' first.\n")
        return

    # Read the secret API key from an environment variable (never hardcode keys!)
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Example 1 skipped: set the OPENAI_API_KEY environment variable.\n")
        return

    client = OpenAI(api_key=api_key)  # create a client object to talk to the API

    # The "messages" format: a list of roles — system sets behavior, user asks.
    messages = [
        {"role": "system", "content": "You are a helpful teacher for beginners."},
        {"role": "user", "content": "Explain what an LLM is in two short sentences."},
    ]

    # Temperature 0 = deterministic (same answer every time, best for facts)
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # a small, cheap, fast hosted model
        messages=messages,  # the conversation so far
        temperature=0.0,  # low randomness => predictable, factual answer
    )
    print("temperature=0.0 :", response.choices[0].message.content)

    # Temperature 1.0 = maximum creativity (varied answers each run)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        temperature=1.0,  # high randomness => creative, varied answer
    )
    print("temperature=1.0 :", response.choices[0].message.content, "\n")


# ----------------------------------------------------------------------
# Example 2: Structured extraction — text in, JSON out
# ----------------------------------------------------------------------
def example2_structured_extraction():
    """Turn messy unstructured text into clean, machine-readable JSON."""
    try:
        from openai import OpenAI
    except ImportError:
        print("Example 2 skipped: run 'pip install openai' first.\n")
        return

    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Example 2 skipped: set the OPENAI_API_KEY environment variable.\n")
        return

    client = OpenAI(api_key=api_key)

    # Simulated raw input a business might actually receive:
    email = """Hi team, this is Sara from Acme Corp. We got the invoice #4471
    for $3,200 dated March 3rd but the delivery was missing 2 crates, so we
    can only release payment for $2,850 for now. Please advise. - Sara"""

    # Ask the model to act as an extractor; structured output is easy to validate
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": "Extract information as JSON with keys: name, company, invoice_id, "
                "invoice_amount_usd, disputed_amount_usd, issue.",
            },
            {"role": "user", "content": email},
        ],
        response_format={"type": "json_object"},  # force valid JSON output
        temperature=0.0,  # extraction must be exact
    )

    data = json.loads(response.choices[0].message.content)  # parse JSON string -> dict
    print("Extracted JSON:", json.dumps(data, indent=2), "\n")


# ----------------------------------------------------------------------
# Example 3: Mini-RAG — chat with your own documents (pure numpy)
# ----------------------------------------------------------------------
def example3_mini_rag():
    """Retrieval-Augmented Generation without any AI library.

    Idea: 1) split a document into chunks
          2) turn each chunk into a small 'embedding' vector (a bag-of-words count)
          3) find chunks most similar to the user's question (cosine similarity)
          4) paste those chunks into the prompt for the model
    """
    try:
        import numpy as np  # numpy = fast numerical arrays (our vector toolkit)
    except ImportError:
        print("Example 3 skipped: run 'pip install numpy' first.\n")
        return

    # A tiny pretend "company knowledge base"
    document = """Acme Corp offers a 30-day money-back guarantee on all products.
    Refunds are processed within 5 business days to the original payment method.
    The Pro subscription costs 19 dollars per month and includes priority support.
    Free shipping applies to orders over 50 dollars in the continental US."""

    # STEP 1: split the document into overlapping sentence chunks
    sentences = [
        s.strip() for s in document.split(".") if s.strip()
    ]  # drop empty parts
    chunk_size = 2  # each chunk = 2 sentences
    chunks = [
        ". ".join(sentences[i : i + chunk_size])  # build each chunk
        for i in range(0, len(sentences), chunk_size)
    ]

    # STEP 2: build a vocabulary and encode each chunk as a word-count vector
    vocab = sorted(
        set(
            w.lower().strip(".,$")  # lowercase, clean punctuation
            for s in chunks
            for w in s.split()
        )
    )

    def embed(text):
        words = text.lower().split()  # tokenize by whitespace
        return np.array([words.count(v) for v in vocab], dtype=float)  # count vector

    chunk_vectors = np.array([embed(c) for c in chunks])  # one vector per chunk

    def cosine_similarity(a, b):
        """Return 1.0 for identical direction, 0.0 for unrelated vectors."""
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))

    # STEP 3: the user asks a question; retrieve the most relevant chunk(s)
    question = "How much does the Pro subscription cost?"
    q_vec = embed(question)  # embed the question too
    scores = [cosine_similarity(q_vec, cv) for cv in chunk_vectors]  # rank chunks
    best = chunks[int(np.argmax(scores))]  # pick the most similar chunk

    # STEP 4: in a real app you'd now send 'best' inside the LLM prompt.
    print("Question :", question)
    print("Retrieved:", best.strip() + ".")
    print("(In production: inject this chunk into the LLM prompt as context.)\n")


# ----------------------------------------------------------------------
# Example 4: Word arithmetic with embeddings — king - man + woman ~ queen
# ----------------------------------------------------------------------
def example4_word_arithmetic():
    """Vector arithmetic on meaning, using a toy embedding table."""
    try:
        import numpy as np
    except ImportError:
        print("Example 4 skipped: run 'pip install numpy' first.\n")
        return

    # Hand-made tiny vectors (stand-ins for real 1000-dimension embeddings).
    # Each dimension loosely represents a concept: [royalty, gender, ...]
    embeddings = {
        "king": np.array([0.9, 0.0, 0.8]),
        "man": np.array([0.0, 0.9, 0.5]),
        "woman": np.array([0.0, -0.9, 0.8]),
        "queen": np.array([0.9, -0.9, 0.8]),
        "apple": np.array([-0.9, 0.1, -0.8]),
    }

    # The famous analogy: king - man + woman should land near 'queen'
    result = embeddings["king"] - embeddings["man"] + embeddings["woman"]

    def nearest(vec):
        """Return the word whose embedding is closest to vec (cosine similarity)."""
        words = list(embeddings)
        sims = [
            float(
                np.dot(vec, embeddings[w])
                / (np.linalg.norm(vec) * np.linalg.norm(embeddings[w]) + 1e-9)
            )
            for w in words
        ]
        return words[int(np.argmax(sims))]

    print("king - man + woman =", result, "-> nearest word:", nearest(result), "\n")


# ----------------------------------------------------------------------
# Example 5: A tiny generative model trained from scratch (numpy only)
# ----------------------------------------------------------------------
def example5_tiny_generative_model():
    """Train a character-level bigram model on any text file and generate text.

    This IS generative AI in miniature: learn P(next character | previous
    character) from data, then sample from it to create new text.
    """
    try:
        import numpy as np
    except ImportError:
        print("Example 5 skipped: run 'pip install numpy' first.\n")
        return

    text = (
        "to be or not to be that is the question whether tis nobler "
        "in the mind to suffer the slings and arrows of outrageous fortune "
        "to be or not to be"
    )  # small built-in corpus

    chars = sorted(set(text))  # the alphabet of our corpus
    char_to_ix = {c: i for i, c in enumerate(chars)}  # map char -> row number
    ix_to_char = {i: c for c, i in char_to_ix.items()}  # map row number -> char

    # Count how often each character follows each other character
    counts = np.ones((len(chars), len(chars)))  # +1 smoothing so nothing is impossible
    for a, b in zip(text, text[1:]):  # slide over adjacent pairs
        counts[char_to_ix[a], char_to_ix[b]] += 1  # count the transition a -> b
    probs = counts / counts.sum(
        axis=1, keepdims=True
    )  # normalize rows into probabilities

    random.seed(42)  # reproducible randomness
    start = "t"  # seed character to start from
    out = start
    for _ in range(80):  # generate 80 characters
        row = probs[char_to_ix[out[-1]]]  # distribution for next char
        next_ix = np.random.choice(len(chars), p=row)  # sample one char from it
        out += ix_to_char[next_ix]  # append and continue
    print("Generated text:\n", out, "\n")


# ----------------------------------------------------------------------
# Example 6: Self-attention from scratch (numpy only) — the heart of the Transformer
# ----------------------------------------------------------------------
def example6_self_attention():
    """Implement scaled dot-product self-attention: Attention = softmax(QK^T/sqrt(d)) V.

    No training, no downloads: we hand-set tiny Q/K/V vectors so the attention
    pattern is interpretable, then print WHO attends to WHOM.
    """
    try:
        import numpy as np  # numpy = fast numerical arrays (our vector toolkit)
    except ImportError:
        print("Example 6 skipped: run 'pip install numpy' first.\n")
        return

    sentence = "the cat sat on the mat"  # a simple test sentence
    tokens = sentence.split()  # split into words (toy tokenizer)
    n = len(tokens)  # number of tokens (6)
    d = 4  # embedding dimension (kept tiny)

    rng = np.random.default_rng(0)  # seeded random number generator
    # In a real model these are LEARNED. Here they are random so the demo runs anywhere.
    X = rng.normal(size=(n, d))  # X = input embeddings, one vector per token
    W_q = rng.normal(size=(d, d))  # learned weight matrix projecting X -> Q
    W_k = rng.normal(size=(d, d))  # learned weight matrix projecting X -> K
    W_v = rng.normal(size=(d, d))  # learned weight matrix projecting X -> V

    Q = X @ W_q  # Queries:  "what am I looking for?"
    K = X @ W_k  # Keys:     "what do I contain?"
    V = X @ W_v  # Values:   "what info do I carry?"

    scores = Q @ K.T  # pairwise match Q_i . K_j for all i, j
    scores = scores / np.sqrt(d)  # scale by sqrt(d_k) — keeps softmax stable
    # causal mask (like GPT): a token may NOT look at future tokens.
    # We fill the upper triangle (j > i) with -inf so softmax gives it weight 0.
    mask = np.triu(
        np.ones((n, n), dtype=bool), k=1
    )  # True where j > i (future positions)
    scores = np.where(mask, -np.inf, scores)  # hide the future from every token

    def softmax(x):
        """Turn a row of scores into probabilities that sum to 1."""
        x = x - x.max()  # subtract max for numerical stability
        e = np.exp(x)  # exponentiate each score
        return e / e.sum()  # normalize so they sum to 1

    attn = np.apply_along_axis(softmax, 1, scores)  # attention weights, shape (n, n)
    out = attn @ V  # mix Value vectors by attention weights

    print("Self-attention on:", sentence)
    for i, tok in enumerate(tokens):  # for each token...
        weights = ", ".join(
            f"{tokens[j]}={attn[i, j]:.2f}"  # ...show its attention spread
            for j in range(i + 1)
        )  # only past + itself (causal)
        print(f"  '{tok:>3}' attends -> {weights}")
    print("Output shape (tokens x dim):", out.shape, "\n")


# ----------------------------------------------------------------------
# Example 7: Generate text with a real pretrained transformer (GPT-2)
# ----------------------------------------------------------------------
def example7_pretrained_transformer():
    """Load OpenAI's small gpt2 model via Hugging Face and generate with sampling knobs."""
    try:
        import torch  # PyTorch = the deep-learning framework
        from transformers import pipeline  # high-level HF API: load model + tokenizer
    except ImportError:
        print("Example 7 skipped: run 'pip install transformers torch' first.\n")
        return

    # 'text-generation' pipeline: tokenizes, runs the model, detokenizes for you.
    # The first call downloads ~500 MB; later runs load from local cache.
    gen = pipeline("text-generation", model="gpt2")

    prompt = "The transformer architecture changed machine learning because"
    print("Prompt:", prompt)

    for temp in (0.2, 0.9):  # low = focused, high = creative
        out = gen(
            prompt,
            max_new_tokens=40,  # generate 40 new tokens
            temperature=temp,
            top_p=0.9,  # sample from nucleus (top 90% mass)
            do_sample=True,
            pad_token_id=50256,
        )[0]
        print(f"  temperature={temp}: {out['generated_text']!r}")
    print()


# ----------------------------------------------------------------------
# Example 8: Train a miniature GPT-style transformer (PyTorch, ~80 lines)
# ----------------------------------------------------------------------
def example8_train_tiny_transformer():
    """Train a tiny decoder-only transformer to predict the next character.

    Same recipe as the big models: embedding + positional encoding + causal
    multi-head attention + feed-forward + next-token cross-entropy loss.
    Runs on CPU in seconds.
    """
    try:
        import torch  # deep-learning framework
        import torch.nn as nn  # neural-network building blocks
        import torch.nn.functional as F  # loss functions & softmax helpers
    except ImportError:
        print("Example 8 skipped: run 'pip install torch' first.\n")
        return

    torch.manual_seed(42)  # reproducible randomness
    text = (
        "to be or not to be that is the question " * 20
        + "frailty thy name is woman " * 20
    )  # tiny repetitive corpus to memorize
    chars = sorted(set(text))  # the alphabet of our corpus
    vocab = len(chars)  # vocabulary size (~30)
    c2i = {c: i for i, c in enumerate(chars)}  # char -> integer id
    i2c = {i: c for c, i in c2i.items()}  # integer id -> char
    data = torch.tensor([c2i[c] for c in text])  # whole corpus as a tensor of ids

    class TinyTransformer(nn.Module):  # our model, a PyTorch module
        def __init__(self, vocab, d=64, heads=4, layers=2, max_len=64):
            super().__init__()  # initialize the parent nn.Module
            self.tok = nn.Embedding(vocab, d)  # token embeddings (learned lookup table)
            self.pos = nn.Embedding(
                max_len, d
            )  # positional embeddings (learned, simpler than sin/cos)
            layer = nn.TransformerEncoderLayer(  # one Transformer block:
                d,
                heads,
                dim_feedforward=4 * d,  # d model dim, heads, MLP 4x wider
                batch_first=True,
                dropout=0.0,
            )  # batch_first = (batch, seq, dim) layout
            self.blocks = nn.TransformerEncoder(layer, layers)  # stack `layers` blocks
            self.head = nn.Linear(d, vocab)  # project to vocabulary logits

        def forward(self, x):
            """x: (batch, seq) token ids -> (batch, seq, vocab) next-token logits."""
            b, t = x.shape  # batch size and sequence length
            pos = torch.arange(t)  # positions 0..t-1
            h = self.tok(x) + self.pos(pos)  # add token + position info
            causal = torch.triu(torch.ones(t, t, dtype=torch.bool), 1)  # True = future
            h = self.blocks(h, mask=causal)  # run blocks, hiding the future
            return self.head(h)  # logits over the vocabulary

    model = TinyTransformer(vocab)  # build the model
    opt = torch.optim.AdamW(
        model.parameters(), lr=1e-3
    )  # the optimizer (adaptive gradient descent)
    chunk = 32  # context length: 32-char windows

    model.train()  # put model in training mode
    for step in range(300):  # 300 gradient steps is plenty here
        ix = torch.randint(0, len(data) - chunk - 1, (16,))  # pick 16 random windows
        x = torch.stack([data[i : i + chunk] for i in ix])  # inputs = chars [0..31]
        y = torch.stack(
            [data[i + 1 : i + chunk + 1] for i in ix]
        )  # targets = next chars [1..32]
        logits = model(x)  # forward pass: predict next char at each spot
        loss = F.cross_entropy(
            logits.reshape(-1, vocab), y.reshape(-1)
        )  # next-token error
        opt.zero_grad()  # clear old gradients
        loss.backward()  # backprop: compute gradient of loss
        opt.step()  # update weights to reduce loss
        if step % 100 == 0:  # log progress every 100 steps
            print(f"  step {step:3d}  loss {loss.item():.4f}")

    model.eval()  # switch to evaluation (inference) mode
    ctx = "to be or not"  # prompt to start generation from
    ids = torch.tensor([[c2i[c] for c in ctx]])  # tokenize the prompt
    with torch.no_grad():  # no gradients needed for generation
        for _ in range(60):  # generate 60 characters
            logits = model(ids[:, -64:])  # forward pass on the recent context
            nxt = logits[0, -1].argmax()  # greedy: pick the most likely next char
            ids = torch.cat([ids, nxt.view(1, 1)], dim=1)  # append it to the sequence
    print("  generated:", "".join(i2c[int(i)] for i in ids[0]), "\n")


# ----------------------------------------------------------------------
# Main: run every example in order
# ----------------------------------------------------------------------
if __name__ == "__main__":  # only run demos when file executed directly
    example1_llm_api()  # call a hosted LLM API (needs OPENAI_API_KEY)
    example2_structured_extraction()  # text -> JSON extraction (needs OPENAI_API_KEY)
    example3_mini_rag()  # retrieval-augmented generation, no API needed
    example4_word_arithmetic()  # vector arithmetic on word meanings
    example5_tiny_generative_model()  # train a miniature generative model
    example6_self_attention()  # self-attention from scratch (numpy)
    example7_pretrained_transformer()  # generate with real GPT-2 (HF transformers)
    example8_train_tiny_transformer()  # train a tiny GPT-style transformer
