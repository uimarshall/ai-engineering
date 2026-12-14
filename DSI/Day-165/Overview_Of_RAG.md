# Overview of Retrieval-Augmented Generation (RAG)

**Retrieval-augmented generation (RAG)** combines information retrieval with a
large language model (LLM). Instead of relying only on the model's training,
an application searches a knowledge source for material relevant to a user's
question and supplies that material as context for the model's answer.

- **Retrieval:** Find potentially relevant information.
- **Augmented:** Add that information to the model's input.
- **Generation:** Produce a response using the question and retrieved context.

The ABC Grocery return policy below is a fictional example, not a real policy.

## 1. The problem: an LLM without company context

![A customer question and system prompt sent directly to an LLM, which gives a generic return-policy answer](image.png)

A customer asks how to return bed linen purchased in the wrong size and how
long they have to do so. The application sends the **system prompt** (the
assistant's instructions) and the **user query** to the LLM.

The answer describes a policy that many retailers might use, but it does not
establish ABC Grocery's actual policy. A model cannot be assumed to know private,
recent, or company-specific information from its training. A plausible answer
is not necessarily the right answer for this customer.

## 2. Adding all documents as context

![Company documents added to the system prompt and customer question, producing a business-specific answer](image-1.png)

ABC Grocery has policy PDFs and historical call-center question-and-answer
logs. Supplying these documents as **context** can give the model the information
needed to answer the question. However, sending every document with every
question can be impractical:

- **Cost and latency:** More input tokens generally mean more processing and
  potentially higher cost.
- **Context window:** The model has a finite input/output token budget. An
  oversized request may be rejected or truncated, depending on the system.
- **Relevance and maintenance:** Unrelated, outdated, or conflicting content
  can distract the model, while a large combined prompt is harder to maintain.

For a small document collection, supplying the full context may still be a
reasonable choice. RAG becomes useful when selecting a smaller set of evidence
is preferable.

## 3. Prepare the documents: chunking and embeddings

![Question-and-answer records split into chunks and converted into numerical embedding vectors](image-2.png)

First, extract the text from the source documents and split it into smaller
pieces called **chunks**. In the illustration, each question-and-answer pair
is one chunk. For example, 1,000 individual Q&A pairs would produce 1,000
chunks if each pair is kept together. Other documents might be split by
heading, paragraph, or a token limit, sometimes with overlap to preserve
context across boundaries.

An **embedding model** converts each chunk into a vector: a list of numbers
representing aspects of its meaning. Similarity between vectors can help find
passages about related concepts even when they use different words. The numbers
shown are illustrative; similarity is an estimate, not proof that a passage
is relevant or correct.

Chunk size matters: chunks that are too small can lose necessary context, while
chunks that are too large can include irrelevant material and consume more of
the prompt's token budget.

## 4. Index the chunks

![Chunk embeddings stored in a vector database for later similarity search](image-3.png)

Store the embeddings in a **vector database** or another searchable index,
along with the chunk text or a reference to it. Useful metadata includes a
document ID, title, page or section, version, and access permissions. This
preparation is often called **ingestion** or **indexing** and occurs before
questions are asked.

When a policy changes, update or remove the affected chunks and their index
entries so future searches use the current information. A vector database is
one implementation option; RAG can also use keyword search or a combination
of keyword and vector search.

## 5. Retrieve relevant context

![The customer's question is embedded and searched against the vector database, returning three relevant chunks](image-4.png)

When the customer asks a question:

1. Convert the question into a query embedding using the same embedding model
   as the indexed chunks, or a compatible query/document embedding pair.
2. Compare the query vector with the indexed vectors using a similarity measure
   such as cosine similarity.
3. Retrieve the matching chunk text and its source metadata. The illustration
   returns passages about the 30-day window, the receipt, and returning items
   in store.

An application can select the **top k** results (for example, the three
highest-ranked chunks), use a similarity threshold, or combine both. Thresholds
depend on the embedding model and scoring method; a score such as 0.5 is not a
universal cutoff. If the results are weak or incomplete, the application should
say it lacks enough information or ask for clarification rather than invent a
policy.

## 6. Generate a grounded answer

![Retrieved context combined with the system prompt and customer question to generate a specific answer](image-5.png)

The application sends the LLM the system instructions, the customer's question,
and the retrieved **text**, not just the numerical vectors. The model can then
compose an answer based on that evidence. For the illustrated fictional policy,
the relevant chunks support a response such as:

> Bring the item and your receipt to your nearest store within 30 days of
> purchase to request a return or refund.

The diagram also mentions an exchange and a service desk; those details should
only be included if the actual retrieved policy supports them. Source references
can be included with the answer so a reader can check the evidence. Recording
retrieved chunks helps trace what was provided to the model, but does not by
itself prove that every claim in the answer is supported.

## 7. Benefits and limitations

![Comparison of sending all documents with retrieving relevant context: efficiency, context limits, maintainability, and traceability](image-6.png)

| Potential benefit                                                          | Important qualification                                                                             |
| -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Less context sent to the LLM can reduce token cost and generation latency. | Embedding, indexing, and retrieval introduce their own costs and latency.                           |
| A large collection can be searched without sending it all to the model.    | Retrieved context must still fit the model's token budget and can still be truncated.               |
| Documents can be updated without retraining the LLM.                       | The index must be refreshed, and outdated or conflicting sources must be handled.                   |
| Relevant evidence and citations can make answers easier to verify.         | Retrieval can miss the right passage, and the model can still misinterpret evidence or hallucinate. |

For a reliable application, restrict retrieval to documents the user is
authorized to access, treat retrieved text as data rather than instructions,
and evaluate both retrieval quality and whether answers are supported by the
retrieved sources. Also test what happens when no relevant source is found.

**In short:** prepare and index documents, retrieve relevant passages for each
question, and provide those passages to the LLM to help it generate a
better-grounded answer.
