# Transformers: End-to-End Summary

These notes describe a **decoder-only, GPT-style transformer** trained to
predict the next token. Other transformer architectures, such as encoders and
encoder-decoders, use attention differently.

## 1. From text to the next token

For the prompt **"She packed her bags for the corporate"**, the model follows
this simplified path:

1. **Tokenization:** A tokenizer converts text into token IDs. A token may be a
   word, part of a word, punctuation, or another text fragment.
2. **Embedding and position:** Token IDs are mapped to learned vectors.
   Positional information tells the model about token order. Some models add
   positional embeddings; others incorporate position within attention.
3. **Transformer blocks:** A stack of blocks repeatedly applies causal
   self-attention and a feed-forward network. Attention mixes information
   across permitted positions, while the feed-forward network independently
   transforms the vector at each position. Residual connections and
   normalization help information and gradients flow through the stack.
4. **Output projection:** At inference, the final hidden state at the last
   prompt position is projected to one score, or **logit**, per vocabulary
   token. Depending on the architecture, a final normalization may come first.
5. **Softmax and decoding:** Softmax converts the logits into a probability
   distribution. A decoding strategy selects a token, which is appended to
   the sequence. The model repeats the process until a stopping condition.

Softmax includes both exponentiation and normalization: for logit `z_i`,
`P(i) = exp(z_i) / sum_j exp(z_j)`. Greedy decoding chooses the highest
logit; sampling instead draws from a probability distribution, potentially
modified by settings such as temperature or top-p.

**Causal** attention means a position can attend to itself and earlier
positions, but not future tokens. During training, predictions for many
positions can be computed in parallel with a causal mask. During generation,
new tokens are chosen sequentially; implementations often cache attention
keys and values to reduce repeated computation.

## 2. Single-head self-attention

![Single attention head producing a smaller context-enriched vector and projecting it back to the original width](image-4.png)

The diagram traces one token position, but attention also needs the vectors
for the other permitted positions. For each position, learned projections
create a **query** (`Q`), **key** (`K`), and **value** (`V`):

- The query describes what the current position may look for.
- A key helps determine how relevant a position is to that query.
- A value contains information that can be combined into the output.

These are useful intuitions, not literal words or guaranteed semantic labels.
For the whole sequence, the single-head calculation is:

```text
Q = X W_Q    K = X W_K    V = X W_V
head = softmax(Q K^T / sqrt(d_k) + causal_mask) V
```

`X` contains the input vectors, `d_k` is the query/key dimension, and the mask
excludes future positions. The dot products compare queries with keys;
scaling helps keep scores from becoming excessively large. Softmax
normalizes each query's allowed scores into attention weights. Multiplying
those weights by `V` forms a weighted combination of value vectors for each
position.

The figure illustrates a five-component input and a three-component head
output. A learned output projection can map that result back to the model's
width so it can be combined with the residual stream. A head need not have
this exact size; the diagram is illustrative.

## 3. Multi-head attention

![Three attention heads process the same input in parallel, concatenate their outputs, and project them back to the model width](image-5.png)

Multi-head attention applies multiple learned query, key, and value
projections to the same input. Each head computes its own attention-weighted
output. The head outputs for each position are concatenated and then passed
through a learned output projection:

```text
head_i = Attention(X W_Q_i, X W_K_i, X W_V_i)
MultiHead(X) = Concat(head_1, ..., head_h) W_O
```

In the illustration, three heads each produce a three-component vector;
concatenating them yields nine components, which are projected back to five.
In common implementations, head widths are chosen so their concatenated width
already equals the model width, but the output projection still mixes the
heads' features. Efficient implementations may pack the separate
projections into larger matrices.

Multiple heads allow the model to learn different patterns or relationships
in parallel. A head might be associated with a particular positional or
linguistic pattern, but fixed roles such as "tone head" or "verb head" are
not guaranteed. The number of heads, layers, and hidden dimensions varies
by model.

## 4. Context window and scale

- **Vocabulary size** is the number of token IDs the model can predict;
  **hidden width** is the number of components in a model vector; **context
  window** is the maximum sequence length the model can process under its
  configured limit. These are different quantities.
- The small vectors and few vocabulary options in the tutorial are teaching
  examples. Real models can have thousands of hidden dimensions, tens or
  hundreds of thousands of vocabulary tokens, and context windows ranging
  from thousands to hundreds of thousands of tokens or more.
- The input sequence may contain system or developer instructions, conversation
  history, user text, retrieved material, and tool results, depending on the
  application. These share the available context budget with generated
  tokens. Not every application includes all of them.
- A model only conditions on information actually provided in its current
  context and on patterns encoded in its learned parameters. It does not
  automatically retain the entire conversation outside that context;
  applications may truncate, summarize, or retrieve earlier material.
- A large context window does not guarantee equally reliable use of every
  detail, and a model can still produce plausible but incorrect text.

## 5. Training with next-token loss

![Cross-entropy example in which the target token hungry receives a predicted probability of five percent](image-6.png)

Suppose the training text is **"The cat ate the mouse because it was
hungry"**. At the position after **"was"**, the observed next token is
**"hungry"**, assuming it is one token in this illustrative tokenizer. The
model predicts probabilities for the vocabulary from the preceding context.
The diagram assigns `hungry` a probability of `0.05`.

With a one-hot target, cross-entropy for this position is the negative
natural logarithm of the probability assigned to the observed token:

```text
loss = -ln(P(observed next token | preceding tokens))
     = -ln(0.05)
     = 2.9957
```

The green **100%** represents the training label for this example, not a
claim that other continuations are impossible. A higher probability for the
observed token produces a smaller loss: for example, `-ln(0.5)` is about
`0.6931`. Training typically averages loss over many valid token positions
and sequences; a causal mask prevents a position from seeing its target.

Backpropagation computes gradients of the loss through the output head,
transformer blocks, and embeddings. An optimizer uses those gradients to
update the trainable parameters over many batches. Parameters are often
randomly initialized, but initialization and training methods vary; training
does not guarantee a global optimum or the lowest possible loss.

After training, model weights can be saved and used without updates during
ordinary inference. They can also be updated later through fine-tuning or
other training. The model generates from learned probabilities; it does not
look up a guaranteed correct next word.

For a closer look at logits and decoding, see
[Transformer outputs and prediction](Transformers_Outputs_And_Prediction.md).
