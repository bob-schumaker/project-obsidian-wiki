"""Safe, explicit migration of verified direct skill copies to the local plugin.

This module deliberately keeps planning separate from mutation.  It is imported
by the canonical helper only; generated plugin copies never receive these
commands.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import uuid
from typing import Any


PLUGIN_ID = "project-obsidian-wiki@project-obsidian-wiki-local"
PLUGIN_NAME = "project-obsidian-wiki"
RUNTIME_SKILLS = (
    "project-obsidian-wiki",
    "obsidian-wiki-init",
    "obsidian-wiki-lint",
    "obsidian-wiki-query",
    "obsidian-wiki-ingest",
)
BOOTSTRAP_SKILL = "obsidian-wiki-install"
MARKER = ".project-obsidian-wiki-install.json"
INTEGRITY = "direct-install-integrity.json"
LEDGER = ".project-obsidian-wiki-install-ledger"
PLAN_SCHEMA_VERSION = 1


class CleanupError(ValueError):
    """A no-write migration refusal with an operator-actionable reason."""


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def digest(value: Any) -> str:
    return hashlib.sha256(canonical(value)).hexdigest()


def file_digest(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def real_directory(path: Path, label: str, *, must_exist: bool = True) -> Path:
    if must_exist and not path.exists():
        raise CleanupError(f"{label} does not exist: {path}")
    if path.is_symlink() or (must_exist and not path.is_dir()):
        raise CleanupError(f"{label} must be a real directory: {path}")
    return path.resolve()


def identity(path: Path) -> dict[str, int]:
    info = path.stat()
    return {"st_dev": info.st_dev, "st_ino": info.st_ino}


def contained(child: Path, parent: Path) -> bool:
    try:
        child.resolve(strict=False).relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def tree_records(root: Path, *, excluded: set[str] | None = None) -> list[dict[str, Any]]:
    ignored = excluded or set()
    if root.is_symlink() or not root.is_dir():
        raise CleanupError(f"skill tree must be a real directory: {root}")
    records: list[dict[str, Any]] = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if rel in ignored:
            continue
        if path.is_symlink():
            raise CleanupError(f"skill tree contains symlink: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise CleanupError(f"skill tree contains special file: {path}")
        records.append({"path": rel, "sha256": file_digest(path), "mode": stat.S_IMODE(path.stat().st_mode)})
    return records


def read_object(path: Path, label: str) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise CleanupError(f"{label} must be a regular file: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CleanupError(f"{label} must contain valid UTF-8 JSON: {path}") from error
    if not isinstance(value, dict):
        raise CleanupError(f"{label} must contain a JSON object: {path}")
    return value


def candidate_state(target: Path, name: str) -> dict[str, Any]:
    path = target / name
    state: dict[str, Any] = {"skill": name, "path": str(path), "status": "absent"}
    if not path.exists() and not path.is_symlink():
        return state
    if path.is_symlink() or not path.is_dir():
        state["status"] = "conflict"
        state["reason"] = "candidate is not a real directory"
        return state
    marker_path = path / MARKER
    try:
        marker = read_object(marker_path, f"{name} marker")
    except CleanupError:
        state["status"] = "legacy-unproven"
        state["reason"] = "missing or invalid installer marker"
        return state
    if marker.get("package") != PLUGIN_NAME or marker.get("skill") != name:
        state["status"] = "conflict"
        state["reason"] = "marker does not name this installer skill"
        return state
    manifest_path = path / INTEGRITY
    if not manifest_path.exists():
        state["status"] = "legacy-unproven"
        state["reason"] = "marker-only install has no integrity manifest"
        return state
    try:
        manifest = read_object(manifest_path, f"{name} integrity manifest")
        instance = manifest.get("install_instance_id")
        required = {"schema_version", "package", "skill", "install_instance_id", "marker_sha256", "files", "tree_digest"}
        if set(manifest) != required or not isinstance(instance, str) or not instance:
            raise CleanupError("integrity manifest schema is invalid")
        if manifest.get("package") != PLUGIN_NAME or manifest.get("skill") != name:
            raise CleanupError("integrity manifest does not name candidate")
        if file_digest(marker_path) != manifest.get("marker_sha256"):
            raise CleanupError("marker digest differs from integrity manifest")
        records = tree_records(path, excluded={INTEGRITY})
        if records != manifest.get("files") or digest(records) != manifest.get("tree_digest"):
            raise CleanupError("candidate file hashes or modes differ from integrity manifest")
        ledger_path = target / LEDGER / f"{instance}.json"
        ledger = read_object(ledger_path, f"{name} external ledger")
        if (
            ledger.get("package") != PLUGIN_NAME
            or ledger.get("skill") != name
            or ledger.get("install_instance_id") != instance
            or ledger.get("target_path") != name
            or ledger.get("target_identity") != identity(path)
            or ledger.get("marker_sha256") != manifest.get("marker_sha256")
            or ledger.get("integrity_sha256") != file_digest(manifest_path)
            or ledger.get("files") != records
        ):
            raise CleanupError("external ledger does not independently verify candidate")
    except CleanupError as error:
        state["status"] = "conflict"
        state["reason"] = str(error)
        return state
    state.update({"status": "eligible", "identity": identity(path), "manifest": manifest, "ledger_path": str(ledger_path)})
    return state


def validate_launcher(path_value: str) -> tuple[Path, dict[str, Any]]:
    supplied = Path(path_value)
    if not supplied.is_absolute():
        raise CleanupError("--codex-bin must be an absolute launcher path")
    if not supplied.exists():
        raise CleanupError(f"--codex-bin does not exist: {supplied}")
    resolved = supplied.resolve()
    if not resolved.is_file() or resolved.is_symlink() or not os.access(resolved, os.X_OK):
        raise CleanupError("resolved --codex-bin target must be a regular executable")
    return resolved, {"supplied": str(supplied), "supplied_identity": identity(supplied), "resolved": str(resolved), "resolved_identity": identity(resolved)}


def plugin_inventory(codex_bin: Path, launcher: dict[str, Any]) -> dict[str, Any]:
    try:
        result = subprocess.run([str(codex_bin), "plugin", "list", "--available", "--json"], capture_output=True, timeout=15, check=False)
    except (OSError, subprocess.TimeoutExpired) as error:
        raise CleanupError(f"Codex plugin inventory failed: {error}") from error
    if result.returncode != 0:
        raise CleanupError("Codex plugin inventory exited nonzero")
    try:
        text = result.stdout.decode("utf-8", errors="strict")
        value = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise CleanupError("Codex plugin inventory must be valid UTF-8 JSON") from error
    entries = value.get("installed") if isinstance(value, dict) and set(value) == {"installed", "available"} else None
    if not isinstance(entries, list):
        raise CleanupError("Codex plugin inventory schema is unknown")
    matches = [item for item in entries if isinstance(item, dict) and item.get("pluginId") == PLUGIN_ID]
    if len(matches) != 1:
        raise CleanupError("Codex plugin inventory must contain exactly one requested plugin ID")
    item = matches[0]
    required = {"pluginId", "name", "marketplaceName", "version", "installed", "enabled", "source", "installPolicy", "authPolicy"}
    allowed = required | {"marketplaceSource"}
    source_value = item.get("source")
    if set(item) - allowed or required - set(item) or item.get("name") != PLUGIN_NAME or item.get("enabled") is not True or item.get("installed") is not True or not isinstance(source_value, dict) or set(source_value) != {"source", "path"} or source_value.get("source") != "local" or not isinstance(source_value.get("path"), str) or not isinstance(item.get("version"), str):
        raise CleanupError("requested plugin is not installed and enabled with the documented inventory schema")
    source = Path(source_value["path"])
    if not source.is_absolute() or source.is_symlink() or not source.is_dir():
        raise CleanupError("requested plugin source must be a real absolute directory")
    return {"launcher": launcher, "raw_sha256": hashlib.sha256(result.stdout).hexdigest(), "record": item, "source_identity": identity(source)}


def verify_plugin_equivalence(inventory: dict[str, Any], candidates: list[dict[str, Any]]) -> dict[str, Any]:
    """Prove the enabled plugin tree is the exact replacement for each candidate."""
    source = Path(inventory["record"]["source"]["path"])
    receipt = read_object(source / "receipts" / "generation.json", "plugin generation receipt")
    required = {
        "plugin", "source_fingerprint", "artifact_digest", "artifacts", "marketplace_entry", "version",
        "renderer_version", "catalog_digest", "selected_skills", "copied_files", "copied_assets", "validation",
    }
    if set(receipt) != required or receipt.get("plugin") != PLUGIN_NAME or receipt.get("version") != inventory["record"]["version"]:
        raise CleanupError("installed plugin receipt is incomplete or version-mismatched")
    artifacts = tree_records(source, excluded={"receipts/generation.json"})
    if artifacts != receipt.get("artifacts") or digest(artifacts) != receipt.get("artifact_digest"):
        raise CleanupError("installed plugin receipt does not verify its source tree")
    selected = receipt.get("selected_skills")
    if selected != list(RUNTIME_SKILLS):
        raise CleanupError("installed plugin does not declare the required runtime cohort")
    evidence: list[dict[str, Any]] = []
    for candidate in candidates:
        if candidate["status"] != "eligible":
            continue
        name = candidate["skill"]
        if name == BOOTSTRAP_SKILL:
            continue
        plugin_tree = source / "skills" / name
        plugin_records = tree_records(plugin_tree)
        direct_records = [record for record in candidate["manifest"]["files"] if record["path"] != MARKER]
        if plugin_records != direct_records:
            raise CleanupError(f"installed plugin tree is not byte/mode-equivalent to direct skill: {name}")
        evidence.append({"skill": name, "tree_sha256": digest(plugin_records)})
    return {"receipt_sha256": file_digest(source / "receipts" / "generation.json"), "source": str(source), "source_identity": identity(source), "members": evidence}


def plan(root: Path, target_value: str, archive_value: str, plugin: str, codex_bin: str, include_bootstrap: bool) -> dict[str, Any]:
    if plugin != PLUGIN_ID:
        raise CleanupError(f"--plugin must be exactly {PLUGIN_ID}")
    if not (root / "plugin-packaging.json").is_file():
        raise CleanupError("cleanup commands require the canonical package repository")
    target = real_directory(Path(target_value).expanduser(), "--target")
    archive = Path(archive_value).expanduser()
    if archive.exists() or archive.is_symlink():
        raise CleanupError("new cleanup --archive must be absent")
    parent = real_directory(archive.parent, "archive parent")
    if archive.name in {"", ".", ".."} or contained(archive, target) or contained(target, archive) or contained(archive, root):
        raise CleanupError("archive must not overlap target or canonical source repository")
    if target.stat().st_dev != parent.stat().st_dev:
        raise CleanupError("archive parent must share the target filesystem")
    codex, launcher = validate_launcher(codex_bin)
    inventory = plugin_inventory(codex, launcher)
    names = (*RUNTIME_SKILLS, BOOTSTRAP_SKILL) if include_bootstrap else RUNTIME_SKILLS
    candidates = [candidate_state(target, name) for name in names]
    equivalence: dict[str, Any] | None = None
    if all(item["status"] == "eligible" for item in candidates):
        try:
            equivalence = verify_plugin_equivalence(inventory, candidates)
        except CleanupError as error:
            for candidate in candidates:
                if candidate["status"] == "eligible":
                    candidate["status"] = "conflict"
                    candidate["reason"] = str(error)
    status = "ready" if all(item["status"] == "eligible" for item in candidates) else "conflict"
    payload: dict[str, Any] = {"schema_version": PLAN_SCHEMA_VERSION, "status": status, "target": str(target), "target_identity": identity(target), "archive": str(archive), "archive_parent_identity": identity(parent), "plugin": plugin, "include_bootstrap": include_bootstrap, "selected_skills": list(names), "candidates": candidates, "inventory": inventory, "plugin_equivalence": equivalence}
    payload["plan_digest"] = digest(payload)
    return payload


def write_atomic(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(canonical(value) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def receipt_path(archive: Path) -> Path:
    return archive / "receipt.json"


def cleanup(root: Path, target_value: str, archive_value: str, plugin: str, codex_bin: str, include_bootstrap: bool, confirmation: str) -> dict[str, Any]:
    current = plan(root, target_value, archive_value, plugin, codex_bin, include_bootstrap)
    if current["status"] != "ready":
        raise CleanupError("cleanup plan is not ready; no paths were changed")
    if confirmation != current["plan_digest"]:
        raise CleanupError("--confirm does not match the recomputed cleanup plan digest")
    archive = Path(current["archive"])
    target = Path(current["target"])
    archive.mkdir()
    skills = archive / "skills"
    skills.mkdir()
    journal = archive.parent / f".project-obsidian-wiki-direct-skill-{uuid.uuid4().hex}.journal.json"
    journal_data = {"schema_version": PLAN_SCHEMA_VERSION, "direction": "cleanup", "phase": "prepared", "target": str(target), "archive": str(archive), "plan_digest": current["plan_digest"], "selected_skills": current["selected_skills"]}
    write_atomic(journal, journal_data)
    moved: list[dict[str, Any]] = []
    try:
        for candidate in current["candidates"]:
            name = candidate["skill"]
            source = target / name
            destination = skills / name
            if identity(source) != candidate["identity"] or destination.exists():
                raise CleanupError(f"candidate changed before archival: {name}")
            os.replace(source, destination)
            moved.append({"skill": name, "original_path": str(source), "archive_path": str(destination), "identity": candidate["identity"], "files": candidate["manifest"]["files"], "tree_digest": candidate["manifest"]["tree_digest"], "ledger_path": candidate["ledger_path"]})
        ledgers = archive / "ledger"
        ledgers.mkdir()
        for member in moved:
            source = Path(member["ledger_path"])
            if not source.is_file() or source.is_symlink():
                raise CleanupError(f"ledger changed before archival: {source}")
            os.replace(source, ledgers / source.name)
        journal_data["phase"] = "archive-verified"
        write_atomic(journal, journal_data)
        receipt = {"schema_version": PLAN_SCHEMA_VERSION, "state": "archived", "migration_id": journal.stem, "plan_digest": current["plan_digest"], "target": str(target), "archive": str(archive), "plugin": plugin, "selected_skills": current["selected_skills"], "members": moved}
        write_atomic(receipt_path(archive), receipt)
        journal.unlink()
        return receipt
    except Exception:
        # Preserve the journal and archive for explicit recovery; never delete data.
        raise


def restore_plan(archive_value: str) -> dict[str, Any]:
    archive = real_directory(Path(archive_value).expanduser(), "--archive")
    receipt = read_object(receipt_path(archive), "archive receipt")
    if receipt.get("schema_version") != PLAN_SCHEMA_VERSION or receipt.get("state") not in {"archived", "restored", "rolled-back"} or not isinstance(receipt.get("members"), list):
        raise CleanupError("archive receipt schema is invalid")
    ready = receipt["state"] == "archived"
    members: list[dict[str, Any]] = []
    for member in receipt["members"]:
        if not isinstance(member, dict) or not isinstance(member.get("skill"), str) or not isinstance(member.get("original_path"), str) or not isinstance(member.get("archive_path"), str):
            raise CleanupError("archive receipt member is invalid")
        source = Path(member["archive_path"])
        destination = Path(member["original_path"])
        member_state = {"skill": member["skill"], "source": str(source), "destination": str(destination), "status": "ready"}
        if not source.is_dir() or source.is_symlink() or destination.exists() or destination.is_symlink():
            member_state["status"] = "conflict"
            ready = False
        members.append(member_state)
    payload: dict[str, Any] = {"schema_version": PLAN_SCHEMA_VERSION, "status": "ready" if ready else "conflict", "archive": str(archive), "receipt_sha256": file_digest(receipt_path(archive)), "receipt_state": receipt["state"], "members": members}
    payload["plan_digest"] = digest(payload)
    return payload


def restore(archive_value: str, confirmation: str) -> dict[str, Any]:
    current = restore_plan(archive_value)
    if current["status"] != "ready" or confirmation != current["plan_digest"]:
        raise CleanupError("restore plan is not ready or --confirm is stale")
    archive = Path(current["archive"])
    receipt = read_object(receipt_path(archive), "archive receipt")
    target = Path(receipt["target"])
    ledger_root = target / LEDGER
    if not ledger_root.is_dir() or ledger_root.is_symlink():
        raise CleanupError("original target ledger directory is missing or unsafe")
    for member in receipt["members"]:
        source = Path(member["archive_path"])
        destination = Path(member["original_path"])
        os.replace(source, destination)
        ledger_source = archive / "ledger" / Path(member["ledger_path"]).name
        os.replace(ledger_source, ledger_root / ledger_source.name)
    receipt["state"] = "restored"
    write_atomic(receipt_path(archive), receipt)
    return receipt


def recovery_plan(archive_value: str) -> dict[str, Any]:
    archive = Path(archive_value).expanduser()
    journals = sorted(archive.parent.glob(".project-obsidian-wiki-direct-skill-*.journal.json"))
    if not journals:
        raise CleanupError("no direct-skill recovery journal exists for this archive")
    matching = []
    for journal in journals:
        value = read_object(journal, "direct-skill migration journal")
        if value.get("archive") == str(archive.resolve(strict=False)):
            matching.append((journal, value))
    if len(matching) != 1:
        raise CleanupError("recovery requires exactly one matching migration journal")
    journal, value = matching[0]
    payload: dict[str, Any] = {"schema_version": PLAN_SCHEMA_VERSION, "status": "recovery-required", "archive": str(archive), "journal": str(journal), "journal_sha256": file_digest(journal), "direction": value.get("direction"), "phase": value.get("phase")}
    payload["plan_digest"] = digest(payload)
    return payload


def recover(archive_value: str, confirmation: str) -> dict[str, Any]:
    current = recovery_plan(archive_value)
    if confirmation != current["plan_digest"]:
        raise CleanupError("--confirm does not match the recovery plan digest")
    journal = Path(current["journal"])
    journal_data = read_object(journal, "direct-skill migration journal")
    target = real_directory(Path(journal_data["target"]), "journal target")
    archive = Path(current["archive"])
    archived_skills = archive / "skills"
    archived_ledgers = archive / "ledger"
    names = journal_data.get("selected_skills")
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise CleanupError("recovery journal selected skills are invalid")
    # Recovery only rolls back a clearly incomplete cleanup: each moved member
    # is present in the archive and absent at its original explicit target.
    for name in names:
        source, destination = archived_skills / name, target / name
        if source.exists() and destination.exists():
            raise CleanupError(f"recovery is ambiguous for {name}: both archive and target exist")
        if source.exists() and (source.is_symlink() or not source.is_dir()):
            raise CleanupError(f"recovery archive member is unsafe: {source}")
    ledger_root = target / LEDGER
    if not ledger_root.is_dir() or ledger_root.is_symlink():
        raise CleanupError("recovery target ledger directory is unsafe")
    restored: list[str] = []
    for name in names:
        source, destination = archived_skills / name, target / name
        if source.exists():
            os.replace(source, destination)
            restored.append(name)
    if archived_ledgers.is_dir() and not archived_ledgers.is_symlink():
        for entry in archived_ledgers.glob("*.json"):
            destination = ledger_root / entry.name
            if destination.exists() or entry.is_symlink() or not entry.is_file():
                raise CleanupError(f"recovery ledger move is unsafe: {entry}")
            os.replace(entry, destination)
    receipt = {"schema_version": PLAN_SCHEMA_VERSION, "state": "rolled-back", "migration_id": journal.stem, "archive": str(archive), "target": str(target), "recovered_skills": restored, "recovery_plan_digest": current["plan_digest"]}
    write_atomic(receipt_path(archive), receipt)
    journal.unlink()
    return receipt
