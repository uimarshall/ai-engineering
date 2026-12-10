# Transformers: Inputs, Tokenisation, Embeddings & Positional Encoding

**Goal of an LLM:** accurately predict the next token in a piece of text. Everything below is the _bottom of the stack_ – turning raw text into numbers that carry **meaning** and **position**.

**Pipeline:** `Text → Tokens → Token IDs → Embedding vectors → (+ Positional encoding) → Transformer blocks`

---

## 1. Tokenisation

![Tokenisation of a sentence](image-5.png)

**Notes**

- Before the model sees anything, text is split into **tokens** (pre-processing step called _tokenisation_).
- Example: `"The cat energetically chased the mouse because it was hungry."` → humans see 10 words; the model sees 12 tokens:
  `["The","cat","energet","ically","chased","the","mouse","because","it","was","hungry","."]`
- Tokens ≠ always words. `energetically` → `energet` + `ically`.
- **Why sub-words?** Keeps the vocabulary small. Storing every plural, tense, slang form would need millions of entries. Instead, reusable pieces (suffixes such as `-ically`, `-ing`, `-s`) are stored once and combined as needed.
- **Punctuation** (full stops, brackets, commas) gets its own tokens.
- A GPT-style vocabulary is roughly **50,000 tokens**.
- Common algorithms: **BPE** (Byte-Pair Encoding, GPT), **WordPiece** (BERT), **SentencePiece/Unigram** (T5, LLaMA). They learn the most frequent character/sub-word merges from a corpus.
- Each token is mapped to an integer **token ID** (its index in the vocabulary); that ID is what indexes the embedding matrix.
- Rare/unknown words are never "out of vocabulary" – they just break down into smaller pieces (down to single characters/bytes).
- Models are billed and limited by **tokens** (context window), not words; ~1 token ≈ ¾ of an English word.
- For the rest of this walkthrough, simplify to **1 word = 1 token**: `The cat chased the mouse`.

---

## 2. Embedding layer

![Empty embedding matrix](image-6.png)

**Notes**

- Neural networks need numbers, not strings. We need a rich numeric representation of each token: its **meaning**, **position**, and **relationship to other tokens**.
- The **embedding matrix** stores one column (vector) per vocabulary token:
  - columns = vocabulary (**50k+ tokens**)
  - rows = embedding dimensions (**~12k+ for GPT-3-scale models**; small models use 512–768).
- Like the feature vectors in the image-search engine: each number says how strongly the token expresses some feature.
- **Learned during training:** starts as random numbers; backpropagation updates them whenever next-token prediction is wrong, so useful values emerge.
- Shape: `vocab_size × d_model`. Looking up a token = selecting its column by token ID (a table lookup, no arithmetic).

![Trained embeddings for the example sentence](image-8.png)

**Notes (trained embeddings, simplified)**

- Illustrative features on the left (`animal`, `predator`, `grammar helper`, `computer accessory`, `action`). In reality dimensions are **abstract** and not human-interpretable.
- **`the`** appears twice and has _identical_ vectors both times (e.g. `0.95` on _grammar helper_, negative elsewhere). At this stage the embedding is **context-free** – same token, same vector, wherever it occurs. Context is added later by self-attention.
- **`cat`**: high `animal` (0.89) and `predator` (0.77).
- **`chased`**: high `action` (0.88); a little `grammar helper` (0.41).

![mouse is high on both animal and computer accessory](image-7.png)

**Notes**

- **`mouse`** scores high on **both** `animal` (0.87) and `computer accessory` (0.81), with a modest `predator` (0.31): one token, two meanings (polysemy). The model saw both contexts in training, so the vector holds both. Self-attention later uses surrounding words (`cat`, `chased`) to disambiguate.
- **Key takeaway:** the embedding matrix = a stored vector per vocabulary token, learned in training, capturing how the token relates to abstract features.

---

## 3. Vector arithmetic: meaning lives in geometry

![Father, Mother, Brother, Sister in 3D space](image-9.png)

**Notes**

- Embeddings are points in high-dimensional space; here a 3-D toy (x, y, z).
- `Father − Mother` gives a **direction vector** representing the difference between the two words (a _gender_ direction). Adding that direction to `Brother` lands near `Sister`.
  - Classic example: `king − man + woman ≈ queen`.
- The dotted arrow in the diagram is labelled "parent": the offset between the Father/Mother pair is roughly parallel to the offset between Brother/Sister, and other directions encode other concepts (e.g. parent vs. sibling).
- So the model isn't memorising words; it learns **relationships and categories** encoded as directions and distances.
- **Similarity** between tokens is typically measured with **cosine similarity** (angle between vectors) or dot product – the same dot-product idea reused in self-attention.

---

## 4. Why we need positional encoding

- **RNN:** processes tokens _sequentially_ (one at a time) → order is built in, but slow and hard to parallelise.
- **Transformer:** processes all tokens **in parallel** (one batch) → fast and scalable, but **order information is lost**. Without it, the model treats the input as a _bag of words_:
  - `The cat chased the mouse` ≠ `The mouse chased the cat`.
- Fix: **manually inject position** by adding a positional matrix to the embeddings.

---

## 5. Positional encoding matrix

![Embedding matrix next to positional matrix](image-10.png)

**Notes**

- Left: token embedding matrix (the, cat, chased, the, mouse). Right: **positional matrix** (pos.1 … pos.5) with the **same shape** (`d_model × sequence_length`) so the two can be added element-wise.
- Positional values are **not learned** (in the original Transformer); they are computed from fixed formulas.
- Because `the` occurs at positions 1 and 4, adding different position vectors makes the two `the` vectors **different** afterwards.

![Sine/cosine waves per dimension](image-11.png)

**Notes (sine/cosine waves)**

- Each embedding dimension gets its own **sine or cosine wave** at a different frequency (d1…d4 in the plot; x-axis = token position, y-axis = value in [-1, 1]).
- Fast-changing dimensions distinguish neighbouring positions; slow-changing ones distinguish far-apart positions – like the hands of a clock (seconds, minutes, hours).
- Result: every position gets a **unique combination** of values, and the model can infer both **absolute position** (1st vs 12th) and **relative distance** between tokens.
- Formula (original "Attention Is All You Need"):
  - `PE(pos, 2i)   = sin(pos / 10000^(2i / d_model))`
  - `PE(pos, 2i+1) = cos(pos / 10000^(2i / d_model))`
- Benefits: no extra parameters, and can in principle extrapolate to longer sequences than seen in training.
- Modern alternatives: **learned positional embeddings** (GPT-2), **RoPE** rotary embeddings (LLaMA), **ALiBi** attention biases. Same goal, different mechanism.

---

## 6. Combining: embedding + position

![Embeddings plus positional encoding equals the input matrix](image-12.png)

**Notes**

- Element-wise addition: `input = token_embedding + positional_encoding`.
  - e.g. `the` (pos 1): `-0.79 + 0.84 = 0.05`; `cat` (pos 2): `0.89 + 0.91 = 1.80`.
  - The two `the` columns now differ: `0.05` vs `-1.55` (first value).
- The resulting matrix carries **meaning + position** and is what is passed into the **Transformer block** (self-attention → feed-forward, repeated e.g. 96× in GPT-3).
- Addition (not concatenation) keeps the dimension at `d_model`, so later layer sizes stay constant.

---

## Summary cheat-sheet

| Step                | What happens                     | Learned?                          | Output shape        |
| ------------------- | -------------------------------- | --------------------------------- | ------------------- |
| Tokenisation        | Text → sub-word tokens → IDs     | Vocabulary built before training  | `seq_len` ints      |
| Embedding           | ID → vector via lookup in matrix | Yes                               | `seq_len × d_model` |
| Positional encoding | Add sin/cos position vectors     | No (original); yes in some models | `seq_len × d_model` |
| Sum                 | Embedding + position             | –                                 | `seq_len × d_model` |

**Key ideas to remember**

1. Models operate on **tokens**, not words.
2. Embeddings turn tokens into **learned vectors**; geometry in that space encodes meaning.
3. Embeddings at this stage are **context-free** (same token = same vector); context comes from self-attention next.
4. Transformers see everything **in parallel**, so **positional encoding** is required to retain word order.

**Next:** the Transformer block – self-attention (queries, keys, values) and the feed-forward network.
