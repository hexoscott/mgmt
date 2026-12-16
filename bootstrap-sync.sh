#!/usr/bin/env bash
# Copy local edits of home-owned managed files back into this repo's dotfiles.
# Idempotent - safe to re-run. Does not apply anything to home.

set -euo pipefail

MGMT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOTFILES_DIR="${MGMT_DIR}/dotfiles"

# Harnesses and other tools edit these in place; home is authoritative.
# re-add updates only managed files, leaving new runtime files untracked.
HOME_OWNED_DIRS=(
  "${HOME}/.claude"
  "${HOME}/.codex"
  "${HOME}/.pi"
)

say() { printf "\033[1;34m==>\033[0m %s\n" "$*"; }

say "Syncing managed files from home: ${HOME_OWNED_DIRS[*]}"
chezmoi re-add --source "${DOTFILES_DIR}" "${HOME_OWNED_DIRS[@]}"

CODEX_CONFIG="${HOME}/.codex/config.toml"
if [[ -f "${CODEX_CONFIG}" ]]; then
  CODEX_BACKUP="${DOTFILES_DIR}/.chezmoidata/codex.toml"
  CODEX_SNAPSHOT="$(chezmoi execute-template --source "${DOTFILES_DIR}" --with-stdin '
    {{- $config := .chezmoi.stdin | fromToml -}}
    {{- $_ := unset $config "projects" -}}
    {{- if hasKey $config "hooks" -}}
      {{- $hooks := get $config "hooks" -}}
      {{- $_ := unset $hooks "state" -}}
      {{- if empty $hooks -}}{{- $_ := unset $config "hooks" -}}{{- end -}}
    {{- end -}}
    {{- toToml (dict "codex" $config) -}}
  ' < "${CODEX_CONFIG}")"
  CODEX_BACKUP_TEMP="$(mktemp "${DOTFILES_DIR}/.codex-config.XXXXXX")"
  trap 'rm -f -- "${CODEX_BACKUP_TEMP}"' EXIT
  printf '%s\n' "${CODEX_SNAPSHOT}" > "${CODEX_BACKUP_TEMP}"
  mv -f -- "${CODEX_BACKUP_TEMP}" "${CODEX_BACKUP}"
fi
