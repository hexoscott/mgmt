# Bounded observations and reliable actions

Read this for extraction, delayed navigation, ambiguous writes, batch argument shapes or cross-origin frames.

| Need | Start here |
| --- | --- |
| One target | `brw_find` with role/name; `action` performs an exact-one-match operation |
| A page's controls | `brw_snapshot({format:"compact"})`; use JSON when code needs element fields |
| Changes since a snapshot | `brw_snapshot({since:version})` with the same options; check `metadata.delta` |
| Current outcome | `brw_observe` or a targeted assertion |
| Long document | `brw_read({include:["headings"]})`, then `section` and bounded `max_chars` |
| Known ready, short page | `brw_read({settle_ms:0})`; default 800 ms, maximum 5000 |
| Many actions | `brw_batch({tab_id,steps})`; a `focus_tab` step retargets later steps |
| Large JS result | Project fields inside `brw_evaluate`; page a read-only expression with `offset`/`max_bytes`. Each call executes again. CLI `brw eval` keeps a result above 64 KiB in `result_file`. |
| Repeated change checks | `brw_watch_page` and `brw_page_events`; persist the cursor after processing |
| Large screenshot, PDF or download | Save/capture an artifact and return its metadata |

Delta history retains at most eight baselines and 2 MiB of serialized state per
document. Versions expire on daemon restart. Check `metadata.delta_fallback`
when the response is full; do not merge a full snapshot as a delta.

`brw_read` returns prose in `main`, not `text`. `include` accepts an array or
comma-separated string. Follow `next_offset` when output is truncated. A zero
settle budget reads the present DOM; it can return an empty app shell. Use a
specific content wait/assertion when readiness matters.

On apps with delayed redirects, an action completing does not prove the next
screen is ready. Wait for the expected `url:…` and a specific target/text before
reading or acting again. For large navigation menus, use `brw_find`, projected
reads or role-filtered compact snapshots before requesting all controls.

An action's `ok` confirms the input operation completed; `changed_state` can
describe unrelated page changes. Neither proves that a member was added, a
message sent, or a setting saved. Pair the action with an expected-state wait
and a read/assertion of the resulting state before reporting completion. If a
dialog remains open, the error is `outcome_unknown`, or the result carries
`outcome_unknown:true`, inspect the page before retrying a write; a second click
can duplicate an operation that already reached the site.

Prefer the active dialog's controls over similarly named background controls.
The default frontier prioritizes that task scope. A styled native checkbox may
carry `pointer-actionable` while `visible` is false; use its observed ref and
verify its checked state. For repeated discovery, reuse the controls returned
by the preceding action, combine independent reads, and use a bounded batch
with an explicit final assertion when the next steps are already known.

Batch `fill`/`type` take `text`; `select`/`assert_value` take `value`;
`assert_text` needs both `ref` and `text`. A failed step stops the batch: inspect
`ok`, the failing step, its `outcome_unknown` flag and its error before
continuing.

A cross-origin iframe ref has the form `f<i>:<ref>` and needs
`brw_snapshot({include_frames:true})`. Which tools and steps route it on direct
CDP, and the coordinate fallback on the extension bridge, are listed in the
[tool reference](tool-catalogue.md) under `brw_snapshot` and Batching.

Exact signatures and advanced tools (network, debugging, visual evidence,
profiles, assertions and artifacts): [tool catalogue](tool-catalogue.md).
Load only the section you need; do not read the entire catalogue by default.
