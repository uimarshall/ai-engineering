# The RICECO Framework in Prompting

A well-structured prompt helps an AI model understand the task, audience, and desired response. **RICECO** is a checklist for supplying that information: **Role, Instruction, Context, Examples, Constraints, and Output**.

It is a guide, not a rigid template. A short question may need only an instruction; a complex or consequential task may benefit from all six elements. Clear prompting can improve results, but it does not guarantee accuracy.

## Why add more detail?

![A user attaches a Python script and asks an AI to summarize it for marketing.](image-9.png)

Consider the request: **"Summarize this Python script for marketing."** The attached script provides useful source material, but the request leaves several questions unanswered:

- Who is the audience, and what decision or purpose should the summary support?
- Should the response explain business value, technical steps, or both?
- How much jargon or detail is appropriate?
- What should the final report look like?

The model may produce a reasonable answer, but it has to infer these requirements. RICECO makes the important ones explicit.

## The six components

![The RICECO framework lists Role, Instruction, Context, Examples, Constraints, and Output with a marketing-report example.](image-10.png)

| Component       | Purpose                                                    | Example for the script                                                                      |
| --------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| **Role**        | Set the perspective or communication style.                | "Act as a data scientist who explains technical work to nontechnical audiences."            |
| **Instruction** | State the specific task and its purpose.                   | "Summarize what the model does and why it may matter to marketing decisions."               |
| **Context**     | Supply relevant background, audience, and source material. | "The audience is the marketing team. The attached script trains a customer-response model." |
| **Examples**    | Show a suitable style or structure, if available.          | "Use the attached earlier report as a style reference."                                     |
| **Constraints** | Set boundaries on content, tone, length, or claims.        | "Use plain language, avoid jargon, and do not invent results."                              |
| **Output**      | Specify the desired format and organization.               | "Use Markdown with clear headings and short bullet points."                                 |

### Role

A role helps focus the response on a perspective, such as a technical reviewer or a teacher explaining a concept to beginners. It does not give the model verified expertise or access to information it has not been supplied.

### Instruction

Use an action verb and make the objective clear. For example, "summarize the workflow and explain its relevance to marketing" is more actionable than simply "analyze this." Break a complex task into steps if the sequence matters.

### Context

Include the source, intended audience, and relevant business goal. Separate facts supplied by the user from assumptions: the model should check the script rather than automatically treating a description of it as proven. Do not upload sensitive code, customer data, or internal documents unless their use is authorized.

### Examples

An example can demonstrate the level of detail, tone, or format expected. Use a representative example when one is available, and clarify that it is a **style reference**, not a source of facts about the current project. Examples are optional; an unsuitable example can steer the model in the wrong direction.

### Constraints

Specify what the answer should avoid or limit, such as jargon, unsupported claims, or excessive length. Make constraints compatible with the task: asking for both a complete analysis and a two-sentence response can create a conflict.

### Output

Describe the response structure, such as Markdown headings, a table, or a specific schema. Output describes **how the answer is presented**; constraints describe **boundaries it must respect**.

## Example: putting RICECO together

Assume the Python script is attached and an earlier report is available as a style reference:

```text
Role:
You are a data scientist skilled at explaining technical work to
nontechnical audiences.

Instruction:
Review the attached Python script. Summarize the workflow in plain
business language, explaining what the model is intended to do and
how it could support marketing decisions.

Context:
The audience is the marketing team. The project aims to identify
customers likely to respond to a campaign. Use the script as the
source for what the workflow actually does.

Examples:
Use the attached earlier report as a reference for tone and structure,
not as evidence about this model or its results.

Constraints:
Use short, jargon-free sentences and keep the report under 250 words.
Do not invent performance metrics, business benefits, or steps not shown
in the script. Flag missing information or uncertainty.

Output:
Write in Markdown with these headings: Purpose, How It Works,
Marketing Use, and Limitations.
```

Attach the actual script and example when using this prompt; if the example is unavailable, omit that section. The model may describe how the workflow could be useful, but a script alone does not establish that it performs well or improves marketing outcomes.

## Review and iterate

Check the answer against the source: are the described steps supported by the script, are claims and metrics real, and is the language appropriate for the audience? If necessary, correct a misunderstanding or refine a constraint in a follow-up. For important decisions, have a knowledgeable person verify the summary.

**Key takeaway:** use the RICECO elements that reduce meaningful ambiguity, then evaluate the result. More words or a more elaborate role are not automatically better.
