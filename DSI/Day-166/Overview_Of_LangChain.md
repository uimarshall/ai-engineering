# Overview of LangChain

**LangChain** is an open-source framework for building applications that use
large language models (LLMs). It provides components and integrations that
help connect models to prompts, external data, tools, and application
workflows.

Think of it as **glue between the parts of an AI application**, rather than a
model itself. You still choose a model and any services you need; LangChain
helps coordinate their use.

## Why use a framework?

A simple application might send a question to a model and display the response.
A more capable application may also need to:

- Connect to a model provider and manage credentials.
- Construct prompts and preserve relevant conversation history.
- Retrieve information from documents or databases.
- Call tools, such as a search service or an application API.
- Validate outputs, handle failures, and observe what happened.

These features can be built directly with provider SDKs. LangChain supplies
reusable abstractions and integrations that can make them easier to compose
and maintain, especially when an application has several steps.

## Core building blocks

| Component                | Purpose                                                                  | Example                                                       |
| ------------------------ | ------------------------------------------------------------------------ | ------------------------------------------------------------- |
| **Models**               | Provide interfaces to supported chat models and embeddings.              | Send a customer question to a selected provider's chat model. |
| **Messages and prompts** | Organize instructions, user input, and prior conversation for the model. | Ask for a concise answer using only the supplied policy.      |
| **Tools**                | Expose functions or services that an application or agent can call.      | Look up an order through an authorized API.                   |
| **Retrieval components** | Help load, split, index, and retrieve relevant information.              | Find return-policy passages for a customer question.          |
| **State and memory**     | Make relevant information available across steps or conversation turns.  | Keep the prior question so a follow-up makes sense.           |
| **Agents and workflows** | Coordinate model calls, tools, and other steps.                          | Retrieve evidence, then generate an answer.                   |

Integrations may require separate packages, credentials, or service setup.
LangChain's common interfaces can reduce provider-specific code, but providers
still differ in capabilities, pricing, context limits, and output behavior.
Changing models may require configuration changes and renewed testing.

### Workflows and agents

A **workflow** follows an application-defined sequence, such as retrieve
documents and then answer. An **agent** uses a model to help decide which
available tools to call and what to do next. Agents are useful when the next
step depends on the request, but a fixed workflow can be simpler and more
predictable when the steps are already known.

Tools must be explicitly provided and controlled by the application. An agent
does not automatically have access to every service, and tool calls that
change data should have appropriate authorization and safeguards.

### Conversation memory

Models do not automatically remember every earlier conversation. The
application must manage and supply the relevant history or state, using
persistence when it needs to survive across requests. History also consumes
context space, so applications may need to select, summarize, or limit it.

## The LangChain ecosystem

| Project       | Role                                                                                                                                                                      |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **LangChain** | High-level framework and integrations for models, tools, and agents.                                                                                                      |
| **LangGraph** | Lower-level orchestration framework for stateful workflows and agents, including persistence and human-in-the-loop capabilities. LangChain agents are built on LangGraph. |
| **LangSmith** | Platform for tracing, debugging, evaluating, and monitoring AI applications. It also supports integrations outside LangChain.                                             |

These are related but distinct tools. You can use LangChain without enabling
LangSmith, and you do not need an agent or LangGraph for every model call.

## Example: a customer-support assistant

Suppose a customer asks about a return:

1. The application receives the question and any relevant conversation history.
2. A retriever finds relevant, authorized policy passages.
3. The application sends the question, instructions, and retrieved passages to
   the chosen model.
4. The model generates an answer; the application can include source references
   and handle cases where the evidence is insufficient.

This is an example of **retrieval-augmented generation (RAG)**. LangChain can
help assemble the components, but it does not guarantee that retrieval finds
the right passage or that the model's answer is correct. For more detail, see
[Overview of RAG](../Day-165/Overview_Of_RAG.md) and
[Document Splitting & Chunking](../Day-165/Document_SplittinAnd_Chunking.md).

## Observability and evaluation with LangSmith

When tracing is configured, LangSmith can record a **trace** of an application
run, including individual steps such as model and tool calls. Depending on the
instrumentation and configuration, traces can help inspect prompts, responses,
retrieved context, errors, and timing. This is useful for diagnosing why a
response was slow or unsupported.

LangSmith also supports evaluation against datasets and monitoring over time.
For example, test representative questions for answer quality and whether
answers are supported by the retrieved evidence. A trace shows what happened;
it does not by itself prove that an answer is correct.

## Practical considerations

- **Protect credentials:** Use environment variables or a secret manager;
  never commit API keys to source control.
- **Protect data:** Apply access controls to retrieval and tools. Prompts,
  documents, and traces may contain sensitive information; review provider
  settings, retention, and redaction before enabling external tracing.
- **Treat retrieved content as data:** External content can contain malicious
  instructions. Do not let it override application instructions or authorize
  tool actions.
- **Plan for failures and cost:** Handle provider errors and rate limits,
  manage context size, and monitor model, retrieval, and tool usage.
- **Test the whole application:** Evaluate retrieval, tool use, and final
  answers; the framework alone does not prevent hallucinations.

**In short:** LangChain helps assemble model-powered applications; LangGraph
supports more controlled stateful orchestration; and LangSmith helps observe
and evaluate their behavior. Start with the simplest components your use case
needs.

## Further reading

- [LangChain overview](https://docs.langchain.com/oss/python/langchain/overview)
- [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangSmith observability](https://docs.langchain.com/langsmith/observability)
