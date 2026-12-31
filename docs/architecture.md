# Aegis Engineering 2.0

The interactive Codex session owns interpretation, tool permissions, source edits and the final explanation. A local Python 3.11+ package provides repeatable decisions and durable records. No daemon, second API key or model subprocess is involved.

| Component | Input | Output |
|---|---|---|
| Goal interpreter | Request and Codex refinements | Intent, constraints, observable criteria and risks |
| Context analyzer | Working directory and terms | Bounded file inventory, relevant paths, stack and tool signals |
| Composer | Goal, context and optional local lessons | Validated directed acyclic graph |
| Orchestrator | Ready nodes, profiles and capability registry | Minimal handoffs and exclusive edit ownership |
| Controller | Explicit transitions and reports | Atomic project-local JSON revisions |
| Verifier | Task checks and per-criterion evidence | Four possible outcomes with gaps |
| Learning | Local run history | Recommendations and opt-in planning hints |

Start at [goal interpretation](goal-driven-engineering.md), then [composition](workflow-composition.md), [roles](agent-roles.md), [skills](skill-system.md), [execution](execution-model.md) and [verification](verification-model.md). [Autonomy](autonomy-policy.md) and [security](security-model.md) apply throughout.

Keep model-dependent judgment in instructions. Keep invariants like cycle rejection and gate coverage in code. This separation lets small fixes use one session and allows the same controller to support native delegation when available. The engine is a coordination aid inside the existing trust boundary.
