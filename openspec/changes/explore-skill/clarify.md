# Clarify

The ask is the `goal` of `.openspec.yaml`, in the requester's words, from several messages of one conversation.

## Questions

### Q1: Where do the adversarial agents run, and what does each one get and return?

**Answer:** They run as isolated subagents of the session, and not in the other harness. Each one gets a goal and a defined output: a grading sheet, or a proper debate format that the agent understands.

### Q2: Which features of the harness and of the site does the skill use?

**Answer:** The messages between agents of Claude Code, and engram. The rest of the design says where. A finished agent gets a message and goes on in its own context, and engram carries decisions and assumptions from one change to the next. The requester later added the lifecycle hooks of OpenSpec, which start the exploration before a change exists.

### Q3: Where does the judge fit?

**Answer:** In three places where a small yes-or-no question can raise a flag: a choice of the agent, a set of options, and a claim of a debate. It never removes a check, and it goes if a measurement shows that it finds nothing that the agents miss. Claude proposed this answer, and the requester then asked for the full proposal.

### Q4: What happens when a change starts with no exploration, and how light is the path for a small change?

**Answer:** A short form runs before the proposal. The requester then proposed to extend the custom schema, so the short form also starts from a new first artifact of the schema. The requester asked for a lighter path, and Claude proposed this one: the short form holds the problem, the choices, the assumptions and five yes-or-no questions about risk, and only a yes adds a section. The size of a change does not decide, because an assumption about a name looks small. Claude proposed this answer, and the requester then asked for the full proposal.

### Q5: What happens when the OpenSpec setup of a repository is out of date?

**Answer:** The session asks the operator with the question tool at its start, where the operator cannot miss it. A no is recorded and holds for that session. The plan review asked when the setup adds its line about the skill to `context`. Each run of the setup adds it, with or without `--with-context`. Claude proposed this answer, and the requester accepted it.
