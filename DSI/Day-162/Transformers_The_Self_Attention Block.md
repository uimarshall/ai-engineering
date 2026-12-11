# Transformers: Self-Attention and the Feed-Forward Block

These notes follow the diagrams below and focus on a **decoder-only language model**, such as a GPT-style model. The diagrams use words as tokens for illustration; actual tokenizers may split a word into several tokens.

## 1. Where the transformer block fits

![A language model pipeline highlighting the repeated self-attention and feed-forward block](image.png)

Input text is tokenized, and token IDs are mapped to learned embedding vectors. The model also incorporates position information so that order matters. Some architectures add positional embeddings as shown; others incorporate position differently, for example through rotary position embeddings.

Each transformer block updates the sequence of vectors using:

1. **Self-attention:** each position gathers information from permitted positions in the sequence.
2. **Feed-forward network (FFN):** the same small neural network transforms each position's representation independently.

Blocks are stacked, allowing information to be mixed and transformed repeatedly. GPT-2's smallest model has 12 blocks, while the largest published GPT-3 model has 96; depth varies by model. The final vectors are projected into vocabulary scores to predict subsequent tokens.

## 2. Self-attention: context changes the representation

![Arrows illustrate relationships between tokens in the sentence she packed her bags for the](image-1.png)

Consider **"She packed her bags for the ..."**. To predict what comes next, the model can use the context represented by earlier positions. Words such as "packed" and "bags" may suggest "trip", but many continuations are possible. Adding "corporate" might make "conference" more plausible; earlier references to "the beach" might favor "holiday". These are illustrative possibilities, not guaranteed model outputs.

Self-attention computes a context-dependent representation for each position by combining information from other allowed positions, including itself. Attention weights depend on the input, the layer, and the attention head.

> **Causal masking matters:** In a decoder-only model, a position can attend to itself and earlier positions, **not future positions**. Encoder-style bidirectional attention can allow both directions. The unrestricted arrows and tables in some of these diagrams illustrate general attention, not a valid causal attention pattern.

### Reading an attention matrix

![A sample attention matrix with the row for the highlighted](image-2.png)

Rows represent **query positions** and columns represent **key/value positions**. For the last token "the", the pictured row gives illustrative weights of 0.05 for "she", 0.30 for "packed", 0.05 for "her", 0.35 for "bags", 0.15 for "for", and 0.10 for "the". The row sums to 1; each weight controls how much the corresponding value vector contributes to that query's output.

These numbers are **attention weights after softmax**, not raw attention scores. They are hypothetical and should not be interpreted as measured model behavior or a complete explanation of the model's prediction.

![An illustrative matrix showing attention weights for every token](image-3.png)

The full matrix shows one row per query and one column per key. In causal attention, entries above the diagonal, where a query would look ahead, must instead be masked to zero after softmax. The diagonal is allowed. The unmasked example in the image is therefore not a valid causal attention matrix.

## 3. Queries, keys, and values

![A basketball coach analogy for queries, keys, values, and attention weights](image-4.png)

Think of a coach seeking advice from players:

- The **query** describes what the coach is looking for.
- A player's **key** describes the kind of contribution they can offer.
- The player's **value** is the actual report they provide.
- The coach gives each report a **weight** based on how well the corresponding key matches the query, then combines the reports.

In the diagram, the weights 45%, 25%, 25%, and 5% add to 100%. This analogy is only a way to build intuition: actual queries, keys, and values are learned numerical vectors, not written questions or reports.

![Hypothetical query, key, and value descriptions for tokens in a sentence](image-5.png)

The diagram imagines a query for "the" and possible keys and values for the sentence "She packed her bags for the corporate". For example, "corporate" is described as offering a category for a following noun. The model does not explicitly write these descriptions; learned vectors encode information in ways that need not correspond to human-readable labels.

**Important:** In a causal model, "the" cannot attend to the later token "corporate". The diagram's comparison is a valid illustration of **unmasked** attention. For next-token prediction after "corporate", the relevant final position is "corporate", whose query can attend to all the preceding tokens and itself.

## 4. Creating the Q, K, and V vectors

![The input vector for the and a learned query projection matrix](image-6.png)

For each token representation `x`, the block applies learned linear projections:

```text
q = x W_Q       k = x W_K       v = x W_V
```

Here `x` is treated as a row vector. The projection matrices are learned during training and shared across positions within a given layer and head, rather than being specific to a particular token. Different layers and heads have their own learned projections. Biases, when present, are omitted from this simplified notation.

At the first block, `x` comes from the embedding/position stage; in later blocks it is the representation produced by the preceding block. During ordinary inference, learned parameters are fixed, but Q, K, and V change with the input.

![Matrix multiplication produces individual components of the query vector](image-7.png)

In this example, a 5-dimensional input multiplied by a `5 x 3` query matrix gives a 3-dimensional query. Each output component is the dot product of the input vector with one column of the matrix. The same process with `W_K` and `W_V` produces key and value vectors.

![A value projection for the token she](image-8.png)

The diagram illustrates the value projection, although its displayed third output is not quite consistent with the displayed inputs: their dot product is approximately **0.0195**, or **0.020** rounded to three decimal places, rather than 0.021. The numbers are illustrative.

## 5. From scores to attention weights

![The query for the compared with key vectors for bags and corporate](image-9.png)

For a query position `i` and a key position `j`, the raw score is their dot product:

```text
score(i, j) = q_i . k_j
```

A higher score means a stronger match **relative to other allowed keys for that query**. It is not yet a probability, and a high score does not necessarily mean the two tokens influence each other symmetrically.

The example vectors shown for "the" and "bags" give approximately **-0.044**, not the displayed 0.032. The "corporate" comparison is approximately 1.397, close to the displayed 1.398. The following tables use the diagram's illustrative scores; they should not be treated as a numerically consistent continuation of every earlier vector.

![Raw attention scores for the query the against all keys](image-10.png)

Repeat the dot product against each allowed key to form a row of scores. For a sequence of `n` positions, the score matrix has shape `n x n`, with one row per query. In decoder-only attention, mask scores for future positions before softmax.

![Scaling, exponentiation, and normalization of the attention scores](image-11.png)

For each row:

1. Divide the scores by `sqrt(d_k)`, where `d_k` is the query/key dimension. This limits the tendency of large dot products to make softmax overly peaked and gradients small. In the example `d_k = 3`.
2. Apply the attention mask: disallowed positions receive negative infinity before softmax, giving them zero weight.
3. Apply **softmax**: exponentiate each allowed scaled score and divide by the sum of those exponentials.

```text
weight(i, j) = exp(score(i, j) / sqrt(d_k))
               / sum over allowed positions t of exp(score(i, t) / sqrt(d_k))
```

Softmax accepts negative scores; scaling does **not** make them positive. Exponentiation is part of softmax and makes the unmasked numerators positive. Implementations typically subtract the row maximum before exponentiation for numerical stability; this does not change the result.

![Illustrative attention weights assigned to each key](image-12.png)

The diagram's unmasked example assigns about 35.9% to "corporate" and 16.3% to "bags". These weights sum to approximately 100%, allowing for rounding. Again, the "the" query cannot see "corporate" under a causal mask, so these percentages cannot be used for that causal query.

## 6. Combining values into a context vector

![The value projection is calculated from an input representation and a learned matrix](image-13.png)

The value vector contains the information a position can contribute. Queries and keys determine **how much** to mix; values determine **what** is mixed. The value projection shown here repeats the earlier example and has the same third-component rounding inconsistency.

![Attention weights and corresponding value vectors are arranged for a weighted sum](image-14.png)

For each query, multiply every value vector by its corresponding attention weight, then add the results:

```text
context_i = sum over allowed positions j of weight(i, j) * v_j
```

![A weighted combination of value vectors produces a context vector](image-15.png)

Using the rounded weights and value vectors in the table gives approximately **`[0.4023, 0.0474, 0.1590]`**, not the displayed `[0.30, -0.20, 0.10]`. This is an unmasked, illustrative calculation, and the table's value for "she" also differs from the earlier projection example.

For all positions at once, with rows representing tokens:

```text
Q = X W_Q,  K = X W_K,  V = X W_V
Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k) + mask) V
```

`Q K^T` is the matrix of query-key scores; softmax operates across each row. The mask is zero for allowed positions and negative infinity for forbidden ones. The output has one context vector per query position.

### Multi-head attention

Real transformer blocks normally use multiple attention heads. Each head has its own learned projections and can learn different patterns. The model concatenates the head outputs and applies a learned output projection. A head is not guaranteed to correspond to a single interpretable concept such as grammar or sentiment.

## 7. The feed-forward network

![A feed-forward network transforms a token representation](image-16.png)

After attention mixes information between positions, the FFN transforms each position's vector using the same parameters at every position. A common simplified form is:

```text
FFN(x) = activation(x W_1 + b_1) W_2 + b_2
```

The first projection often expands the vector, a nonlinear activation such as GELU or ReLU is applied, and the second projection maps it back to the model's hidden size. Some modern models use gated FFNs instead. Unlike attention, the FFN does not directly mix information between different positions.

Attention itself is not simply a linear operation: its softmax-derived weights depend nonlinearly on the inputs. The FFN adds further nonlinear, per-position transformation.

![Illustration of the feed-forward network refining a possible negative sentiment feature](image-17.png)

For example, after attention has combined information from "not" and "good", an FFN might help transform the resulting representation in a way useful for recognizing negative sentiment. This is a conceptual illustration, not a claim that one specific neuron or block always represents that concept.

## 8. Residual connections, normalization, and prediction

The diagrams simplify the block. Practical transformers also use **residual connections**, which add each sublayer's output back to its input, and **normalization** for training stability. Their exact ordering varies by architecture. A simplified pre-normalization block is:

```text
H = X + MultiHeadAttention(Norm(X))
Y = H + FFN(Norm(H))
```

The output `Y` becomes the next block's input. After the final block, the model typically normalizes and projects the final-position representation into one **logit per vocabulary token**. Softmax converts logits into a next-token probability distribution. A decoding strategy selects a token, appends it to the context, and repeats.

**In short:** attention routes and mixes information across allowed positions; the FFN transforms each position; residual connections and normalization support the repeated processing that produces context-sensitive representations.
