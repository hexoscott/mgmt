"""Run with Python 3.11+ and chezmoi."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import tomllib


with tempfile.TemporaryDirectory() as temporary:
    root = Path(temporary)
    repo, home = root / "repo", root / "home"
    repo.mkdir()
    home.mkdir()
    script, sync_script = repo / "bootstrap-chezmoi.sh", repo / "bootstrap-sync.sh"
    for copied in (script, sync_script):
        shutil.copyfile(Path(__file__).with_name(copied.name), copied)
    source = repo / "dotfiles"
    files = {
        ".claude/settings.json": "{}\n",
        ".claude/CLAUDE.md": "Instructions\n",
        ".claude/skills/example/SKILL.md": "Claude skill\n",
        ".codex/hooks.json": '{"hooks": {}}\n',
        ".codex/skills/example/SKILL.md": "Codex skill\n",
        ".pi/agent/settings.json": "{}\n",
        ".pi/agent/models.json": "{}\n",
        ".pi/agent/extensions/example/index.ts": "// Pi extension\n",
    }
    synced_files = {
        ".claude/skills/synced/example/useful/SKILL.md": "Source skill\n",
        ".claude/skills/synced/example/useful/scripts/read.py": "print('Source resource')\n",
        ".claude/skills/synced/example/manifest.json": '{"origin": "Source"}\n',
        ".claude/skills/superset/skills/example/SKILL.md": "Source Superset skill\n",
    }
    for name, content in (files | synced_files).items():
        path = source / name.replace(".", "dot_", 1)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    portable_codex = source / ".chezmoidata/codex.toml"
    portable_codex.parent.mkdir()
    portable_codex.write_text('[codex]\nmodel = "repo-model"\n')
    codex_modifier = Path("dot_codex/modify_private_config.toml")
    shutil.copyfile(Path(__file__).with_name("dotfiles") / codex_modifier, source / codex_modifier)
    local_codex = home / ".codex/config.toml"
    shutil.copyfile(Path(__file__).with_name("dotfiles") / ".chezmoiignore", source / ".chezmoiignore")
    progress = Path(".claude/skills/synced/example/.last-complete-round")
    progress_source = source / "dot_claude/skills/synced/example/dot_last-complete-round"
    progress_source.parent.mkdir(parents=True, exist_ok=True)
    progress_source.write_text("source marker\n")
    (source / "dot_unrelated").write_text("repo-owned\n")
    env = {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config"),
           "XDG_CACHE_HOME": str(home / ".cache"), "XDG_DATA_HOME": str(home / ".local/share")}

    def run(target=script):
        subprocess.run(["bash", str(target)], env=env, check=True, capture_output=True)

    run()  # Fresh machine: missing directories and files are installed.
    assert tomllib.loads(local_codex.read_text()) == {"model": "repo-model"}
    assert not (home / ".claude/skills/superset").exists(), "Superset must manage its own skills"
    assert not (home / ".claude/skills/synced").exists(), "synced skills must not be installed"
    for name, content in synced_files.items():
        path = home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content.replace("Source", "Local"))
    (home / progress).write_text("local marker\n")
    for name, content in files.items():
        assert (home / name).read_text() == content
        (home / name).write_text(content + "\n")
    local_codex.write_text('''model = "local-model"
developer_instructions = "Keep {{ sample }} as text."
[projects."/local/worktree"]
trust_level = "trusted"
[hooks]
enabled = false
[hooks.state."local-hook"]
trusted_hash = "fixture-hash"
''')
    local_codex_settings = tomllib.loads(local_codex.read_text())
    (home / ".claude/auth.json").write_text("unmanaged\n")
    (home / ".codex/sessions").mkdir()
    (home / ".codex/sessions/session.json").write_text("unmanaged\n")
    (home / ".pi/agent/auth.json").write_text("unmanaged\n")
    (home / ".pi/agent/sessions").mkdir()
    (home / ".pi/agent/sessions/session.json").write_text("unmanaged\n")
    (source / "dot_unrelated").write_text("updated repo-owned\n")
    run()  # Home edits win, while unrelated dotfiles still apply normally.
    run()  # Repeat runs are safe.
    assert tomllib.loads(portable_codex.read_text())["codex"] == {
        "model": "local-model",
        "developer_instructions": "Keep {{ sample }} as text.",
        "hooks": {"enabled": False},
    }, "only portable Codex settings should be backed up"
    assert tomllib.loads(local_codex.read_text()) == local_codex_settings
    for name, content in files.items():
        assert (source / name.replace(".", "dot_", 1)).read_text() == content + "\n"
        assert (home / name).read_text() == content + "\n"
    assert not (source / "dot_claude/auth.json").exists()
    assert not (source / "dot_codex/sessions").exists()
    assert not (source / "dot_pi/agent/auth.json").exists()
    assert not (source / "dot_pi/agent/sessions").exists()
    assert (home / ".unrelated").read_text() == "updated repo-owned\n"
    for name, content in synced_files.items():
        assert (source / name.replace(".", "dot_", 1)).read_text() == content
        assert (home / name).read_text() == content.replace("Source", "Local")
    assert progress_source.read_text() == "source marker\n", "re-add must ignore runtime progress"
    assert (home / progress).read_text() == "local marker\n", "apply must preserve runtime progress"

    portable_codex.write_text('[codex]\nmodel = "new-repo-model"\n')
    subprocess.run(["chezmoi", "apply", str(local_codex)], env=env, check=True, capture_output=True)
    assert tomllib.loads(local_codex.read_text()) == {
        "model": "new-repo-model",
        "projects": local_codex_settings["projects"],
        "hooks": {"state": local_codex_settings["hooks"]["state"]},
    }

    (home / ".claude/CLAUDE.md").write_text("Synced alone\n")
    run(sync_script)  # Sync runs standalone and only copies home edits into the repo.
    assert (source / "dot_claude/CLAUDE.md").read_text() == "Synced alone\n"
    print("PASS: fresh install, portable config, local trust and skills, repeat runs, standalone sync")
