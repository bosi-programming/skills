# New service card

```markdown
---
parent: '<identifier>'
stage: ''            # the parent-line step in flight, or closed
runStatus: 'running' # running | needs-input | blocked | gate | terminal
runQuestion: ''      # the id in ## Open Questions that stopped the run
gate: ''             # the gate name, while runStatus is gate
qaRounds: 0
fixChecks: 0
autoGates: false     # true | false, resolved once from the argument, the key, then false
---

## Sub-issues
| id | repo | branch | base | blocked by | line | card | status | PR |

## Unblock notes

## Decisions

## Open Questions
```
