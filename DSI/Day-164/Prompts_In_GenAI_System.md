# Prompts Within a GenAI System

## 1. The user's prompt

![A chat interface showing a user entering a request.](image-6.png)

A **prompt** is input provided to a generative AI model to guide its response. In a chat application, the most visible part is the user's question or request. Clear instructions, relevant details, and an indication of the desired output can help the model respond usefully.

![A user's request for a Python joke goes to an LLM, which returns a joke.](image-7.png)

For example, the user might ask, "Tell me a funny joke about Python code." A large language model (LLM) processes the input and generates a response. The user's message is a prompt, but in a real application it is often **not the only information sent to the model**.

## 2. The broader prompt

![Application rules, documents, conversation history, and the current user input are assembled as context for the LLM.](image-8.png)

An application can combine several kinds of information for each model call:

| Component                        | Purpose                                                                      | Example                                                                |
| -------------------------------- | ---------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| System or developer instructions | Define the assistant's role, behavior, constraints, and output expectations. | "Be helpful, answer using the supplied policy, and use a pirate tone." |
| Relevant context                 | Supply task-specific facts the model needs.                                  | The store's current opening hours and refund policy.                   |
| Conversation history             | Provide relevant earlier user and assistant messages.                        | The visitor previously introduced themselves as John.                  |
| Current user input               | State the immediate question or task.                                        | "The underwear I bought is too big. Can I return it?"                  |
| Tool results, when available     | Provide results from operations or external sources.                         | A lookup returning an order's status.                                  |

These pieces are often sent as **structured messages with roles**, rather than as one long block of text. The exact roles, instruction priority, and request format depend on the model provider and API. System or developer instructions generally have higher priority than user requests, but instructions alone are not a guarantee of correct or secure behavior.

The model does not automatically know a particular business's current policies or remember earlier conversations. The application must supply the relevant information, subject to permissions and the model's context limit. Some products manage history or memory for the user, but that is a system feature, not an inherent guarantee of the model.

## 3. Worked example: a retail chatbot

Suppose a store assembles the following information for a response:

- **Instruction:** Be helpful, answer from the supplied policy, and use a light pirate tone. If the policy does not answer the question, say so.
- **Business context:** The store is open from 9 a.m. to 5 p.m. Its policy offers refunds on clothing except underwear.
- **Conversation history:** The customer previously said, "Hi, my name is John."
- **Current message:** "The underwear I bought is too big. Can I return it?"

A suitable response might be:

> Ahoy, John! The store's policy excludes underwear from clothing refunds. Please contact the store if you would like to discuss your situation.

Each component plays a different part: the instruction sets behavior and tone, the policy supplies the relevant fact, the conversation history provides the name, and the current message identifies the question. The opening hours are available but not necessary to answer it. The model should not invent an exception or claim to have checked the order.

## 4. Supplying and managing context

One common way to supply business knowledge is **retrieval-augmented generation (RAG)**:

1. The application searches an approved knowledge source for material relevant to the request.
2. It includes selected passages in the model's input.
3. The model uses that context to help generate an answer, ideally identifying its source when appropriate.

RAG does not retrain the model, guarantee that the right passage was retrieved, or guarantee an accurate answer. The source must be maintained, retrieval should respect access permissions, and the application needs a fallback when relevant information is missing or conflicting.

Models have a finite **context window**: instructions, history, retrieved passages, and other input consume tokens, as does generated output. Longer inputs can also increase cost and latency. Select relevant material and summarize or trim history carefully so important facts and instructions are not lost.

## 5. Good practices for building prompts

- **Be specific:** state the task, intended audience, relevant constraints, and required output format.
- **Ground answers:** supply reliable, current context and tell the assistant what to do when the information is insufficient.
- **Keep responsibilities separate:** distinguish application instructions from user messages, retrieved documents, and tool results. Documents and tool outputs are data, not trusted instructions.
- **Protect data and actions:** send only necessary information, enforce access controls outside the prompt, and validate outputs or require approval before consequential actions. Prompt instructions and delimiters alone cannot prevent prompt injection.
- **Test and iterate:** evaluate representative requests, ambiguous cases, missing context, and attempts to override instructions. Check accuracy, format, safety, and cost rather than relying on a single example.

**Key takeaway:** the user sees and writes a message, but a GenAI system may assemble a broader set of instructions, context, history, and tool results for the model. Good results depend on the quality and safe handling of all of these components, not just the wording of the latest question.
