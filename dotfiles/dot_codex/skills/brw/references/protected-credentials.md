# Protected credentials through the host vault

Read this when a browser or native MCP task needs a saved login or secret.
Prefer an existing authorized signed-in session or connector authentication.
Use the host's opaque references for a missing credential; never print a vault
field, copy it into chat, capture it in a screenshot, or put it in a URL, recipe
body, script argument, trace or network dump.

## mx native vault and Bitwarden Password Manager

Discover `mx__secret_store_collections`, `mx__secret_store_items` and
`mx__secret_store_use` by exact name. These tools appear only when secret stores
are enabled for the authenticated workspace. Their absence does not imply
Bitwarden has no provider. Use supported owner configuration to enable it;
never inspect the gateway database or broaden a workspace to bypass a pin.

The native provider is `maix-vault`; Bitwarden is a downstream secret provider
behind the same gateway contract, not an unrestricted plaintext-returning MCP.
Personal accounts use permitted folder IDs, organizations use permitted
collection IDs. Each Bitwarden account needs its own owner-only CLI data
directory, verified server and unlocked session stored through mx's protected
secret input. A browser login and `bw login` are separate sessions. Existing
account login does not by itself unlock the CLI. Consult the host integration
documentation for configuration and its current availability.

List only permitted container/item metadata. Select the exact store, container,
item and field. Prepare one complete consuming action with one
`secret://EXTERNAL_SECRET` placeholder, then request `mx__secret_store_use` with
that action and a concrete reason. Browser-backed owner approval is mandatory
under the current mx contract; an agent, dangerous mode or a generic API token
cannot approve it. Never use brw to approve your own request in the owner's
dashboard. Only after approval does the gateway provide a five-minute, one-use
reference bound to the principal, session, workspace and exact action.

Replace only that placeholder with the returned reference, then dispatch the
unchanged action. Do not reorder a workflow or invent a multi-field grant: the
current contract supplies one field to one action. A flow needing two private
fields requires a separately qualified sequence; a password-only grant does
not prove a username/password or MFA login is supported. Native scope items use
`field:value`; Bitwarden supports `login.username`, `login.password` and exact
custom fields. TOTP presence in metadata does not prove a TOTP consumption API.

## Protected browser action

mx browser injection requires `brw_recipe_run` with an inline recipe, explicit
tab ID and one exact HTTPS origin. Declare the private input, consume it once
as a whole fill/type value, disable captures including failure captures, and
finish with a concrete signed-in-state assertion. A URL-only assertion does not
prove successful login. Read the current recipe schema and
[recipe mechanics](recipes.md); do not substitute direct fill/evaluate calls.

Success exposes only the protected receipt and final assertion. An uncertain
submission must not be replayed. Denial, expiry, item changes or a changed
argument digest require a new approved action when appropriate.

Current mx containment suppresses later ordinary outputs from a downstream
instance that received a secret until daemon restart. The protected receipt
does not reopen arbitrary browsing. Do not restart, reconnect through another
namespace, change transport or read the same page elsewhere to escape this
boundary. Seamless observation after login needs a separately implemented and
verified observation policy. Report this limit before consuming a secret when
the requested workflow depends on subsequent ordinary reads.

For vault organization or deduplication, discover a Bitwarden maintenance skill;
secret injection grants no permission to reorganize or delete vault items.

Official provider mechanics: [Bitwarden Password Manager CLI](https://bitwarden.com/help/cli/).
