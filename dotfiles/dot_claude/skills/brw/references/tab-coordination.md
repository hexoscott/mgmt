# Reusing tabs across agent sessions

Agents sharing a browser route through its shared HTTP daemon with distinct
logical owner identities. MCP proxies supply these identities automatically;
CLI agents supply a stable, distinct `BRW_OWNER_ID` across verbs. Without it,
ordinary CLI invocations share the local user's context. A list row
is discovery metadata; the daemon's exclusive grant authorizes use.

`brw_acquire_tab` selects an existing target in that daemon's configured browser
profile. It does not open, focus, group, move or unpin a tab. Match an exact HTTP(S)
origin, for example:

```json
{"origin":"https://web.whatsapp.com","wait_ms":60000}
```

A single pinned match takes precedence even when it is busy and another matching
tab is free. Otherwise there must be one matching normal-context tab. Multiple
matches require an explicit `tab_id`, which must still match the expected origin.
Titles and domain substrings never establish a match. Explicit tab IDs may select
an incognito target; origin-only selection excludes incognito contexts.

After acquiring, verify the website account when the task depends on an account.
An origin identifies an application, not its signed-in person or organization.
Human navigation can also occur after a grant, so inspect the acquired page before
an account-sensitive action. Existing human takeover and approval guards apply.

The result contains `tab` (including `lease.status: "mine"`) and `waited_ms`. The
tab becomes this session's default for later calls without `tab_id`. A tab in use
by another session remains unavailable until that session releases it or its idle
lease expires. The daemon does not silently choose a duplicate or open another tab.

Release one tab with `brw_release_tab`:

```json
{"tab_id":"the-acquired-target-id"}
```

Release preserves the existing tab and its pin/group/window placement. Keep an
agent-specific tab claimed while work still needs it, and release promptly when
done. `brw_list_tabs` labels tabs `mine`, `leased`, or `available`, redacts other
owners, reports `in_flight` while a handler holds a claim, and reports an idle
`expires_at` when applicable. Native CDP does not report pin state; pin preference
uses actual extension metadata when available.

## Waiting and lifecycle

`wait_ms` defaults to zero (fail immediately) and accepts 0–120000 milliseconds.
Caller cancellation or an earlier caller deadline ends the wait. Waiters are FIFO
per target; a cancelled waiter is removed without blocking later waiters. Each
session can have one blocking acquisition at a time. Ownership cycles are refused
before queueing, so two sessions cannot each wait indefinitely for the other's tab.
No browser I/O or ownership wait runs while the lease mutex is held.

The selected target is revalidated after ownership is granted. If it closed or
changed origin while waiting, acquisition fails and rolls back the unused new
claim. It never substitutes another matching tab after waiting. A tab navigating
toward another origin is also excluded when the extension reports `pending_url`.

Active operations retain their claims until their handlers return. Neither idle
expiry, explicit release, session release nor caller cancellation transfers a
still-executing tab. Multi-tab plans, batches, grouping and context closure retain
all their targets during dispatch. Newly appeared targets stay unavailable while
browser operations register the resulting ownership; existing unrelated tabs
remain usable. A handler that never returns keeps its tab unavailable rather than
allowing overlapping actors.

Idle claims expire after 30 minutes. A call abandoned by its caller renews for at
most 2 minutes after its handler returns. A supervisor should explicitly end a
finished session using `POST /api/session/release`, with its owner header. This
cancels and drains that owner's requests before closing/releasing tabs and rejects
new requests from that owner during the drain. With `close_tabs:true`, only tabs
the daemon opened for the session are closed; pre-existing claimed tabs remain.
The drain is bounded to 30 seconds; failure to drain retains ownership.

Coordination depends on one shared daemon and distinct owner identities. Independent
CDP clients or daemons do not share this in-memory authority. HTTP forwarding
daemons preserve the incoming owner and obtain grants from the browser host;
outer metadata never overrides an upstream refusal. Release and session shutdown
propagate to that host. Ownerless calls through a forwarding daemon are refused. Standalone MCP
transports without a shared HTTP controller do not advertise these tools.

## HTTP and CLI

The HTTP endpoints are `POST /api/browser/acquire_tab` and
`POST /api/browser/release_tab`. Send `X-Brw-Owner` (or the session correlation
header) for both. Selection and waiting use the same lease authority as reads,
input, focus, close, plans and batches.

```sh
brw tab acquire https://web.whatsapp.com --wait-ms 60000
brw tab acquire https://web.whatsapp.com --tab TARGET --wait-ms 60000
brw tab release TARGET
```

`--timeout` may impose an earlier deadline. Without an explicit timeout, CLI and
HTTP-controller acquisition allow headroom above the requested server wait.

Ownerless legacy calls are admitted only while the browser is unclaimed; they
cannot bypass another agent's lease or overlap an identified browser operation.
On a shared browser, supply a distinct owner identity.

Refusals carry codes including `tab_contended`, `tab_pending`, `tab_ambiguous`,
`tab_not_found`, `tab_changed`, `tab_reserved`, `tab_wait_pending`,
`tab_wait_deadlock`, `tab_wait_cancelled`, `session_owner_required` and
`session_releasing`. They do not
authorize an action on the requested tab. A lost response has an unknown outcome;
inspect ownership before issuing another operation.

## Verification

The regression suite exercises simultaneous claims, repeated concurrent handoffs,
FIFO order, cancellation, idle expiry, release during an executing action,
long-running operations, multi-tab reservations, creation before registration,
closed/navigated targets and ownership wait cycles. It checks actual dispatched
effects and final empty queues, not just helper return values.

```sh
go test -race ./internal/http -run 'Test(HTTP.*Tab|AcquireTab|ReleaseAndExpiry)' -count=100 -shuffle=on
BRW_FEATURE_CASE=shared-tab-acquisition go test ./internal/mcp -run 'TestFeatureExercises|TestFeatureCatalogueCoverage'
go test ./internal/extensionbridge -run '^TestBridgeExistingPinnedTabHandoff$'
```

Use the host's heavy-test lock where configured. The MCP scenario uses separate
framed sessions, a chain of real HTTP daemons, a native browser and CLI. The extension
scenario uses a disposable Chromium profile with a real pinned tab, trusted clicks
and an independent backend effect counter. The repository's full `task check`
remains required. Race detection covers executed memory accesses; behavioral
invariants and adversarial scheduling checks cover logical ownership errors.
