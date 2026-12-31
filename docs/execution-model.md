# Execution contract

Use one goal ID per project objective. The parent serializes state changes. A task waits for all dependencies. A consequential task also waits for approval. Start reserves ownership and returns a handoff. A report awaiting review cannot release descendants. Only a passing check or documented observation does that.

On failure the response lists affected descendants and suggests a recovery based on ownership, attempt count and position in the graph. Capture the counterexample. Fix the plan or retry with a reason. For interrupted work inspect the diff and outstanding processes before recovering running tasks for review. Recheck what actually landed. Never replay an interrupted command automatically.

State lives in .aegis under the working directory. A local .gitignore containing * is created there if absent. Keep it private and confirm exclusion before committing. Atomic replacement protects against torn writes. Keep one controller per goal. The controller records decisions, it cannot authenticate a human or grant additional permissions.
