# Transformers – Tutorial 1: Introduction

The transformer is the key model behind almost all modern generative AI (ChatGPT, Claude, Gemini, ...). Transformers also work with audio, image and video data, but these notes focus on **language**.

**Goal of a trained language model:** take in some input text and predict the most likely next word (token), then the next one after that, and so on.

## Background: transformers are just neural networks

- **ANN** (tabular data) and **CNN** (image data) both take numeric input, pass it through layers of weights and activation functions, build **abstract features**, and use them to predict.
- A transformer does the same, but for text.
- Analogy: in the image-search project, a pre-trained VGG16 turned each shoe into a **vector** (abstract numeric representation). New shoes were turned into vectors and compared with stored ones to find the best matches.
- **Key idea:** if text is represented as vectors in a high-dimensional space, the model can capture **meaning and context**. This is what makes transformers so powerful.

## Precursor: the RNN (Recurrent Neural Network)

![RNN example: "I went to the museum where I saw a painting by Picasso. It was ____"](image.png)

**Notes on the image**

- RNNs were the deep-learning approach for **sequential data** such as text.
- They read **one word at a time, left to right**, trying to remember what they have seen so far.
- Problems:
  1. **Short memory**: by the time it reaches "It was \_\_\_", it may have forgotten the context (a _painting_, in a _museum_, by _Picasso_) that determines the best next word (e.g. "stunning", "abstract").
  2. **Weak understanding of context**: it sees mostly the last few words, not the full picture.
  3. (Extra) Sequential processing is **slow**: words cannot be processed in parallel, so training does not scale well on GPUs. Long sequences also suffer from **vanishing gradients**.
- Analogy: phone auto-complete. Keep accepting its suggestions after "hello how are" and the sentence soon stops making sense.

## "Attention Is All You Need" (2017)

![Attention Is All You Need paper and the original encoder-decoder transformer architecture](image-1.png)

**Notes on the image**

- Left: the 2017 paper by Vaswani et al. (Google Brain / Google Research) that introduced the **transformer**.
- Right: the **original architecture**, which has two halves:
  - **Encoder** (left stack): Input Embedding + Positional Encoding → Multi-Head Attention → Add & Norm → Feed Forward → Add & Norm.
  - **Decoder** (right stack): Output Embedding + Positional Encoding → _Masked_ Multi-Head Attention → Multi-Head (cross) Attention over the encoder output → Feed Forward → then **Linear → Softmax → Output Probabilities**.
- The title comes from the new mechanism, **self-attention**, which replaces recurrence (covered in a later tutorial).
- The original design was an encoder-decoder (built for translation). GPT-style models used in ChatGPT are **decoder-only**, so the course uses a simplified version of the diagram.
- Terms to know:
  - **Add & Norm**: a residual (skip) connection plus layer normalisation, which keeps deep stacks stable to train.
  - **Masked attention**: a token can only look at earlier tokens, not future ones. This is what makes next-word prediction possible.

## The simplified (GPT-style) architecture

![Simplified transformer predicting the next token for "The cat ate the mouse because it was ____"](image-2.png)

**Notes on the image – read bottom to top**

| Step | Component                                                     | What it does                                                                                                                                                                                                                       |
| ---- | ------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | **Input text (tokens)**                                       | Text is split into tokens (words or word pieces).                                                                                                                                                                                  |
| 2    | **Embedding**                                                 | Each token becomes a vector of numbers that encodes its meaning.                                                                                                                                                                   |
| 3    | **Positional encoding (+)**                                   | Added to the embeddings so the model knows **word order**. Attention itself has no sense of position.                                                                                                                              |
| 4    | **Transformer block** (repeated, e.g. **96×** in the diagram) | **Self-Attention**: each token looks at all the other tokens to gather context and work out relationships (e.g. what "it" refers to). **Feed-Forward**: a small neural network that further processes each token's representation. |
| 5    | **Linear**                                                    | Projects the final vectors to a score (logit) for every token in the vocabulary.                                                                                                                                                   |
| 6    | **Softmax**                                                   | Converts the scores into **probabilities** that sum to 1.                                                                                                                                                                          |
| 7    | **Predicted next token**                                      | The most likely (or a sampled) token is chosen.                                                                                                                                                                                    |

- The model is assumed to be **already trained** on a large amount of text. Training is covered at the end of the section.
- Stacking many blocks lets early blocks capture simple patterns (grammar, nearby words) and later blocks capture more abstract meaning.
- The orange boxes in the Transformer Block are where the "understanding of context" happens.

## Why context matters: two plausible completions

![Completion "tasty"](image-3.png)

- "The cat ate the mouse because it was **tasty**": here _it_ refers to the **mouse**.

![Completion "hungry"](image-4.png)

- "The cat ate the mouse because it was **hungry**": here _it_ refers to the **cat**. ChatGPT chose this as the most likely word.

**Notes on the images**

- Both sentences are grammatical and plausible. The model must decide what **"it"** refers to (a problem called _coreference resolution_).
- To do this the transformer uses clues from the **full context**: word order, links between words, meanings, tone and intent. An RNN with a short memory struggles with this.
- The model outputs a **probability distribution** over all possible next tokens (for example hungry 0.4, tasty 0.1; numbers illustrative). The most probable one is picked or sampled.
- **Autoregressive generation:** the predicted token is appended to the input and the process repeats, producing text one token at a time.

## Key takeaways

1. A transformer is a neural network for sequences. It turns text into **vectors** to capture meaning.
2. It fixes the RNN's problems (short memory, little context, no parallelism) using **self-attention**.
3. Pipeline: **tokens → embeddings + positional encoding → N × (self-attention + feed-forward) → linear → softmax → next token**.
4. A trained LLM understands the context (word order, relationships between words) and predicts the next token. This is essentially what ChatGPT does behind the scenes.

## Glossary

- **Token**: a unit of text (word or sub-word) the model reads.
- **Embedding**: a dense vector representing a token's meaning.
- **Positional encoding**: information about a token's position in the sequence.
- **Self-attention**: a mechanism that weighs how relevant every other token is to the current one.
- **Feed-forward network**: a per-token neural network layer inside each block.
- **Logits**: raw scores over the vocabulary before softmax.
- **Softmax**: turns logits into probabilities.
- **Encoder / Decoder**: the two halves of the original transformer. GPT uses only the decoder.

**Next tutorial:** how input text is processed (tokenisation and embeddings) and passed on to the rest of the architecture.
