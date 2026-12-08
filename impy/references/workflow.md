# Workflow Persistence

The complete planned todo list is the core of the checkpoint, not a tool-call log. Persist every workflow in `~/.local/state/impy/workflow.sqlite3`. The DDL lives in [workflow.py](../scripts/workflow.py). The logical document follows [workflow.schema.json](workflow.schema.json); [workflow.example.json](workflow.example.json) is that document, not a checkpoint file. Do not write a JSON checkpoint or a separate database file.

## Contents and updates

- Save all currently known plan items in the ordered `todos` array before executing the plan, including pending work. Each item has a stable ID, action, status, acceptance criterion, update time, and a short optional note. If investigation is needed to build the plan, start with that todo and expand the list before dependent work.
- Update the relevant todo when starting, completing, blocking, or revising it. Keep pending items until resolved; use `skipped` with a reason for work removed from scope. Add newly discovered required work rather than silently omitting it.
- Keep outcomes, failures, and evidence paths in concise notes. Do not create entries for individual tool calls or maintain detailed execution histories. Retries update the same todo; retain only important failure context. Do not store secrets or hidden reasoning.
- Workflow fields summarize the goal, workspace, constraints, baseline, status, timestamps, and concrete `next_action`. Baseline can be empty until investigation establishes it. `next_action` points to the next unresolved task or its recovery action, and is null on completion or cancellation.
- Use RFC 3339 timestamps with timezone. IDs must be unique. Mark a todo completed only when its acceptance criterion has evidence; put the result or evidence reference in its note. A completed workflow has only completed or explicitly justified skipped todos and no unresolved required work. Validate the stored workflow and these cross-field rules with `python3 <skill-root>/scripts/workflow.py validate <workflow_id>` before saving a final checkpoint and before resuming. The validator checks recorded state, not whether evidence proves acceptance.

## Storage

The database path is fixed: `~/.local/state/impy/workflow.sqlite3`. Tell the user that absolute path and the `workflow_id`. Do not choose another path, and do not change ignore rules for bookkeeping. If saving fails, report the blocker rather than claiming resumability.

If the file does not exist, the script creates the parent directory and initializes the schema before reading or writing. A later open does not wipe existing rows.

Write with `python3 <skill-root>/scripts/workflow.py save [document.json]`. With no document path, `save` reads the logical document from stdin. It validates, then replaces that `workflow_id`'s rows in one transaction. Other workflows stay. Do not edit the database by hand or insert a second row for the same id. Checkpoint writes do not themselves require todos.

`python3 <skill-root>/scripts/workflow.py migrate <file.json>` imports one legacy JSON document into the same database and does not delete the JSON file. It replaces an existing `workflow_id`. Do not bulk-migrate checkpoints outside the current task.

## Resume and close

If the `workflow_id` is unknown, run `python3 <skill-root>/scripts/workflow.py find <workspace>`. It prints matching ids, one per line, including completed workflows. With multiple candidates, confirm the intended task instead of choosing blindly.

Load the checkpoint first and confirm the task, workspace, and current authorization. Recheck relevant files, baseline, and effects before resuming: a saved running todo does not prove its last operation succeeded or failed. Never blindly repeat side effects. If contradictions, repeated investigation, or forgotten constraints appear during execution, reread the current request, checkpoint, and relevant files before further changes; reconcile discrepancies against current evidence. Continue the first unresolved required todo, updating the plan if facts changed.

Before reporting, save actual progress, concise verification results, and the next action or explicit completion. Include the database path and `workflow_id` in the final response. Blocked work remains incomplete; the checkpoint does not replace tests or grant authorization.
