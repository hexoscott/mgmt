# Native MCP versus browser routing

Read this before automating an account task when a service MCP may cover it.
The decision is per account and operation, not per vendor.

## Discover and qualify once

Search the gateway for the exact intent and inspect the matching tool schema.
On mx, use `mx__search_tools`, then literal synchronous namespace calls inside
`mx__execute_code`. A registered server with zero advertised tools may support
lazy discovery; search an exact tool before declaring it unavailable. A route
or permission miss grants no authority to use another workspace.

Recall operator routing decisions when available; on mx, search memory for
browser/native MCP routing. Treat previous qualification as evidence to check,
not an account credential or a permanent guarantee. For a new or changed route,
verify:

- Principal: the correct user, organization, tenant, property or account ID.
  A browser profile name and an OAuth owner do not prove delegated mailbox access.
- Operation: exact requested read or mutation, including attachments, rich text,
  special event types and settings when relevant. A report-only API cannot edit.
- Completeness: pagination, server caps, filters, date ranges, timezone and row
  counts. Continue page tokens; truncated output is not a complete inventory.
- Outcome: a bounded read-only probe for connectivity and identity, then the
  requested action's appropriate persisted-state verification.

Reuse a qualified route while these facts remain valid. Avoid testing every
available connector for every routine action. New setup, OAuth grants or account
changes need their own authorization; a routing request does not grant them.

## Keep browser exceptions explicit

Use brw for delegated accounts the MCP cannot access, missing settings or write
operations, UI-only portals, visual/rendered verification, and ordinary browser
work without a better qualified surface. Bot reporting access is not user thread
history access. An API capability described in documentation is a candidate
until the installed connector exposes it and the correct account can use it.

On a page, prefer matching declared page tools, then a verified same-origin API
through the existing browser session, then semantic UI controls. Apply the same
authorization and outcome checks to all three. Never extract cookies or tokens
to manufacture a new native login.

If a read fails, inspect the error once and choose an applicable fallback. Stop
when auth, permission or service state needs operator intervention. After an
ambiguous write, establish whether it persisted before changing transports or
retrying; keep the business-operation key stable. If the result cannot be
determined, report uncertainty instead of repeating the mutation.

## Record evidence that improves the next task

Store a compact private qualification record: service, principal/account handle,
operation, chosen surface, completeness limits, verification date, evidence and
fallback reason. Requalify after principal, permissions, schema or deployment
changes, or a demonstrated capability failure. Keep secrets and session tokens
out of records. Operator-specific account maps belong in private memory or a
private registry bundle, not the brw source.

A healthy native probe proves connectivity, not speed. When speed matters,
compare representative whole tasks with equivalent result quality, including
pagination, retries, model turns and output size. Keep brw if the alternative
does not improve the actual job. Small public reads do not need a benchmark
unless replacing the working route is part of the task.
