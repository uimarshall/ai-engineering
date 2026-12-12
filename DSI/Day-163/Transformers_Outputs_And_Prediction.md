# Transformer Outputs and Next-Token Prediction

## From text to a prediction

For the prompt **"She packed her bags for the corporate"**, a GPT-style
decoder predicts a distribution over possible next tokens. In simplified form:

1. A tokenizer converts text into token IDs. Tokens can be words, word pieces,
   punctuation, or other text fragments.
2. An embedding layer maps the IDs to vectors, and positional information
   gives the model information about token order.
3. A stack of transformer blocks updates the vectors. Causal self-attention
   lets each position use information from itself and earlier positions, but
   not future positions. Feed-forward layers further transform each position.
   Residual connections and normalization also play important roles.
4. The final vector at the last prompt position is projected to one score per
   vocabulary token. Softmax converts these scores into a probability
   distribution, from which a decoding strategy chooses the next token.

The figures use a three-dimensional vector and six possible output tokens to
make the arithmetic manageable. Real models use much larger dimensions and
vocabularies; the input and output tokens come from the model's vocabulary,
not just the six examples shown. Some architectures use a final normalization
before the output projection, and details of positional encoding and the output
head vary between models.

## 1. Project the final hidden state to vocabulary scores

![A three-element corporate vector, a 3 by 6 output weight matrix, and a bias for each vocabulary token](image.png)

The vector for **"corporate"** is the final hidden state at the last position.
It is context-dependent: it represents this token as processed in the context
of the preceding prompt, not just its original embedding.

Treating the vector as a row vector, the illustrated output projection is:

```text
h = [0.46, -0.04, 0.18]     shape: 1 x 3
W                              shape: 3 x 6
b                              shape: 1 x 6
z = hW + b                     shape: 1 x 6
```

Each column of `W` corresponds to one candidate token, and each component of
`b` is its bias. The model learns the weights and biases during training;
some real output heads omit a bias or share weights with the input embedding
matrix. The resulting scores `z` are called **logits**.

## 2. Calculate the logits

![The output projection produces one raw score, or logit, for each candidate token](image-1.png)

For example, the score for **conference** is the dot product of the hidden
vector and its weight column, plus its bias:

```text
(0.46 x 5.0) + (-0.04 x -1.2) + (0.18 x 2.5) + 0.15
= 2.948, or approximately 2.95
```

The same calculation is repeated for every vocabulary token. A logit is an
unnormalized score, not a probability: it may be positive or negative and
does not have to lie between zero and one.

> **Figure caveat:** The displayed numbers are illustrative and are not all
> internally consistent. For example, the shown weights and bias give
> `holiday = 0.46 x 1.8 + (-0.04) x (-0.5) + 0.18 x 0.9 + 0.18 = 1.19`,
> whereas the figure lists `1.00`. The softmax example below uses the
> **displayed logits**, rather than recalculating the entire projection.

## 3. Convert logits to probabilities with softmax

![Displayed logits, their exponentials, and the resulting approximate softmax probabilities](image-2.png)

For each token `i`, softmax exponentiates its logit and divides by the sum of
the exponentials for **all** vocabulary tokens:

```text
P(token_i | prompt) = exp(z_i) / sum_j exp(z_j)
```

Using the rounded logits shown in the figure, `exp(2.95)` is about `19.1`,
and the six exponential values sum to about `44.5`. Therefore,
`P(conference | prompt)` is approximately `19.1 / 44.5 = 0.43`.

| Candidate  | Approximate probability |
| ---------- | ----------------------: |
| conference |                     43% |
| meeting    |                     28% |
| event      |                     21% |
| holiday    |                      6% |
| banana     |                    0.7% |
| dog        |                    0.8% |

The table recalculates probabilities from the displayed logits, so its
rounding can differ slightly from the figure. Probabilities are non-negative
and sum to one before rounding. These values
describe the model's distribution for this particular context, not certainty
that a token is the objectively correct continuation. In practice, softmax is
typically computed by subtracting the largest logit from every logit before
exponentiation to avoid numerical overflow; this does not change the result.
The softmax used inside attention has a different role: it normalizes
attention scores across allowed positions, rather than output logits across
the vocabulary.

## 4. Choose the next token

![A bar chart of next-token probabilities, with conference chosen as the continuation](image-3.png)

The figure illustrates **greedy decoding**, which always chooses the
highest-scoring token: here, **conference**. Because softmax preserves the
ordering of logits, greedy decoding can choose the largest logit directly.
Greedy decoding is deterministic for fixed logits and tie-breaking rules, but
it does not necessarily produce the best complete sequence.

Alternatively, **sampling** draws a token from the distribution. Without
additional filtering, conference has approximately a 43% chance, meeting
28%, and event 21%, subject to rounding. Common controls include:

- **Temperature:** divide logits by a positive temperature before softmax.
  Higher values generally flatten the distribution; lower values sharpen it.
- **Top-k:** retain only the `k` highest-probability candidates, then
  renormalize their probabilities before sampling.
- **Top-p (nucleus sampling):** retain the smallest set of highest-probability
  candidates whose cumulative probability reaches at least `p`, then
  renormalize and sample.
- **Minimum probability threshold:** discard candidates below a chosen
  probability, then renormalize the remaining probabilities. For example, a
  20% threshold applied to the rounded figure keeps conference, meeting, and
  event; their new sampling probabilities are approximately 47%, 30%, and
  23%, respectively. This is one possible filter, not a universal rule or the
  same as top-p.

## 5. Continue generating

The chosen token is appended to the prompt, and the model predicts the next
token conditioned on the expanded sequence. This **autoregressive** process
repeats until a stopping condition, such as an end-of-sequence token or a
generation limit, is reached. Implementations often cache prior attention
keys and values to avoid recomputing them at each step.

During training, the model can compute predictions at all sequence positions
in parallel using a causal mask. Each position's output is compared with the
actual next token, commonly using cross-entropy loss; optimization adjusts
the model parameters to improve next-token prediction.
