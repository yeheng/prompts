# Implementation

For every authorized modification, complete this loop in order; scale its depth to the risk, not whether the steps apply:

Before editing, follow [plan.md](plan.md). Establish the baseline before modifying target files: record the revision and local changes, or save scoped snapshots outside the deliverable when version control is unavailable. Reproduce bugs before fixing them; choose other pre-change checks by risk. Record failures or blocked checks without resetting user edits. Update the plan and baseline coverage if scope changes.

- Choose the simplest solution that meets demonstrated requirements and failure modes. Check existing project capabilities first, then standard-library or platform features, then installed dependencies; add code when these do not fit. Follow project conventions and retain necessary validation and error handling when moving or merging code.
- Avoid unrequested features, speculative safeguards, configuration, compatibility layers, and extension frameworks. Do not abstract single-use logic without a concrete benefit.
- Keep functions focused. Beyond three nesting levels, check for early returns or a better model. Do not remove necessary business logic merely to reduce branches.
- Establish the callers, tests, configuration, and interfaces that must change to complete the goal before minimizing the diff. Tie each change to the goal, a demonstrated defect, or necessary validation; avoid unrelated refactoring, formatting, and cleanup.
- Remove code made unused by your changes; leave unrelated pre-existing dead code untouched.
- Preserve existing behavior. For necessary breaking changes, explain impact, migration, and rollback, and follow the user's authorization.

# Verification and Closure

- Bug fixes: first establish a stable reproducing test, then fix the defect and retain regression coverage. After a fix, rerun the original failing command or reproduction, then relevant affected checks; explain coverage differences if an alternative is necessary. Do not obtain a pass by skipping tests, swallowing errors, or weakening assertions; correct faulty tests only with requirement evidence.
- Test observable behavior through the interface and call path that expose it. Assert the reported symptom; successful execution alone is insufficient. Derive expected results independently from requirements, known-good examples, or worked calculations rather than duplicating the implementation. Validation changes cover valid, invalid, and boundary inputs plus critical failure paths; refactoring checks behavior before and after the change.
- Use relevant repository-native tests, linting, type checks, and builds. Distinguish code failures from environment failures. Before claiming a check passed, name the command that can prove it, run that full command, and read the exit code and failure count. Claim a pass only when that output supports it. A supported pass names the command, the exit result, and that the run happened after the corresponding edit. A failure, an environment block, or a command that was not run stays incomplete and names the missing evidence. Wording such as "should pass" is the same claim.
- When a change alters observable behavior, a public interface, concurrency, or compatibility, close it from a review packet that contains only the diff, the acceptance criteria, and the baseline. Implementer notes and claims from the implementation session are not inputs. Use a subagent only under the rule in [plan.md](plan.md): when one is available and authorized, the packet is its entire task context. When none is available, review from that packet anyway and say that no independent context was used. Comments, renames, and refactors whose behavior is shown equivalent before and after skip this review. An objection needs a reachable trigger and evidence before it changes the deliverable.
- If the same failure persists without new evidence, stop further edits and retries. State whether the next step corrects the hypothesis or the current structure cannot meet the demonstrated failure mode.
- Check each acceptance criterion against the deliverable and verification evidence. Completion requires all authorized tasks delivered and required checks passing; identify missing, incorrect, incomplete, or unverified items. Externally blocked work remains incomplete: record its blocker and resumption requirements.
- Report concrete outcomes, verification, unresolved work, and material limitations.

Compare post-change checks against the baseline and inspect the final diff. For documentation or skill edits, check structure, references, and instruction consistency; structural success does not prove behavioral reliability. Diagnose failures and iterate before claiming completion.
