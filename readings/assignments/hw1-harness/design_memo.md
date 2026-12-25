# HW1 Harness Design Memo

Evidence date: 2026-10-30. Implementation and public-run evidence; final totals and memory inventory are in `runs/final-acceptance-20261030.md`. Model: deepseek-v4-pro, not the course default.

## 1. Retriever: observed ranking errors

I ran show bm25 on three archive queries (runs/bm25-design-20261029.txt). "Thistledown approved bid cap" ranks the correct em-02196 first, but unrelated CAISO price-cap messages enter ranks 4-5. "Skywatch renewal agreement recipient" ranks the original quote em-06021 above the actual delivery/recipient message em-07834. Ironvale ranks the answer first but admits an unrelated article at rank 5. BM25 uses course tokens, deduplicated query terms, k1=1.5, b=0.75, and doc-id tie breaks. It matches lexical overlap, not intent, chronology or thread consistency; follow-up retrieval and reading are necessary. Company-document search uses a separate rare-term overlap score, not this BM25 implementation.

## 2. Tool-call protocol

One JSON object inside [[TOOL_CALL]] and [[/TOOL_CALL]], with name and args, separates prose from one executable call. JSON preserves types; registry validation precedes execution. Invalid/incomplete or multiple calls become visible errors. Final simulation exposed DSML and <tool_call> replies despite instructions. These leading native forms now trigger a corrective protocol error and bounded retry, never heuristic execution. This deliberately narrow detector is not a complete parser for all provider formats.

## 3. Termination

A parsed reply without a call ends send as done, even if its prose merely says "I'll look that up." There is no intent classifier or forced lookup on ordinary text. Recognized malformed calls retry; three consecutive malformed replies stop as malformed. max_turns and the per-send input-plus-output token budget bound work. Budget is checked before a call; a final answer on the call crossing the budget still returns done. Tool failures are observations, not automatic session failures. Native-call detection fixes the observed false finals, not unsupported promises generally.

## 4. Document snippets and windows

Search ranks matched terms inversely by document frequency, deterministically breaking ties by source order. It centers roughly 130 whitespace words near the first matching term, then trims to 150 course tokens. read_doc returns consecutive original lines from start_line, growing up to 1,500 tokens and reporting end_line/total_lines for continuation. Search does not resolve supersession; the agent must retrieve later announcements and compare effective dates. The initial dinner failure showed why the base policy alone is insufficient.

## 5. Terminal observations

The sandbox bounds each stdout/stderr stream at 4 MB. The adapter adds stdout, stderr and exit code, then reserves system/request/message overhead and truncates to a conservative fraction of remaining context, with an explicit marker. The transcript keeps exactly this bounded observation, not a separate full-output artifact; tail counts or errors can be lost. The agent is instructed to obtain counts or requested rows with small read-only queries rather than repeatedly printing an oversized list. It must disclose the display limit and cannot silently write a file after denial.

<!-- PAGE BREAK -->

## 6. Compaction

An append-only transcript is projected into model messages. If it exceeds context_budget, the oldest prefix is summarized first, retaining a contiguous recent suffix. System instructions, the current request, and observations not yet delivered to the model are protected. aux_lm merges bounded event fragments with the prior summary; None falls back to the main LM at session construction. Summary size is capped at 512 tokens and outputs are clipped. Every auxiliary and main input is checked with the course counter. One truncated auxiliary response gets a shorter-instruction retry with identical data; state commits only on success. Impossible budgets fail explicitly. Summaries can still lose semantics; preserving bytes in the transcript is not preserving every fact in the model context.

## 7. Persistent memory

remember appends free-text facts to memory_dir/facts.jsonl; recall ranks token overlap and returns at most five positive matches. Stores are isolated by directory; malformed records are skipped. The evaluation stores contain team/location, personal shorthand and corrected employee-number facts, plus occasional office context. These are useful cross-session facts. However, duplicate writes and old corrected values remain: append-only storage has no structured key, revision or deletion semantics. The answer policy uses the correction and omits superseded alternatives, but this is not database-level conflict resolution. The acceptance note records final memory inspection.

## 8. Approval

In confirm mode, schema-valid read-only tools run without approval: document/email search and reads, email QA and digest. ask_user, remember and recall are exempt; remember writes only the configured agent memory, so it is a deliberate local side effect, not literally read-only. run_terminal always needs approval even for reads. With no approval interface, a write fails closed. Regex deny rules are captured at session creation and checked before approval in both modes. Tool content cannot change them or mode. Read-only flags are trusted host metadata; model text is never an approval. This limits side effects but does not make all retrieved content trustworthy or all regex policies complete.

## 9. Sandbox on this machine

The local probe selected macOS sandbox-exec. A Python write inside the test workspace succeeded; an outside write and a localhost socket connection failed with PermissionError. Evidence: runs/sandbox-design-20261029-probes.json. The profile denies network and writes outside the workspace, hides home/repository reads except explicit workspace/Python/archive allowances, and the runner applies an executable allowlist, sanitized environment, timeout and process-group cleanup. Commands can still read the provided archive, modify permitted workspace files when approved, and consume resources until limits. It is not a hermetic container: some non-home system paths remain readable. If jail detection fails, the implementation falls back to no OS jail; the allowlist alone is not isolation. 

## 10. Limitations and validation

Initial public simulation: 12/20. Failures included native tool syntax, stale policy, unnecessary alternatives, auxiliary truncation and oversized-output loops. Fixes are generic and keep checks, rubric and deny rules unchanged; targeted reruns and the final full run are preserved separately. The final rerun scored 17/20, above the handout threshold of 16, with the full 20-persona records retained under `runs/sim-final-20261029-rerun/`. The final deterministic suite passed 304 tests, with 13 live tests deselected. Persistent memory lacks deduplication and explicit supersession; summaries and head-only truncation lose information; lexical retrieval misses intent; no-call promises still finalize. Zero-priced wrapper fields do not establish free API usage. The final acceptance note records the PDF, dependency, exclusion and packaging checks.
