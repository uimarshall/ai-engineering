# Traditional Automation vs. AI Automation vs. AI Agents

The right design depends on the task, the cost of mistakes, and how much flexibility is actually needed. Start with the simplest approach that meets the requirements; adding AI or autonomy is not automatically an improvement.

## 1. Traditional automation

![A contact-form submission triggers a mailing-list update followed by a stock email reply.](image.png)

Traditional automation follows a **human-defined set of rules and steps**. A trigger starts the process, and code or connected tools carry out the specified actions.

**Example:**

1. A visitor submits a contact form.
2. The system adds their details to a mailing list, if they have given the required consent, and tags the source.
3. An email provider sends a predefined acknowledgement, with the visitor's name filled in.

The workflow can include branches, loops, and many API integrations; it does not have to be a simple straight line. The key is that its behavior is specified by rules rather than determined by an AI model.

- **Strengths:** predictable behavior, consistent outputs, easier testing and auditing, and often lower cost and latency.
- **Limitations:** less adaptable to ambiguous input or situations not covered by its rules; complex exceptions can make rules difficult to maintain.
- **Good fit:** a repeatable, well-understood process such as sending receipts or synchronizing records.

Predictable does not mean infallible: bad input, faulty rules, outages, and duplicate events can still cause failures. Validation, monitoring, retries, and duplicate prevention matter.

## 2. AI automation (AI workflow)

![An AI step classifies contact-form messages as curriculum, joining and pricing, or spam, then routes each to a predefined outcome.](image-1.png)

An AI workflow puts one or more AI-powered steps inside a **largely predefined process**. The model may interpret text, classify a message, extract information, or draft a response, while the surrounding workflow controls what happens next.

**Example:**

1. A visitor submits a question.
2. An AI model classifies it as a curriculum question, a joining or pricing question, or spam.
3. The workflow sends the appropriate predefined response or sends no reply for spam.

Another variation uses an LLM (large language model) to draft a personalized reply instead of sending a stock response. In both cases, the application defines the available steps and routing; an AI decision at one step does not by itself make the system an agent.

- **Strengths:** handles varied language and unstructured input better than many rigid rules while retaining control over the overall process.
- **Limitations:** model outputs can be incorrect, inconsistent, or fabricated; there are additional costs, latency, and privacy considerations.
- **Good fit:** routing support requests or extracting fields from documents when the downstream process is known.

For ambiguous classifications, use an **uncertain/other** route or human review rather than forcing every message into a category. Validate generated content and use approval when a mistaken message would be costly.

## 3. AI agents

![A chat-based AI agent pursues a user-support goal using mailing-list, email, and calendar tools.](image-2.png)

An AI agent is a system in which a model has **bounded discretion to choose actions and their sequence** in pursuit of a goal. It can use tools, observe their results, and decide what to do next, rather than only executing a fixed sequence selected in advance. Autonomy is a spectrum: agents still operate within application rules, permissions, and stop conditions.

**Example goal:** Resolve the visitor's request, guide them to an appropriate next step, and confirm the outcome.

For a visitor asking to speak to someone today, one possible sequence is:

1. Interpret the request and check available calendar slots.
2. Offer suitable times and wait for the visitor to choose one.
3. Check availability again if necessary, then book the selected slot.
4. Send confirmation only after the booking succeeds, and report the outcome to the visitor.
5. Add the visitor to the mailing list only if they have opted in; a booking request is not itself marketing consent.

If no slot is available or a tool fails, the agent can offer alternatives or escalate to a person. It must not claim a booking or email succeeded without confirmation from the relevant tool.

This illustrates a **reason/act/observe loop**: interpret the situation, choose an action, inspect the result, and adjust. ReAct is one approach that interleaves reasoning and actions; it is not the only way to build an agent. Likewise, a chatbot is not necessarily an agent, and a workflow may have loops without being agentic.

- **Strengths:** can adapt its sequence of actions to varied requests and unexpected tool results.
- **Limitations:** tool and planning errors can compound; behavior is harder to predict, test, and audit, and multiple model calls can increase cost and latency.
- **Good fit:** tasks with varied inputs and multiple possible paths where flexibility offers measurable value and risks can be controlled.

## 4. Choosing an approach

![Traditional automation is favored for well-defined, repeatable processes requiring reliability and tight output control.](image-3.png)

Prefer traditional automation when the process is well defined, repeatable, and must have tightly controlled outcomes. An AI workflow can still be appropriate when interpretation is needed, provided the AI step is validated and the surrounding process meets the required reliability.

![Agents are a possible choice for varied inputs and situations where occasional errors can be tolerated.](image-4.png)

Consider an agent when requests and appropriate sequences vary enough that a fixed workflow is impractical, and when its benefits justify the additional complexity and remaining risk. A compelling experience alone is not a substitute for measurable user value. High-stakes actions require stronger controls or a human decision, even if an agent assists.

| Question                       | Traditional automation        | AI workflow                                     | AI agent                                                    |
| ------------------------------ | ----------------------------- | ----------------------------------------------- | ----------------------------------------------------------- |
| Who determines the process?    | Human-defined rules           | Human-defined workflow with AI-powered steps    | Model selects among permitted actions within set boundaries |
| How are varied inputs handled? | Explicit rules and exceptions | AI interprets input at selected steps           | AI interprets input and adapts subsequent actions           |
| Typical strength               | Predictability                | Flexible interpretation with structured control | Adaptability across multiple steps                          |
| Main concern                   | Brittle or incomplete rules   | Incorrect model output within the workflow      | Incorrect plans, tool use, and compounded failures          |

These are not mutually exclusive: a traditional workflow can call an agent for a bounded subtask, and an agent can invoke a deterministic workflow as a tool.

### Practical safeguards

- **Limit access:** give each tool only the permissions it needs; protect personal data and avoid exposing secrets.
- **Require confirmation:** put human approval or explicit user confirmation before consequential actions, such as sending sensitive messages or making commitments.
- **Set boundaries:** limit actions, time, cost, and retries; provide a clear fallback or human escalation path.
- **Validate and observe:** check tool inputs and outputs, log relevant decisions and outcomes, and monitor failures without unnecessarily retaining sensitive data.
- **Evaluate before expanding:** compare approaches on representative cases using task success, error severity, escalation rate, latency, and cost. Test failures and ambiguous requests as well as happy paths.

## 5. Context: what the model needs to know

![Instructions, business documents, conversation history, and the current user message are combined as context for an LLM response.](image-5.png)

The model can only use information supplied to it or made available through appropriate tools; access to a calendar or email provider does not automatically give it knowledge of a course curriculum.

Useful context can include:

- **Instructions:** the assistant's role, permitted behavior, and response style.
- **Business knowledge:** current policies or curriculum information, supplied directly or retrieved from a trusted source.
- **Conversation history:** earlier messages, such as the visitor's name and previous questions.
- **Current request and tool results:** the immediate question and any relevant, verified information returned by tools.

For example, to address Jane by name and answer a question about an AWS module, the system needs the relevant conversation history and up-to-date curriculum information in its context. Memory and retrieval need explicit design, privacy controls, and attention to outdated or conflicting information; a model should say when it cannot verify an answer.
