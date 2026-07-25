"""Deterministic local Codex plugin marketplace renderer.

This module is deliberately standard-library-only. It is invoked by the
repo-local ``obsidian_wiki.py`` helper but refuses to run from generated or
installed plugin trees because it requires the source repository catalog.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
from typing import Any


CATALOG_NAME = "plugin-packaging.json"
JOURNAL_NAME = ".project-obsidian-wiki-plugin-transaction.json"
PLUGIN_NAME = "project-obsidian-wiki"
PLUGIN_SOURCE_PATH = "./plugins/project-obsidian-wiki"
SEMVER_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$")
FAILPOINT_ENV = "PROJECT_OBSIDIAN_WIKI_PLUGIN_FAILPOINT"


class PluginPackagerError(ValueError):
    """Raised for a safe, user-actionable packager refusal."""


def failpoint(name: str) -> None:
    """Test-only interruption hook; unset in normal operation."""
    if os.environ.get(FAILPOINT_ENV) == name:
        raise OSError(f"injected plugin-packager failure at {name}")


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def git_root(cwd: Path) -> Path:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True, text=True, check=False
    )
    if result.returncode != 0 or not result.stdout.strip():
        raise PluginPackagerError("plugin commands must run inside the canonical Git repository")
    return Path(result.stdout.strip()).resolve()


def ensure_regular(path: Path, label: str) -> None:
    if path.is_symlink() or not path.is_file():
        raise PluginPackagerError(f"{label} must be a regular file: {path}")


def relative_safe(path: str, label: str) -> Path:
    candidate = Path(path)
    if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts:
        raise PluginPackagerError(f"{label} must be a contained relative path: {path}")
    return candidate


def read_json(path: Path, label: str) -> dict[str, Any]:
    ensure_regular(path, label)
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PluginPackagerError(f"{label} must contain valid JSON: {path}") from error
    if not isinstance(value, dict):
        raise PluginPackagerError(f"{label} must contain a JSON object: {path}")
    return value


def valid_nonempty(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or "..." in value:
        raise PluginPackagerError(f"{label} must be a non-placeholder string")
    return value


def validate_catalog(root: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    catalog_path = root / CATALOG_NAME
    catalog = read_json(catalog_path, "plugin catalog")
    required = {
        "format_version", "renderer_version", "renderer_files", "marketplace",
        "plugins", "exclusions", "default_description_budget",
    }
    unknown = set(catalog) - required
    missing = required - set(catalog)
    if unknown or missing:
        raise PluginPackagerError(f"plugin catalog fields mismatch; missing={sorted(missing)}, unknown={sorted(unknown)}")
    if catalog["format_version"] != 1 or not isinstance(catalog["renderer_version"], int) or catalog["renderer_version"] < 1:
        raise PluginPackagerError("plugin catalog requires format_version 1 and a positive renderer_version")
    if not isinstance(catalog["default_description_budget"], int) or catalog["default_description_budget"] < 1:
        raise PluginPackagerError("default_description_budget must be a positive integer")
    marketplace = catalog["marketplace"]
    if not isinstance(marketplace, dict) or set(marketplace) != {"name", "display_name"}:
        raise PluginPackagerError("marketplace must contain exactly name and display_name")
    valid_nonempty(marketplace["name"], "marketplace.name")
    valid_nonempty(marketplace["display_name"], "marketplace.display_name")

    renderer_files = catalog["renderer_files"]
    if not isinstance(renderer_files, list) or not renderer_files or renderer_files != sorted(renderer_files):
        raise PluginPackagerError("renderer_files must be a non-empty sorted list")
    for item in renderer_files:
        relative = relative_safe(valid_nonempty(item, "renderer_files entry"), "renderer_files entry")
        ensure_regular(root / relative, "renderer file")

    plugins = catalog["plugins"]
    if not isinstance(plugins, list) or len(plugins) != 1:
        raise PluginPackagerError("plugin catalog currently requires exactly one plugin")
    plugin = plugins[0]
    if not isinstance(plugin, dict):
        raise PluginPackagerError("plugin definition must be an object")
    required_plugin = {"name", "base_version", "description", "members", "author", "interface"}
    allowed_plugin = required_plugin | {"homepage", "repository", "license", "keywords"}
    if set(plugin) - allowed_plugin or required_plugin - set(plugin):
        raise PluginPackagerError("plugin definition has unsupported or missing fields")
    if plugin["name"] != PLUGIN_NAME:
        raise PluginPackagerError(f"plugin name must be {PLUGIN_NAME}")
    if not SEMVER_RE.fullmatch(valid_nonempty(plugin["base_version"], "base_version")):
        raise PluginPackagerError("base_version must be strict SemVer without build metadata")
    valid_nonempty(plugin["description"], "plugin description")
    author = plugin["author"]
    if not isinstance(author, dict) or set(author) - {"name", "url"} or "name" not in author:
        raise PluginPackagerError("author must contain name and optional url")
    valid_nonempty(author["name"], "author.name")
    if "url" in author and not valid_nonempty(author["url"], "author.url").startswith("https://"):
        raise PluginPackagerError("author.url must be https")
    interface = plugin["interface"]
    required_interface = {
        "display_name", "short_description", "long_description", "developer_name", "category", "capabilities",
        "default_prompt", "composer_icon", "logo", "logo_dark",
    }
    if not isinstance(interface, dict) or set(interface) != required_interface:
        raise PluginPackagerError("interface fields are incomplete")
    for key in required_interface - {"capabilities", "default_prompt"}:
        valid_nonempty(interface[key], f"interface.{key}")
    if not isinstance(interface["capabilities"], list) or not interface["capabilities"] or not all(isinstance(item, str) and item for item in interface["capabilities"]):
        raise PluginPackagerError("interface.capabilities must be a non-empty string list")
    prompts = interface["default_prompt"]
    if not isinstance(prompts, list) or not prompts or len(prompts) > 3 or not all(isinstance(item, str) and 0 < len(item) <= 128 for item in prompts):
        raise PluginPackagerError("interface.default_prompt must contain 1-3 prompts of at most 128 characters")
    for key in ("composer_icon", "logo", "logo_dark"):
        asset = relative_safe(valid_nonempty(interface[key], f"interface.{key}"), f"interface.{key}")
        if asset.parts[0] != "assets":
            raise PluginPackagerError(f"interface.{key} must point inside assets/")
        ensure_regular(root / asset, f"interface.{key}")
    for key in ("homepage", "repository"):
        if key in plugin and not valid_nonempty(plugin[key], key).startswith("https://"):
            raise PluginPackagerError(f"{key} must be https")
    if "license" in plugin:
        valid_nonempty(plugin["license"], "license")
    if "keywords" in plugin and (not isinstance(plugin["keywords"], list) or not all(isinstance(item, str) and item for item in plugin["keywords"])):
        raise PluginPackagerError("keywords must be a string list")

    skills_root = root / "skills"
    if skills_root.is_symlink() or not skills_root.is_dir():
        raise PluginPackagerError("canonical skills directory is missing or unsafe")
    active: list[str] = []
    for path in sorted(skills_root.iterdir()):
        if path.is_symlink():
            raise PluginPackagerError(f"canonical skills directory must not contain symlinks: {path}")
        if not path.is_dir():
            raise PluginPackagerError(f"canonical skills directory must contain directories only: {path}")
        skill_file = path / "SKILL.md"
        if skill_file.is_symlink():
            raise PluginPackagerError(f"canonical SKILL.md must not be a symlink: {skill_file}")
        if skill_file.is_file():
            active.append(path.name)
    exclusions = catalog["exclusions"]
    if not isinstance(exclusions, list):
        raise PluginPackagerError("exclusions must be a list")
    excluded: list[str] = []
    for item in exclusions:
        if not isinstance(item, dict) or set(item) != {"name", "reason"}:
            raise PluginPackagerError("each exclusion needs name and reason")
        excluded.append(valid_nonempty(item["name"], "exclusion.name"))
        valid_nonempty(item["reason"], "exclusion.reason")
    members = plugin["members"]
    if not isinstance(members, list) or not members or not all(isinstance(item, str) and item for item in members):
        raise PluginPackagerError("members must be a non-empty string list")
    accounted = members + excluded
    if len(set(accounted)) != len(accounted) or sorted(accounted) != active:
        raise PluginPackagerError("each active skill must appear exactly once in members or exclusions")
    descriptions = [read_skill_description(skills_root / name / "SKILL.md") for name in members]
    if sum(len(value) for value in descriptions) > catalog["default_description_budget"]:
        raise PluginPackagerError("rendered discovery-description budget exceeded")
    return catalog, plugin


def read_skill_description(path: Path) -> str:
    ensure_regular(path, "SKILL.md")
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise PluginPackagerError(f"SKILL.md must start with frontmatter: {path}")
    frontmatter = text.split("---\n", 2)
    if len(frontmatter) < 3:
        raise PluginPackagerError(f"SKILL.md frontmatter is unterminated: {path}")
    match = re.search(r"^description:\s*(.+)$", frontmatter[1], re.MULTILINE)
    if not match:
        raise PluginPackagerError(f"SKILL.md is missing description: {path}")
    return match.group(1).strip()


def collect_skill_files(root: Path, member: str) -> list[dict[str, Any]]:
    source = root / "skills" / member
    if source.is_symlink() or not source.is_dir():
        raise PluginPackagerError(f"skill source is missing or unsafe: {member}")
    entries: list[dict[str, Any]] = []
    for path in sorted(source.rglob("*")):
        relative = path.relative_to(source)
        if "__pycache__" in relative.parts or path.suffix == ".pyc":
            continue
        if path.is_symlink():
            raise PluginPackagerError(f"skill source must not contain symlinks: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise PluginPackagerError(f"skill source must contain regular files only: {path}")
        mode = stat.S_IMODE(path.stat().st_mode)
        entries.append({"member": member, "path": relative.as_posix(), "sha256": sha256_file(path), "mode": mode})
    if not entries:
        raise PluginPackagerError(f"skill source is empty: {member}")
    return entries


def collect_asset_files(root: Path, interface: dict[str, Any]) -> list[dict[str, Any]]:
    """Record the manifest-referenced branding assets once, in stable path order."""
    paths = sorted({relative_safe(interface[key], f"interface.{key}") for key in ("composer_icon", "logo", "logo_dark")})
    entries: list[dict[str, Any]] = []
    for relative in paths:
        source = root / relative
        ensure_regular(source, "branding asset")
        entries.append({"path": relative.as_posix(), "sha256": sha256_file(source), "mode": stat.S_IMODE(source.stat().st_mode)})
    return entries


def build_manifest(plugin: dict[str, Any], version: str) -> dict[str, Any]:
    interface = plugin["interface"]
    rendered: dict[str, Any] = {
        "name": plugin["name"], "version": version, "description": plugin["description"],
        "author": plugin["author"], "skills": "./skills/",
        "interface": {
            "displayName": interface["display_name"], "shortDescription": interface["short_description"],
            "longDescription": interface["long_description"], "developerName": interface["developer_name"],
            "category": interface["category"], "capabilities": interface["capabilities"],
            "defaultPrompt": interface["default_prompt"], "composerIcon": f"./{interface['composer_icon']}",
            "logo": f"./{interface['logo']}", "logoDark": f"./{interface['logo_dark']}",
        },
    }
    for key in ("homepage", "repository", "license", "keywords"):
        if key in plugin:
            rendered[key] = plugin[key]
    return rendered


def build_plan(root: Path) -> dict[str, Any]:
    catalog, plugin = validate_catalog(root)
    files = [entry for member in plugin["members"] for entry in collect_skill_files(root, member)]
    assets = collect_asset_files(root, plugin["interface"])
    renderer_hashes = [{"path": path, "sha256": sha256_file(root / path)} for path in catalog["renderer_files"]]
    fingerprint_input = {
        "format_version": catalog["format_version"], "renderer_version": catalog["renderer_version"],
        "renderer_files": renderer_hashes, "marketplace": catalog["marketplace"],
        "plugin": {key: value for key, value in plugin.items()}, "files": files, "assets": assets,
    }
    fingerprint = sha256_bytes(canonical_json(fingerprint_input))
    version = f"{plugin['base_version']}+codex.{fingerprint[:12]}"
    manifest = build_manifest(plugin, version)
    entry = {
        "name": plugin["name"], "source": {"source": "local", "path": PLUGIN_SOURCE_PATH},
        "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
        "category": plugin["interface"]["category"],
    }
    return {"root": str(root), "catalog": catalog, "plugin": plugin, "files": files, "assets": assets, "fingerprint": fingerprint, "version": version, "manifest": manifest, "marketplace_entry": entry}


def plugin_dir(root: Path) -> Path:
    return root / "plugins" / PLUGIN_NAME


def marketplace_path(root: Path) -> Path:
    return root / ".agents" / "plugins" / "marketplace.json"


def journal_path(root: Path) -> Path:
    return root / "plugins" / JOURNAL_NAME


def journal_backup_paths(root: Path, payload: dict[str, Any]) -> tuple[Path, Path]:
    """Return transaction backups only when both are confined packager paths."""
    plugin_value = payload.get("backup_plugin")
    marketplace_value = payload.get("backup_marketplace")
    if not isinstance(plugin_value, str) or not isinstance(marketplace_value, str):
        raise PluginPackagerError("plugin transaction journal recovery data is incomplete")
    try:
        backup_plugin = root / relative_safe(plugin_value, "journal backup_plugin")
        backup_marketplace = root / relative_safe(marketplace_value, "journal backup_marketplace")
    except PluginPackagerError as error:
        raise PluginPackagerError("plugin transaction journal contains unsafe backup paths") from error
    backup_dir = backup_plugin.parent
    plugin_parent = plugin_dir(root).parent
    if (
        backup_plugin.name != PLUGIN_NAME
        or backup_marketplace.name != "marketplace.json"
        or backup_marketplace.parent != backup_dir
        or backup_dir.parent != plugin_parent
        or not backup_dir.name.startswith(".plugin-backup-")
    ):
        raise PluginPackagerError("plugin transaction journal backup paths are not packager-owned")
    ensure_safe_ancestors(root, backup_plugin)
    return backup_plugin, backup_marketplace


def render_marketplace(catalog: dict[str, Any], entry: dict[str, Any], existing: dict[str, Any] | None) -> dict[str, Any]:
    if existing is None:
        return {"name": catalog["marketplace"]["name"], "interface": {"displayName": catalog["marketplace"]["display_name"]}, "plugins": [entry]}
    if existing.get("name") != catalog["marketplace"]["name"] or not isinstance(existing.get("plugins"), list):
        raise PluginPackagerError("existing marketplace has incompatible name or plugins array")
    names: list[str] = []
    output = dict(existing)
    plugins: list[dict[str, Any]] = []
    found = False
    for item in existing["plugins"]:
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            raise PluginPackagerError("existing marketplace plugin entries must be named objects")
        if item["name"] in names:
            raise PluginPackagerError("existing marketplace has duplicate plugin names")
        names.append(item["name"])
        if item["name"] != PLUGIN_NAME:
            plugins.append(item)
            continue
        if item.get("source") != {"source": "local", "path": PLUGIN_SOURCE_PATH}:
            raise PluginPackagerError("existing marketplace contains a conflicting plugin entry")
        plugins.append(entry)
        found = True
    if not found:
        plugins.append(entry)
    output["plugins"] = plugins
    return output


def marketplace_has_owned_entry(existing: dict[str, Any] | None, entry: dict[str, Any]) -> bool:
    return bool(existing and isinstance(existing.get("plugins"), list) and entry in existing["plugins"])


def artifact_records(tree: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for path in sorted(tree.rglob("*")):
        if path.is_dir():
            continue
        if path.is_symlink() or not path.is_file():
            raise PluginPackagerError(f"generated plugin contains unsafe path: {path}")
        relative = path.relative_to(tree).as_posix()
        if relative == "receipts/generation.json":
            continue
        records.append({"path": relative, "sha256": sha256_file(path), "mode": stat.S_IMODE(path.stat().st_mode)})
    return records


def verify_existing(root: Path, plan: dict[str, Any]) -> tuple[bool, str | None]:
    target = plugin_dir(root)
    if not target.exists():
        return False, None
    if target.is_symlink() or not target.is_dir():
        raise PluginPackagerError("existing plugin destination is foreign or unsafe")
    receipt_path = target / "receipts" / "generation.json"
    receipt = read_json(receipt_path, "generation receipt")
    required = {"plugin", "source_fingerprint", "artifact_digest", "artifacts", "marketplace_entry"}
    if required - set(receipt) or receipt.get("plugin") != PLUGIN_NAME:
        raise PluginPackagerError("existing plugin receipt is incomplete")
    actual = artifact_records(target)
    if actual != receipt["artifacts"] or sha256_bytes(canonical_json(actual)) != receipt["artifact_digest"]:
        raise PluginPackagerError("existing plugin receipt does not verify current generated output")
    prior_entry = receipt.get("marketplace_entry")
    if not isinstance(prior_entry, dict) or prior_entry.get("name") != PLUGIN_NAME or prior_entry.get("source") != {"source": "local", "path": PLUGIN_SOURCE_PATH}:
        raise PluginPackagerError("existing plugin receipt has a conflicting marketplace entry")
    prior_renderer_version = receipt.get("renderer_version")
    if isinstance(prior_renderer_version, int) and prior_renderer_version > plan["catalog"]["renderer_version"]:
        raise PluginPackagerError("renderer_version downgrade refuses existing generated output")
    return True, receipt.get("source_fingerprint") if isinstance(receipt.get("source_fingerprint"), str) else None


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(canonical_json(value) + b"\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def ensure_safe_ancestors(root: Path, target: Path) -> None:
    relative = target.relative_to(root)
    current = root
    for part in relative.parts[:-1]:
        current = current / part
        if current.exists() and (current.is_symlink() or not current.is_dir()):
            raise PluginPackagerError(f"generated output ancestor is unsafe: {current}")


def stage_plugin(root: Path, plan: dict[str, Any], staging_parent: Path) -> Path:
    stage = Path(tempfile.mkdtemp(prefix=".plugin-stage-", dir=staging_parent))
    tree = stage / PLUGIN_NAME
    tree.mkdir()
    for entry in plan["files"]:
        source = root / "skills" / entry["member"] / entry["path"]
        destination = tree / "skills" / entry["member"] / entry["path"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        os.chmod(destination, entry["mode"])
    for entry in plan["assets"]:
        source = root / entry["path"]
        destination = tree / entry["path"]
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        os.chmod(destination, entry["mode"])
    write_json(tree / ".codex-plugin" / "plugin.json", plan["manifest"])
    artifacts = artifact_records(tree)
    receipt = {
        "plugin": PLUGIN_NAME, "source_fingerprint": plan["fingerprint"],
        "artifact_digest": sha256_bytes(canonical_json(artifacts)), "artifacts": artifacts,
        "marketplace_entry": plan["marketplace_entry"], "version": plan["version"],
        "renderer_version": plan["catalog"]["renderer_version"],
        "catalog_digest": sha256_bytes(canonical_json(plan["catalog"])),
        "selected_skills": plan["plugin"]["members"],
        "copied_files": plan["files"], "copied_assets": plan["assets"],
        "validation": {"catalog": "passed", "source_tree": "passed", "artifact": "passed"},
    }
    write_json(tree / "receipts" / "generation.json", receipt)
    return tree


def recover_if_needed(root: Path) -> None:
    journal = journal_path(root)
    if not journal.exists():
        return
    if journal.is_symlink():
        raise PluginPackagerError("plugin transaction journal must not be a symlink")
    payload = read_json(journal, "plugin transaction journal")
    backup_plugin, backup_marketplace = journal_backup_paths(root, payload)
    plugin_was_present = payload.get("plugin_was_present") is True
    marketplace_was_present = payload.get("marketplace_was_present") is True
    target = plugin_dir(root)
    market = marketplace_path(root)
    if not backup_plugin.is_dir() or not backup_marketplace.is_file():
        if payload.get("cleanup_started") is True:
            journal.unlink()
            return
        if recovery_targets_are_consistent(target, market):
            journal.unlink()
            return
        raise PluginPackagerError("plugin transaction journal recovery backups are incomplete")
    failpoint("recovery-before-plugin-restore")
    if target.exists():
        if not generated_tree_is_consistent(target):
            raise PluginPackagerError("plugin transaction journal will not remove an unverified plugin destination")
        shutil.rmtree(target)
    if plugin_was_present:
        shutil.copytree(backup_plugin, target)
    failpoint("recovery-after-plugin-restore")
    if marketplace_was_present:
        market.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(backup_marketplace, market)
    elif market.exists():
        market.unlink()
    failpoint("recovery-after-marketplace-restore")
    failpoint("recovery-before-backup-cleanup")
    payload["cleanup_started"] = True
    write_json(journal, payload)
    failpoint("recovery-after-cleanup-journal-write")
    shutil.rmtree(backup_plugin.parent)
    failpoint("recovery-after-backup-cleanup")
    journal.unlink()
    failpoint("recovery-after-journal-cleanup")


def recovery_targets_are_consistent(target: Path, market: Path) -> bool:
    """Accept a missing-backup recovery only after both generated targets verify."""
    if not generated_tree_is_consistent(target):
        return False
    try:
        receipt = read_json(target / "receipts" / "generation.json", "generation receipt")
        marketplace = read_json(market, "marketplace")
    except PluginPackagerError:
        return False
    entry = receipt.get("marketplace_entry")
    return isinstance(entry, dict) and marketplace_has_owned_entry(marketplace, entry)


def generated_tree_is_consistent(target: Path) -> bool:
    try:
        receipt = read_json(target / "receipts" / "generation.json", "generation receipt")
        artifacts = receipt.get("artifacts")
        return (
            receipt.get("plugin") == PLUGIN_NAME
            and isinstance(artifacts, list)
            and artifact_records(target) == artifacts
            and sha256_bytes(canonical_json(artifacts)) == receipt.get("artifact_digest")
        )
    except PluginPackagerError:
        return False


def plan_result(cwd: Path) -> dict[str, Any]:
    root = git_root(cwd)
    if not (root / CATALOG_NAME).is_file():
        raise PluginPackagerError("plugin commands require the canonical repository plugin-packaging.json")
    canonical_module = root / "skills" / "project-obsidian-wiki" / "scripts" / "plugin_packager.py"
    if Path(__file__).resolve() != canonical_module.resolve():
        raise PluginPackagerError("plugin commands refuse execution from a generated or installed plugin tree")
    journal = journal_path(root)
    if journal.exists():
        return {"status": "recovery-required", "root": str(root), "journal": str(journal)}
    plan = build_plan(root)
    owned, prior_fingerprint = verify_existing(root, plan)
    marketplace = marketplace_path(root)
    existing = read_json(marketplace, "marketplace") if marketplace.exists() else None
    render_marketplace(plan["catalog"], plan["marketplace_entry"], existing)
    plan["status"] = "no-op" if owned and prior_fingerprint == plan["fingerprint"] and marketplace_has_owned_entry(existing, plan["marketplace_entry"]) else "build"
    plan["plugin_dir"] = str(plugin_dir(root))
    plan["marketplace_path"] = str(marketplace)
    return plan


def run_plan(cwd: Path, json_output: bool) -> int:
    try:
        plan = plan_result(cwd)
    except PluginPackagerError as error:
        print(f"Plugin plan conflict: {error}")
        return 2
    if json_output:
        print(json.dumps(plan, indent=2, sort_keys=True))
    elif plan["status"] == "recovery-required":
        print(f"Plugin recovery required: {plan['journal']}")
    else:
        print(f"Plugin plan: {plan['status']}")
        print(f"Plugin: {PLUGIN_NAME} {plan['version']}")
        print(f"Skills: {', '.join(plan['plugin']['members'])}")
        print(f"Marketplace: {plan['marketplace_path']}")
        print("Deferred host actions: inspect/register the marketplace and install through Codex CLI.")
    return 0


def run_build(cwd: Path, dry_run: bool) -> int:
    root = git_root(cwd)
    if dry_run:
        return run_plan(cwd, False)
    try:
        recover_if_needed(root)
        plan = plan_result(cwd)
        if plan["status"] == "recovery-required":
            raise PluginPackagerError("recovery could not complete")
        if plan["status"] == "no-op":
            print(f"Plugin build: no changes ({plan['version']})")
            return 0
        marketplace = marketplace_path(root)
        existing = read_json(marketplace, "marketplace") if marketplace.exists() else None
        rendered_marketplace = render_marketplace(plan["catalog"], plan["marketplace_entry"], existing)
        plugin_parent = plugin_dir(root).parent
        ensure_safe_ancestors(root, plugin_dir(root))
        ensure_safe_ancestors(root, marketplace)
        plugin_parent.mkdir(parents=True, exist_ok=True)
        if plugin_parent.is_symlink():
            raise PluginPackagerError("plugins parent must not be a symlink")
        staged_tree = stage_plugin(root, plan, plugin_parent)
        target = plugin_dir(root)
        backup_dir = Path(tempfile.mkdtemp(prefix=".plugin-backup-", dir=plugin_parent))
        backup_plugin = backup_dir / PLUGIN_NAME
        backup_marketplace = backup_dir / "marketplace.json"
        plugin_was_present = target.exists()
        marketplace_was_present = marketplace.exists()
        if plugin_was_present:
            shutil.copytree(target, backup_plugin)
        else:
            backup_plugin.mkdir()
        if marketplace_was_present:
            backup_marketplace.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(marketplace, backup_marketplace)
        else:
            backup_marketplace.parent.mkdir(parents=True, exist_ok=True)
            backup_marketplace.write_bytes(b"{}\n")
        write_json(journal_path(root), {
            "backup_plugin": backup_plugin.relative_to(root).as_posix(),
            "backup_marketplace": backup_marketplace.relative_to(root).as_posix(),
            "plugin_was_present": plugin_was_present,
            "marketplace_was_present": marketplace_was_present,
        })
        failpoint("after-journal")
        if target.exists():
            shutil.rmtree(target)
        failpoint("after-plugin-removal")
        shutil.move(str(staged_tree), str(target))
        failpoint("after-plugin-promotion")
        write_json(marketplace, rendered_marketplace)
        failpoint("after-marketplace-promotion")
        failpoint("before-journal-cleanup")
        journal_payload = read_json(journal_path(root), "plugin transaction journal")
        journal_payload["cleanup_started"] = True
        write_json(journal_path(root), journal_payload)
        failpoint("after-cleanup-journal-write")
        shutil.rmtree(backup_dir)
        failpoint("after-backup-cleanup")
        journal_path(root).unlink()
        failpoint("after-journal-cleanup")
        print(f"Plugin build: generated {target}")
        print(f"Marketplace: {marketplace}")
        return 0
    except (OSError, PluginPackagerError) as error:
        print(f"Plugin build conflict: {error}")
        return 2
