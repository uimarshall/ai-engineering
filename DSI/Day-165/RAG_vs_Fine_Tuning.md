# RAG vs. Fine-Tuning

Retrieval-augmented generation (**RAG**) and **fine-tuning** are different
ways to adapt an AI application to a particular use case. RAG supplies
relevant information at question time; fine-tuning changes a model through
additional training. They can be used separately or together.

## 1. RAG: retrieve information for the response

![A customer question retrieves chunks from a vector database and supplies them as context to an LLM](image-12.png)

In the illustration, a customer asks about returning bed linen:

1. Source documents are split into chunks, embedded, and indexed in advance.
2. The customer's question is used to retrieve potentially relevant chunks.
3. The application sends the retrieved text, the question, and instructions to
   the LLM, which generates an answer using that context.

RAG does **not require changing the LLM's weights**. When the source policy
changes, the application can update the affected index entries instead of
retraining the model. The answer can include citations to the retrieved
sources, making it easier to check.

The return policy in the diagram is fictional. Its answer is trustworthy only
to the extent that the retrieved evidence actually supports the details.
Retrieval may miss relevant passages or find stale or conflicting information,
and the model may still misinterpret them or invent details.

The vector database shown is one option: retrieval can also use keyword search
or a combination of keyword and vector search. See
[Overview of RAG](Overview_Of_RAG.md) and
[Document Splitting & Chunking](Document_SplittinAnd_Chunking.md) for the
preparation and retrieval steps.

## 2. Fine-tuning: adapt the model through training

Fine-tuning starts with a pretrained model and continues training it on a
curated dataset for the desired task. In **supervised fine-tuning**, examples
typically pair an input with a desired output. Training updates model parameters
or trainable adapter parameters; the resulting model is then deployed for
inference.

For example, a retailer might provide approved customer-support examples to
encourage a consistent response structure and tone, or train on labeled
examples to improve a specific classification task. Fine-tuning can also
influence how a model uses domain terminology or follows task-specific
instructions, but improvements must be measured rather than assumed.

Fine-tuning is not the same as adding documents to a prompt. It also does not
give a reliable, easily inspectable record of where an answer came from.
Changing facts embedded during training may require further training and
evaluation, and the model can still produce incorrect or outdated answers.

## 3. Combining both approaches

![A fine-tuned LLM receives the customer question and chunks retrieved from a vector database](image-13.png)

The second image shows **RAG and fine-tuning together**, not fine-tuning alone:
the application still retrieves chunks, but the LLM receiving them has also
been fine-tuned.

For example, retrieval could supply the current return policy while the
fine-tuned model follows a consistent support-response format. Fine-tuning
does not guarantee that the model will follow the retrieved evidence, so
evaluate grounding and formatting separately. A fine-tuned model can also be
used without retrieval when external context is unnecessary.

## 4. Comparison

| Consideration        | RAG                                                                                        | Fine-tuning                                                                              |
| -------------------- | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------- |
| Main mechanism       | Retrieve relevant source text and add it to the prompt.                                    | Further train a pretrained model or adapter on task examples.                            |
| Best starting point  | Current or proprietary information that needs source-based answers.                        | A recurring behavior or task where prompting alone is insufficient.                      |
| Updating information | Update or remove source documents and refresh their index entries.                         | Changing learned behavior or facts generally requires more training and evaluation.      |
| Source traceability  | Retrieved documents and metadata can support citations, but citations still need checking. | Training examples are not automatically available as citations for a particular answer.  |
| Costs                | Requires ingestion, indexing, storage, retrieval, and additional prompt tokens.            | Requires curated training data, training, evaluation, deployment, and model maintenance. |
| Common failure       | Relevant evidence is missed, outdated, unauthorized, or misused.                           | The model overfits, forgets useful behavior, or learns incorrect patterns.               |

Neither approach guarantees accuracy. Their actual cost and latency depend on
the models, infrastructure, data volume, and workload.

## 5. Which should you choose?

- **Use RAG** when answers depend on information that changes frequently,
  must be restricted by user permissions, or should be backed by identifiable
  sources.
- **Consider fine-tuning** when you have representative, high-quality examples
  and need more consistent task behavior, output style, or formatting than a
  prompt can reliably provide.
- **Use both** when the application needs current external evidence and a
  specialized model behavior.
- **Start simpler when possible:** a well-designed prompt and a small amount of
  supplied context may be enough; neither RAG nor fine-tuning is mandatory.

Evaluate alternatives on the same representative, held-out questions and
measure task quality, factual grounding, formatting, latency, and cost. For
fine-tuning, keep evaluation examples separate from training examples and
check for regressions in general behavior. For RAG, check retrieval quality,
source freshness, access controls, and behavior when no relevant source is
found. In both cases, protect sensitive data and review whether it is
appropriate to index or use for training.

**In short:** RAG changes the evidence available for an answer; fine-tuning
changes the model's learned behavior. Choose based on the problem, and
validate the result.
