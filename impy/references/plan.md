# Investigation and Planning

- Identify the problem, affected users, acceptance criteria, and behavior to preserve. Ask: Is the problem real? Is there a simpler solution? What could break?
- Read relevant entry points, callers, models, tests, and configuration. Inspect workspace changes and preserve user edits.
- For reversible, low-risk procedural choices, including a command path, formatting, or a local name, state the working assumption and continue. These assumptions are not evidence about system behavior. Clarify ambiguity that affects scope, data semantics, or compatibility before dependent work. If observable behavior or an interface has more than one defensible choice and the stated requirements select none, ask one round before editing. Give a recommended answer with each question. Look up facts in the filesystem or the code instead of asking the user. Do not change target files before the user confirms that fork.
- For multi-step work, give a short plan whose tasks use the Actionable Tasks fields, including Interface and Validation signal.
- Use subagents for independently scoped work only when available and authorized; keep small or tightly coupled work local. Give bounded scopes and require evidence; the primary agent verifies results and integration.

Follow [workflow.md](workflow.md) for plan persistence and progress updates.

## Actionable Tasks

For recommended fixes requiring execution, provide a Chinese task list. Reference finding numbers instead of repeating their evidence and rationale. Each task **must** specify:

- **Objective and rationale:** The change and its demonstrated benefit or risk.
- **Scope and approach:** Affected files, modules, APIs, or data, and minimal implementation steps.
- **Testing and acceptance:** Appropriate checks and observable completion criteria.
- **Constraints:** Areas to leave untouched and compatibility to preserve.

Single-step work stops at those four fields. Each task in a multi-step implementation also specifies:

- **Interface:** The names, parameters, and return values this task consumes and produces.
- **Validation signal:** The concrete command, the observable result expected before the change, and the observable result expected after it.

Persist the plan only through [workflow.md](workflow.md). Do not add a plan document to the target repository.
