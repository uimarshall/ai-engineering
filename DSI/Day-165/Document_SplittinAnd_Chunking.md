# RAG: Document Splitting & Chunking

**Chunking** divides source material into smaller pieces that can be indexed
and retrieved separately. In a retrieval-augmented generation (RAG) system,
the goal is to return enough relevant context to answer a question without
filling the language model's context window with unrelated material.

The usual flow is: **extract text -> split into chunks -> embed and index ->
retrieve relevant chunks -> supply their text to the LLM**. The retrieved
content is evidence for an answer, not a guarantee that the answer is correct.
For the wider pipeline, see [Overview of RAG](Overview_Of_RAG.md).

## 1. Length-based splitting

![A long document split into 200-character chunks, with a word cut between two chunks](image-7.png)

The illustration divides a long text into chunks of up to **200 characters**.
A fixed boundary is simple to apply, but it can split a word, sentence, or
important piece of context across chunks. A retrieved fragment may then be
harder to understand on its own.

**Characters are not tokens.** Embedding models and LLMs generally impose
limits in tokens, and the number of characters per token varies. Check the
relevant model's tokenizer and input limits rather than treating 200 characters
as 200 tokens.

### Splitting at a separator

![Two chunks of up to 200 characters split at a space instead of in the middle of a word](image-8.png)

Using a **separator** such as a space or newline allows the splitter to end a
chunk at a more natural boundary. In this example, the boundary moves back to
the preceding space so that the next chunk starts with the complete word.
Chunks can therefore be shorter than the specified maximum.

The handling of separators varies by splitter: whitespace may be kept, moved to
the next chunk, or stripped. If there is no suitable separator before the
limit, the splitter needs a fallback, such as a character-level split, to
avoid an oversized chunk.

### Recursive splitting

A **recursive splitter** tries separators in order, splitting oversized pieces
with progressively finer boundaries. A common priority is:

1. Blank lines (`\n\n`) to preserve paragraphs where possible.
2. Single newlines (`\n`) to preserve individual lines.
3. Spaces to preserve words.
4. Individual characters as a final fallback.

Small pieces may be combined into chunks within the size limit. Exact
separator handling and merging depend on the library. Adjust the boundaries
for the language and format; spaces, for example, do not mark word boundaries
in every language.

### Overlapping chunks

![Two 200-character chunks with a 100-character target overlap and space-based boundaries](image-9.png)

**Overlap** repeats part of one chunk at the beginning of the next. The
illustration specifies a 200-character chunk size and a 100-character overlap,
so the second chunk includes some text from the first as well as new text.
This can help preserve context when an important statement crosses a boundary.

For exact fixed-width windows, the starting positions advance by
`chunk size - overlap`: with 200 characters and 100 characters of overlap,
they start at offsets 0, 100, 200, and so on. With separator-aware or recursive
splitting, actual chunk sizes and overlap can vary, and an implementation may
not produce the target overlap at every boundary.

Overlap is a trade-off: it can improve boundary coverage, but it also creates
more chunks, duplicate search results, and embedding, storage, and prompt
costs. Use an overlap smaller than the chunk size and evaluate whether it helps.

## 2. Document-based splitting

![Markdown headings, HTML elements, and a nested JSON document illustrate format-aware splitting](image-10.png)

**Document-based splitting** uses the source format's logical structure rather
than treating all content as an undifferentiated string:

- **Markdown:** Split by headings and retain the heading hierarchy with each
  section.
- **HTML:** Use headings and relevant elements to keep related page content
  together, while excluding irrelevant navigation when appropriate.
- **JSON:** Split at meaningful objects or paths, preserving the keys and
  parent context needed to interpret their values.

For example, a bedding return-policy chunk should retain the relevant
`Returns > Bedding` heading, so the text is understandable when retrieved on its
own. A large section may still require length-based splitting; conversely, tiny
sections may need to be combined with related context. Avoid separating a table
from its headers or a rule from its exceptions.

## 3. File-based splitting

![Individual question-and-answer files mapped to separate chunks](image-11.png)

If each file already represents one self-contained item, the **whole file can
be one chunk**. In the illustration, each file contains one question-and-answer
pair, so keeping the pair together preserves the relationship between the
question and its answer.

This approach also makes it straightforward to add a new item: process its
file, embed the chunk, and add it to the index. When a file changes or is
removed, update or remove its corresponding index entries. A file is not
automatically an appropriate chunk: large files may need further splitting,
and very short files may lack enough context to retrieve or interpret reliably.

## 4. Choosing and evaluating a strategy

| Source material             | Starting approach                                          | Watch for                                               |
| --------------------------- | ---------------------------------------------------------- | ------------------------------------------------------- |
| Independent Q&A records     | One question and answer per chunk                          | Answers that depend on other records                    |
| Long, unstructured text     | Recursive, length-based splitting, optionally with overlap | Split ideas, duplicated results, and model token limits |
| Markdown, HTML, or JSON     | Split by meaningful structure, then by length if needed    | Lost headings, keys, tables, or parent context          |
| Small, self-contained files | One chunk per file                                         | Oversized files or insufficient context                 |

There is no universally best chunk size or overlap. As a starting point, choose
boundaries that keep an answer and its necessary context together, while
respecting the embedding model's input limit and the LLM's overall context
budget. Store metadata such as document ID, title, section or page, version,
and access permissions with each chunk; these support filtering, updates, and
source citations.

Test different settings on representative questions with known supporting
sources. Compare whether retrieval finds the needed evidence, whether answers
are supported by that evidence, and the resulting latency, index size, and
token cost. Include questions whose answers cross chunk boundaries, as well as
questions for which no relevant source exists. Restrict retrieval to material
the user is authorized to access, and have the application acknowledge
insufficient evidence rather than inventing an answer.
