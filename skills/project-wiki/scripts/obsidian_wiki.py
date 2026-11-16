#!/usr/bin/env python3
import argparse
import base64
import datetime
import dataclasses
import hashlib
import json
import os
import pathlib
import re
import shutil
import sys
import subprocess
import tempfile
import textwrap
import urllib.parse

VERSION = "0.1.0-foundation"
PLAN_FORMAT_VERSION = 1
RECEIPTS_SCHEMA_VERSION = 1
INGEST_PAGE_CAP = 15
DISCOVERY_FORMAT_VERSION = 1
DISCOVERY_MAX_DEPTH = 8
DISCOVERY_MAX_ENTRIES = 5000
DISCOVERY_MAX_FILES = 2000
DISCOVERY_MAX_BYTES = 262144
DISCOVERY_EXTENSIONS = frozenset((".md", ".markdown", ".txt", ".rst"))
DISCOVERY_IGNORED_DIRS = frozenset(
    (
        ".git",
        ".codegraph",
        ".gitnexus",
        ".graphify-snapshots",
        ".venv",
        "node_modules",
        "__pycache__",
    )
)
DISCOVERY_PATH_TOKENS = (
    "adr", "rfc", "design", "decision", "proposal", "architecture", "runbook"
)
DISCOVERY_TEXT_TOKENS = (
    "decision", "rationale", "context", "alternatives", "constraints", "status", "rollout"
)
EXTRACTION_FORMAT_VERSION = 1
EXTRACTION_MAX_ITEMS = 200
EXTRACTION_EXTENSIONS = frozenset((".md", ".markdown"))
EXTRACTION_LABELS = {
    "decision": "decision",
    "decisions": "decision",
    "alternative": "alternative",
    "alternatives": "alternative",
    "rationale": "rationale",
    "constraint": "constraint",
    "constraints": "constraint",
    "term": "term",
    "terms": "term",
    "terminology": "term",
    "entity": "entity",
    "entities": "entity",
    "named entity": "entity",
    "named entities": "entity",
    "uncertainty": "uncertainty",
    "uncertainties": "uncertainty",
    "confidence": "confidence",
    "contradiction": "contradiction",
    "contradictions": "contradiction",
    "competing claim": "contradiction",
    "competing claims": "contradiction",
    "affected concept": "affected_concept",
    "affected concepts": "affected_concept",
    "affected entity": "affected_entity",
    "affected entities": "affected_entity",
    "affected system": "affected_system",
    "affected systems": "affected_system",
    "flow step": "flow_step",
    "flow steps": "flow_step",
    "failure point": "failure_point",
    "failure points": "failure_point",
}


def derive_wiki_root(project_name: str) -> pathlib.Path:
    """Return the repo-local Obsidian vault name for a project directory."""
    kebab_name = re.sub(r"[^a-z0-9]+", "-", project_name.lower()).strip("-")
    return pathlib.Path(f"{kebab_name or 'project'}-llm-wki")


# This value is configured from the resolved Git root before an operational command
# reads or writes a wiki. The initial value keeps module-level path tables valid for
# non-operational commands such as `package` and `--help`.
WIKI_ROOT = derive_wiki_root(pathlib.Path.cwd().name)
REQUIRED_DIRECTORIES = tuple(
    pathlib.Path(path)
    for path in (
        "Wiki",
        "Wiki/sources",
        "Wiki/entities",
        "Wiki/concepts",
        "Wiki/synthesis",
    )
)
REQUIRED_FILES = tuple(
    pathlib.Path(path)
    for path in (
        "Wiki/README.md",
        "Wiki/AGENTS.md",
        "Wiki/index.md",
        "Wiki/log.md",
        "Wiki/overview.md",
        "Wiki/purpose.md",
        "Wiki/concepts/ideas.md",
        "Wiki/sources/.gitkeep",
        "Wiki/entities/.gitkeep",
        "Wiki/concepts/.gitkeep",
        "Wiki/synthesis/.gitkeep",
    )
)
RECOMMENDED_INDEX_LINKS = ("[[overview]]", "[[purpose]]", "[[concepts/ideas]]")
PURPOSE_INDEX_LINK = "[[purpose]]"
PURPOSE_INDEX_LINE = f"- Purpose: {PURPOSE_INDEX_LINK}"
WIKILINK_PATTERN = re.compile(r"\[\[([^\[\]\n]+)\]\]")
TYPED_RELATION_LINE_PATTERN = re.compile(
    r"^- (derived_from|supersedes)::(!?)\[\[([^\[\]\n]+)\]\]$"
)
FENCED_BLOCK_PATTERN = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_SPAN_PATTERN = re.compile(r"(?<!`)`([^`\n]+)`(?!`)")
ISO_DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
PLACEHOLDER_REPO_PATH_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(?:YYYY|MM|DD|NN)(?![A-Za-z0-9])"
)
PRIVATE_KEY_PATTERN = re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
CREDENTIAL_URL_PATTERN = re.compile(
    r"\b[A-Za-z][A-Za-z0-9+.-]*://[^\s:/@]+:[^\s/@]+@[^\s/@]+"
)
SECRET_KEY_NAME_PATTERN = (
    r"(?:[a-z0-9]+[_-])*"
    r"(?:"
    r"password|passwd|pwd|pass|pgpassword|token|bearer|api[_-]?key|access[_-]?key|"
    r"private[_-]?key|secret(?:[_-]?(?:key|access[_-]?key))?"
    r")"
    r"(?:[_-][a-z0-9]+)*"
)
KEY_VALUE_SECRET_PATTERN = re.compile(
    rf"(?i)\b{SECRET_KEY_NAME_PATTERN}\b\s*[:=]\s*['\"]?([^'\"\s#]+)"
)
KNOWN_TOKEN_PATTERN = re.compile(
    r"\b(?:"
    r"sk-[A-Za-z0-9_-]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|"
    r"gh[pousr]_[A-Za-z0-9_]{20,}|"
    r"AKIA[0-9A-Z]{16}"
    r")\b"
)
FRESHNESS_KEY_ATTEMPT_PATTERN = re.compile(r"^[ \t]*(date_updated|updated)(?:[ \t]*(?::|=|$)).*$")
FRESHNESS_SCALAR_PATTERN = re.compile(r"^(date_updated|updated):[ \t]*(\d{4}-\d{2}-\d{2})[ \t]*$")
EVIDENCE_DATE_UPDATED_PATTERN = re.compile(r"^date_updated:[ \t]*(.*?)[ \t]*$")
LINE_REFERENCE_PATTERN = re.compile(
    r"^(?P<path>.+):(?P<line>[1-9][0-9]*)(?:-[1-9][0-9]*)?$"
)
RAW_SIZE_WARNING_BYTES = 100 * 1024
STALE_AFTER_DAYS = 90
CONCEPT_INDUCTION_SOURCE_THRESHOLD = 3
LOG_TITLE_MAX_CHARS = 120
LOG_INSIGHT_MAX_CHARS = 240
SHELL_INTERPOLATION_CHARS = frozenset("$`{}()<>|;&")
INDEX_COVERAGE_DIRECTORIES = (
    "sources",
    "entities",
    "concepts",
    "synthesis",
)
INDEX_COVERAGE_POLICY_PAGES: tuple[pathlib.Path, ...] = ()
INDEX_COVERAGE_EXCLUDED_PAGES = {
    pathlib.Path("README.md"),
    pathlib.Path("AGENTS.md"),
    pathlib.Path("index.md"),
    pathlib.Path("log.md"),
}
TYPED_RELATION_DECLARER_DIRECTORIES = frozenset({"concepts", "synthesis"})
TYPED_RELATION_TARGET_DIRECTORIES = {
    "derived_from": frozenset({"sources", "concepts", "synthesis"}),
    "supersedes": frozenset({"concepts", "synthesis"}),
}
GENERATED_FILES = {
    pathlib.Path("Wiki/overview.md"),
    pathlib.Path("Wiki/sources/.gitkeep"),
    pathlib.Path("Wiki/entities/.gitkeep"),
    pathlib.Path("Wiki/concepts/.gitkeep"),
    pathlib.Path("Wiki/synthesis/.gitkeep"),
}
TEMPLATE_FILES = tuple(
    relative_path
    for relative_path in REQUIRED_FILES
    if relative_path not in GENERATED_FILES
)


def configure_wiki_root(git_root: pathlib.Path) -> None:
    """Configure all scaffold paths for the resolved repository's vault."""
    global WIKI_ROOT, REQUIRED_DIRECTORIES, REQUIRED_FILES, GENERATED_FILES, TEMPLATE_FILES
    WIKI_ROOT = derive_wiki_root(git_root.name)
    REQUIRED_DIRECTORIES = tuple(
        WIKI_ROOT / relative_path
        for relative_path in ("", "sources", "entities", "concepts", "synthesis")
    )
    REQUIRED_FILES = tuple(
        WIKI_ROOT / relative_path
        for relative_path in (
            "README.md",
            "AGENTS.md",
            "index.md",
            "log.md",
            "overview.md",
            "purpose.md",
            "concepts/ideas.md",
            "sources/.gitkeep",
            "entities/.gitkeep",
            "concepts/.gitkeep",
            "synthesis/.gitkeep",
        )
    )
    GENERATED_FILES = {
        WIKI_ROOT / "overview.md",
        WIKI_ROOT / "sources/.gitkeep",
        WIKI_ROOT / "entities/.gitkeep",
        WIKI_ROOT / "concepts/.gitkeep",
        WIKI_ROOT / "synthesis/.gitkeep",
    }
    TEMPLATE_FILES = tuple(
        relative_path
        for relative_path in REQUIRED_FILES
        if relative_path not in GENERATED_FILES
    )
FINDING_FIELDS = ("severity", "code", "path", "message", "remediation")
TEXT_FINDING_LABELS = (
    ("severity", "severity:"),
    ("code", "code:"),
    ("path", "path:"),
    ("message", "message:"),
    ("remediation", "remediation:"),
)
SEVERITY_SORT_RANK = {"error": 0, "warning": 1}
PLACEHOLDER_SECRET_VALUES = {
    "<redacted>",
    "changeme",
    "example",
    "placeholder",
    "redacted",
    "replace-me",
    "your-token",
    "your_token",
}
DISALLOWED_RAW_PHRASES = (
    "active task state",
    "database dump",
    "execution checkpoint",
    "full log",
    "full logs",
    "full transcript",
    "full transcripts",
    "private customer data",
    "private data",
    "unreviewed dump",
)
VIDEO_URL_MARKERS = ("youtube.com", "youtu.be", "vimeo.com")


def planned_command(name: str, phase: str) -> int:
    print(f"{name} is planned for {phase}")
    return 2


def resolve_git_root(cwd: pathlib.Path) -> tuple[pathlib.Path | None, str | None]:
    result = subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout.strip():
        return pathlib.Path(result.stdout.strip()), None
    message = result.stderr.strip() or "not inside a Git worktree"
    return None, message


def resolve_repo_wiki_root(cwd: pathlib.Path) -> tuple[pathlib.Path | None, str | None]:
    git_root, message = resolve_git_root(cwd)
    if git_root is not None:
        configure_wiki_root(git_root)
        return git_root, None
    return None, message


def find_candidate_child_repos(cwd: pathlib.Path) -> list[pathlib.Path]:
    candidates: list[pathlib.Path] = []
    if not cwd.exists() or not cwd.is_dir():
        return candidates

    for child in sorted(cwd.iterdir()):
        if not child.is_dir():
            continue
        if (child / ".git").exists():
            candidates.append(child)
            continue
        root, _message = resolve_git_root(child)
        if root == child.resolve():
            candidates.append(child)
    return candidates


def template_root() -> pathlib.Path:
    return pathlib.Path(__file__).resolve().parents[1] / "assets" / "templates" / "obsidian-wiki"


def load_template_contents() -> tuple[dict[str, str], list[str]]:
    root = template_root()
    contents: dict[str, str] = {}
    missing: list[str] = []
    for target_path in TEMPLATE_FILES:
        template_relative_path = target_path.relative_to(WIKI_ROOT)
        template_path = root / template_relative_path
        if template_path.is_file():
            contents[target_path.as_posix()] = template_path.read_text(
                encoding="utf-8"
            ).replace("Wiki/", f"{WIKI_ROOT}/").replace("Wiki", WIKI_ROOT.as_posix())
        else:
            missing.append(template_relative_path.as_posix())
    return contents, missing


def stamp_init_template_date(content: str, date_updated: str) -> str:
    """Set the freshness date in a scaffold template's frontmatter."""
    frontmatter = re.match(r"\A---\n(.*?)\n---", content, flags=re.DOTALL)
    if frontmatter is None:
        return content
    updated_frontmatter, replacements = re.subn(
        r"(?m)^date_updated:\s*.*$",
        f"date_updated: {date_updated}",
        frontmatter.group(1),
        count=1,
    )
    if replacements == 0:
        return content
    return content[: frontmatter.start(1)] + updated_frontmatter + content[frontmatter.end(1) :]


def format_source_status(sources: list[str]) -> str:
    return ", ".join(sources) if sources else "none"


def build_vault_overview(vault_root: pathlib.Path) -> tuple[str, list[str], list[str]]:
    found: list[str] = []
    skipped: list[str] = []
    for source_name in ("README.md", "AGENTS.md", ".obsidian/app.json"):
        if (vault_root / source_name).is_file():
            found.append(source_name)
        else:
            skipped.append(source_name)

    content = "\n".join(
        [
            "---",
            "type: wiki-overview",
            "tags:",
            "  - wiki/overview",
            f"date_updated: {datetime.date.today().isoformat()}",
            "---",
            "",
            "# Wiki Overview",
            "",
            "This page was seeded during project-wiki init.",
            "",
            f"Sources found: {format_source_status(found)}",
            f"Sources skipped: {format_source_status(skipped)}",
            "",
            f"Raw sources outside {WIKI_ROOT}/ remain authoritative when they disagree with generated wiki pages.",
            "",
        ]
    )
    return content, found, skipped


def build_init_file_contents(
    vault_root: pathlib.Path, template_contents: dict[str, str]
) -> tuple[dict[str, str], list[str], list[str]]:
    today = datetime.date.today().isoformat()
    overview, found_sources, skipped_sources = build_vault_overview(vault_root)
    contents = {
        path: stamp_init_template_date(content, today)
        for path, content in template_contents.items()
    }
    contents[(WIKI_ROOT / "overview.md").as_posix()] = overview
    contents[(WIKI_ROOT / "sources/.gitkeep").as_posix()] = ""
    contents[(WIKI_ROOT / "entities/.gitkeep").as_posix()] = ""
    contents[(WIKI_ROOT / "concepts/.gitkeep").as_posix()] = ""
    contents[(WIKI_ROOT / "synthesis/.gitkeep").as_posix()] = ""
    return contents, found_sources, skipped_sources


def path_is_under(path: pathlib.Path, root: pathlib.Path) -> bool:
    try:
        path.resolve(strict=False).relative_to(root.resolve())
    except ValueError:
        return False
    return True


def path_has_symlink_component(root: pathlib.Path, relative_path: pathlib.Path) -> bool:
    current = root
    for part in relative_path.parts:
        current = current / part
        if current.is_symlink():
            return True
    return False


def wiki_write_file(
    git_root: pathlib.Path, relative_path: pathlib.Path
) -> tuple[pathlib.Path | None, str | None]:
    wiki_root = git_root / WIKI_ROOT
    path = wiki_root / relative_path
    if relative_path.is_absolute() or ".." in relative_path.parts:
        return None, f"{WIKI_ROOT / relative_path}: write target must stay inside Wiki."
    if path_has_symlink_component(wiki_root, relative_path) or not path_is_under(
        path, wiki_root
    ):
        return (
            None,
            f"{WIKI_ROOT / relative_path}: write target must stay inside Wiki and must not be a symlink.",
        )
    if path.exists() and not path.is_file():
        return None, f"{WIKI_ROOT / relative_path}: expected file."
    return path, None


def wiki_write_directory(
    git_root: pathlib.Path, relative_path: pathlib.Path
) -> tuple[pathlib.Path | None, str | None]:
    wiki_root = git_root / WIKI_ROOT
    path = wiki_root / relative_path
    if relative_path.is_absolute() or ".." in relative_path.parts:
        return None, f"{WIKI_ROOT / relative_path}: write target must stay inside Wiki."
    if path_has_symlink_component(wiki_root, relative_path) or not path_is_under(
        path, wiki_root
    ):
        return (
            None,
            f"{WIKI_ROOT / relative_path}: write target must stay inside Wiki and must not be a symlink.",
        )
    if path.exists() and not path.is_dir():
        return None, f"{WIKI_ROOT / relative_path}: expected directory."
    return path, None


def repo_relative_path(path: pathlib.Path | str, git_root: pathlib.Path) -> str:
    if isinstance(path, pathlib.Path):
        try:
            return path.relative_to(git_root).as_posix()
        except ValueError:
            return path.as_posix()
    return str(path)


def make_finding(
    severity: str,
    code: str,
    path: pathlib.Path | str,
    message: str,
    remediation: str,
) -> dict[str, str]:
    return {
        "severity": severity,
        "code": code,
        "path": path.as_posix() if isinstance(path, pathlib.Path) else path,
        "message": message,
        "remediation": remediation,
    }


def collect_wiki_files(
    git_root: pathlib.Path,
) -> tuple[list[pathlib.Path], list[dict[str, str]]]:
    wiki_root = git_root / WIKI_ROOT
    files: list[pathlib.Path] = []
    findings: list[dict[str, str]] = []
    pending = [wiki_root]

    while pending:
        current = pending.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda path: path.as_posix())
        except OSError:
            findings.append(
                make_finding(
                    "error",
                    "unreadable_wiki_directory",
                    repo_relative_path(current, git_root),
                    "Wiki directory could not be listed during lint.",
                    "Fix directory permissions or remove the unreadable directory before running project-wiki lint.",
                )
            )
            continue
        for entry in entries:
            if entry.is_symlink() or not path_is_under(entry, wiki_root):
                continue
            if entry.is_dir():
                pending.append(entry)
            elif entry.is_file():
                files.append(entry)

    return sorted(files, key=lambda path: path.relative_to(git_root).as_posix()), findings


def collect_markdown_files(git_root: pathlib.Path) -> list[pathlib.Path]:
    wiki_files, _findings = collect_wiki_files(git_root)
    return [path for path in wiki_files if path.suffix == ".md"]


def collect_lint_files(git_root: pathlib.Path) -> list[pathlib.Path]:
    return collect_markdown_files(git_root)


def read_wiki_text(
    path: pathlib.Path, git_root: pathlib.Path
) -> tuple[str | None, dict[str, str] | None]:
    relative_path = repo_relative_path(path, git_root)
    try:
        return path.read_text(encoding="utf-8"), None
    except (OSError, UnicodeDecodeError):
        return None, make_finding(
            "error",
            "unreadable_wiki_file",
            relative_path,
            "Wiki file could not be read as UTF-8 text.",
            "Fix file permissions or replace the file with readable UTF-8 text before running project-wiki lint.",
        )


def extract_wikilinks(markdown_text: str) -> list[str]:
    return [match.group(1).strip() for match in WIKILINK_PATTERN.finditer(markdown_text)]


def normalize_wikilink_target(raw_target: str) -> str:
    target = raw_target.split("|", 1)[0].split("#", 1)[0].strip()
    if not target:
        return ""
    pure_target = pathlib.PurePosixPath(target)
    if pure_target.suffix == ".md":
        return pure_target.as_posix()
    return f"{pure_target.as_posix()}.md"


def wikilink_target_error(raw_target: str, normalized_target: str) -> str | None:
    if not normalized_target:
        return "empty target"
    target = pathlib.PurePosixPath(normalized_target)
    if target.is_absolute() or ".." in target.parts:
        return "target must stay inside Wiki"
    return None


@dataclasses.dataclass(frozen=True)
class TypedRelation:
    source_path: pathlib.Path
    line: int
    predicate: str
    raw_target: str
    is_embed: bool


@dataclasses.dataclass(frozen=True)
class RelationAnalysis:
    findings: tuple[dict[str, str], ...]
    valid_relations: frozenset[tuple[str, str, str]]
    valid_supersedes: frozenset[tuple[str, str]]


def is_typed_relation_declarer(
    markdown_file: pathlib.Path, git_root: pathlib.Path
) -> bool:
    relative = markdown_file.relative_to(git_root / WIKI_ROOT)
    return bool(relative.parts) and relative.parts[0] in TYPED_RELATION_DECLARER_DIRECTORIES


def parse_typed_relations(
    markdown_text: str, source_path: pathlib.Path
) -> tuple[list[TypedRelation], list[int]]:
    """Parse the bounded Feature 07 relation section without interpreting Markdown."""
    relations: list[TypedRelation] = []
    malformed_lines: list[int] = []
    in_section = False
    saw_section = False
    fence_marker: str | None = None

    for line_number, line in enumerate(markdown_text.splitlines(), start=1):
        fence_match = FENCED_BLOCK_PATTERN.match(line)
        if fence_marker is not None:
            if fence_match is not None and fence_match.group(1)[0] == fence_marker:
                fence_marker = None
            continue
        if fence_match is not None:
            fence_marker = fence_match.group(1)[0]
            continue
        if line == "## Relations":
            if saw_section:
                malformed_lines.append(line_number)
                in_section = False
            else:
                saw_section = True
                in_section = True
            continue
        if not in_section:
            continue
        if line.startswith("## "):
            in_section = False
            continue
        if not line.strip() or line.startswith("###") or line.startswith(">"):
            continue
        if not line.startswith("- "):
            if line.lstrip().startswith(("- ", "* ", "+ ")):
                malformed_lines.append(line_number)
            continue
        match = TYPED_RELATION_LINE_PATTERN.fullmatch(line)
        if match is None:
            malformed_lines.append(line_number)
            continue
        relations.append(
            TypedRelation(
                source_path=source_path,
                line=line_number,
                predicate=match.group(1),
                raw_target=match.group(3).strip(),
                is_embed=bool(match.group(2)),
            )
        )
    return relations, malformed_lines


def relation_finding(
    code: str,
    relation: TypedRelation,
    git_root: pathlib.Path,
    message: str,
    remediation: str,
) -> dict[str, str]:
    return make_finding(
        "warning",
        code,
        repo_relative_path(relation.source_path, git_root),
        f"Line {relation.line}: {message}",
        remediation,
    )


def analyze_typed_relations(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> RelationAnalysis:
    """Emit advisory Feature 07 diagnostics over resolved relation declarations."""
    wiki_root = git_root / WIKI_ROOT
    findings: list[dict[str, str]] = []
    valid_relations: set[tuple[str, str, str]] = set()
    valid_supersedes: set[tuple[str, str]] = set()

    for markdown_file in markdown_files:
        if not is_typed_relation_declarer(markdown_file, git_root):
            continue
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None
        relations, malformed_lines = parse_typed_relations(markdown_text, markdown_file)
        relative_path = repo_relative_path(markdown_file, git_root)
        for line in malformed_lines:
            findings.append(
                make_finding(
                    "warning",
                    "malformed_typed_relation",
                    relative_path,
                    f"Line {line}: relation declarations use '- predicate::[[target]]' in the sole ## Relations section.",
                    "Use one canonical list line in the sole ## Relations section.",
                )
            )
        for relation in relations:
            if relation.is_embed or any(marker in relation.raw_target for marker in ("|", "#", "^")):
                findings.append(
                    relation_finding(
                        "unsupported_relation_target",
                        relation,
                        git_root,
                        "relation targets must be plain target-note wikilinks without aliases, headings, blocks, or embeds.",
                        "Use a contained target-note link in the permitted endpoint class.",
                    )
                )
                continue
            normalized_target = normalize_wikilink_target(relation.raw_target)
            target_error = wikilink_target_error(relation.raw_target, normalized_target)
            target_path = wiki_root / pathlib.Path(normalized_target)
            if target_error is not None or not path_is_under(target_path, wiki_root):
                findings.append(
                    relation_finding(
                        "unsupported_relation_target",
                        relation,
                        git_root,
                        "relation target must stay inside Wiki.",
                        "Use a contained target-note link in the permitted endpoint class.",
                    )
                )
                continue
            if not target_path.is_file() or target_path.is_symlink():
                findings.append(
                    relation_finding(
                        "missing_relation_target",
                        relation,
                        git_root,
                        f"relation target [[{relation.raw_target}]] does not resolve to a generated Markdown page.",
                        "Create the intended page or correct the target note.",
                    )
                )
                continue
            target_relative = target_path.relative_to(wiki_root)
            if (
                target_path.suffix != ".md"
                or not target_relative.parts
                or target_relative.parts[0]
                not in TYPED_RELATION_TARGET_DIRECTORIES[relation.predicate]
            ):
                findings.append(
                    relation_finding(
                        "unsupported_relation_target",
                        relation,
                        git_root,
                        "relation target is outside the permitted endpoint class.",
                        "Use a contained target-note link in the permitted endpoint class.",
                    )
                )
                continue
            source_relative = relation.source_path.relative_to(wiki_root).as_posix()
            target_name = target_relative.as_posix()
            valid_relations.add((source_relative, relation.predicate, target_name))
            if relation.predicate == "supersedes":
                if source_relative == target_name:
                    findings.append(
                        relation_finding(
                            "supersedes_self_link",
                            relation,
                            git_root,
                            "a supersedes relation cannot target its declaring page.",
                            "Link to the earlier distinct page or remove the relation.",
                        )
                    )
                    valid_relations.discard((source_relative, relation.predicate, target_name))
                    continue
                valid_supersedes.add((source_relative, target_name))

    inbound: dict[str, set[str]] = {}
    adjacency: dict[str, set[str]] = {}
    for source, target in valid_supersedes:
        inbound.setdefault(target, set()).add(source)
        adjacency.setdefault(source, set()).add(target)
    for target, sources in inbound.items():
        if len(sources) > 1:
            for source in sorted(sources):
                findings.append(
                    make_finding(
                        "warning",
                        "multiple_superseders",
                        repo_relative_path(wiki_root / source, git_root),
                        f"A valid supersedes relation targets {WIKI_ROOT / target}, which has multiple distinct superseders.",
                        "Review the manual replacement scopes; lint does not adjudicate them.",
                    )
                )

    def reaches(start: str, target: str) -> bool:
        pending = list(adjacency.get(start, ()))
        visited: set[str] = set()
        while pending:
            current = pending.pop()
            if current == target:
                return True
            if current in visited:
                continue
            visited.add(current)
            pending.extend(adjacency.get(current, ()))
        return False

    for source, target in sorted(valid_supersedes):
        if reaches(target, source):
            findings.append(
                make_finding(
                    "warning",
                    "supersedes_cycle",
                    repo_relative_path(wiki_root / source, git_root),
                    f"A valid supersedes relation from {WIKI_ROOT / source} to {WIKI_ROOT / target} participates in a directed cycle.",
                    "Remove or revise the circular assertion manually.",
                )
            )
    return RelationAnalysis(
        tuple(findings), frozenset(valid_relations), frozenset(valid_supersedes)
    )


def check_broken_wikilinks(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    wiki_root = git_root / WIKI_ROOT
    findings: list[dict[str, str]] = []

    for markdown_file in markdown_files:
        relative_path = repo_relative_path(markdown_file, git_root)
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            findings.append(read_error)
            continue
        assert markdown_text is not None
        for raw_target in extract_wikilinks(markdown_text):
            normalized_target = normalize_wikilink_target(raw_target)
            target_error = wikilink_target_error(raw_target, normalized_target)
            target_path = wiki_root / pathlib.Path(normalized_target)
            if target_error is None and not path_is_under(target_path, wiki_root):
                target_error = "target must stay inside Wiki"
            if (
                target_error is None
                and target_path.is_file()
                and not target_path.is_symlink()
            ):
                continue

            if target_error is None:
                message = (
                    f"Wikilink [[{raw_target}]] points to missing page "
                    f"{WIKI_ROOT / pathlib.Path(normalized_target)}."
                )
                remediation = (
                    f"Create {(WIKI_ROOT / pathlib.Path(normalized_target)).as_posix()} "
                    f"or update the wikilink in {relative_path}."
                )
            else:
                message = f"Wikilink [[{raw_target}]] is invalid: {target_error}."
                remediation = (
                    "Use a wiki-root-relative target that stays inside Wiki, "
                    "for example [[concepts/ideas]]."
                )
            findings.append(
                make_finding(
                    "error",
                    "broken_wikilink",
                    relative_path,
                    message,
                    remediation,
                )
            )

    return findings


def index_link_for_page(wiki_relative_path: pathlib.Path) -> str:
    return f"[[{wiki_relative_path.with_suffix('').as_posix()}]]"


def is_index_coverage_candidate(
    markdown_file: pathlib.Path, git_root: pathlib.Path
) -> bool:
    wiki_root = git_root / WIKI_ROOT
    try:
        wiki_relative_path = markdown_file.relative_to(wiki_root)
    except ValueError:
        return False

    if wiki_relative_path.name == ".gitkeep":
        return False
    if wiki_relative_path in INDEX_COVERAGE_EXCLUDED_PAGES:
        return False
    if wiki_relative_path in INDEX_COVERAGE_POLICY_PAGES:
        return True
    if (
        len(wiki_relative_path.parts) > 1
        and wiki_relative_path.parts[0] in INDEX_COVERAGE_DIRECTORIES
    ):
        return True
    return False


def check_index_coverage(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    wiki_root = git_root / WIKI_ROOT
    index_path = wiki_root / "index.md"
    index_text, read_error = read_wiki_text(index_path, git_root)
    if read_error is not None:
        return [read_error]
    assert index_text is not None

    linked_pages: set[str] = set()
    for raw_target in extract_wikilinks(index_text):
        normalized_target = normalize_wikilink_target(raw_target)
        if wikilink_target_error(raw_target, normalized_target) is None:
            linked_pages.add(normalized_target)

    findings: list[dict[str, str]] = []
    for markdown_file in markdown_files:
        if not is_index_coverage_candidate(markdown_file, git_root):
            continue
        wiki_relative_path = markdown_file.relative_to(wiki_root)
        normalized_path = wiki_relative_path.as_posix()
        if normalized_path in linked_pages:
            continue
        link = index_link_for_page(wiki_relative_path)
        findings.append(
            make_finding(
                "warning",
                "missing_index_entry",
                repo_relative_path(markdown_file, git_root),
                "Main wiki page is not linked from Wiki/index.md.",
                (
                    f"Add {link} to Wiki/index.md when this page is "
                    "durable main wiki knowledge."
                ),
            )
        )
    return findings


def check_purpose_compatibility(git_root: pathlib.Path) -> list[dict[str, str]]:
    """Report missing inert purpose support without mutating a legacy wiki."""
    purpose_path = git_root / WIKI_ROOT / "purpose.md"
    if not purpose_path.is_file() or purpose_path.is_symlink():
        return [
            make_finding(
                "warning",
                "missing_purpose_page",
                repo_relative_path(purpose_path, git_root),
                "Wiki is missing the inert purpose page required by the current scaffold.",
                "Run project-wiki init to add purpose.md without rewriting existing pages.",
            )
        ]

    index_path = git_root / WIKI_ROOT / "index.md"
    index_text, index_error = read_wiki_text(index_path, git_root)
    if index_error is not None or index_text is None or "[[purpose]]" in index_text:
        return []
    return [
        make_finding(
            "warning",
            "missing_purpose_index_link",
            repo_relative_path(index_path, git_root),
            "Wiki purpose page is not linked from the main index.",
            "Add - Purpose: [[purpose]] to index.md without changing existing content.",
        )
    ]


def check_raw_file_sizes(
    git_root: pathlib.Path, wiki_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    wiki_root = git_root / WIKI_ROOT
    findings: list[dict[str, str]] = []
    for wiki_file in wiki_files:
        wiki_relative_path = wiki_file.relative_to(wiki_root)
        if not wiki_relative_path.parts or wiki_relative_path.parts[0] not in {
            "raw",
            "sources",
        }:
            continue
        try:
            size = wiki_file.stat().st_size
        except OSError:
            continue
        if size <= RAW_SIZE_WARNING_BYTES:
            continue
        findings.append(
            make_finding(
                "warning",
                "oversized_raw_file",
                repo_relative_path(wiki_file, git_root),
                f"Raw file is {size} bytes, larger than {RAW_SIZE_WARNING_BYTES} bytes.",
                "Replace large raw material with a curated excerpt or summarize it in a durable wiki page.",
            )
        )
    return findings


def is_placeholder_secret_value(value: str) -> bool:
    normalized = value.strip().strip("'\"").lower()
    return normalized in PLACEHOLDER_SECRET_VALUES or normalized.startswith(
        ("example_", "example-", "your_", "your-")
    )


def has_secret_like_content(text: str) -> bool:
    if PRIVATE_KEY_PATTERN.search(text) or CREDENTIAL_URL_PATTERN.search(text):
        return True
    if KNOWN_TOKEN_PATTERN.search(text):
        return True
    for match in KEY_VALUE_SECRET_PATTERN.finditer(text):
        if not is_placeholder_secret_value(match.group(1)):
            return True
    return False


def check_secret_like_content(
    git_root: pathlib.Path, wiki_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for wiki_file in wiki_files:
        relative_path = repo_relative_path(wiki_file, git_root)
        text, read_error = read_wiki_text(wiki_file, git_root)
        if read_error is not None:
            findings.append(read_error)
            continue
        assert text is not None
        if not has_secret_like_content(text):
            continue
        findings.append(
            make_finding(
                "warning",
                "secret_like_content",
                relative_path,
                "Wiki file contains high-confidence secret-looking material.",
                "Remove or redact the unsafe material before committing the wiki.",
            )
        )
    return findings


def parse_updated_frontmatter(markdown_text: str) -> datetime.date | None:
    lines = markdown_text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None

    frontmatter_lines: list[str] = []
    for line in lines[1:]:
        if line.strip() == "---":
            break
        frontmatter_lines.append(line)
    else:
        return None

    attempts: dict[str, list[datetime.date | None]] = {"date_updated": [], "updated": []}
    for line in frontmatter_lines:
        attempt = FRESHNESS_KEY_ATTEMPT_PATTERN.fullmatch(line)
        if attempt is None:
            continue
        scalar = FRESHNESS_SCALAR_PATTERN.fullmatch(line)
        if scalar is None:
            attempts[attempt.group(1)].append(None)
            continue
        try:
            attempts[scalar.group(1)].append(datetime.date.fromisoformat(scalar.group(2)))
        except ValueError:
            attempts[scalar.group(1)].append(None)
    canonical = attempts["date_updated"]
    if canonical:
        return canonical[0] if len(canonical) == 1 else None
    legacy = attempts["updated"]
    return legacy[0] if len(legacy) == 1 else None


def frontmatter_scalar_values(markdown_text: str) -> tuple[dict[str, list[str]], bool]:
    """Read only simple scalar frontmatter lines without a YAML dependency."""
    lines = markdown_text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, False
    values: dict[str, list[str]] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return values, True
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*):[ \t]*(\S*)[ \t]*", line)
        if match is not None:
            values.setdefault(match.group(1), []).append(match.group(2))
    return values, False


def is_interpretive_page(markdown_file: pathlib.Path, git_root: pathlib.Path) -> bool:
    relative = markdown_file.relative_to(git_root / WIKI_ROOT)
    return relative.parts[:1] in {("concepts",), ("synthesis",)}


def heading_count(markdown_text: str, heading: str) -> int:
    return sum(
        1
        for line in markdown_text.splitlines()
        if line.strip() == f"## {heading}"
    )


def check_quality_contract(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path], relation_analysis: RelationAnalysis
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    allowed_confidence = {"high", "medium", "low", "uncertain"}
    for markdown_file in markdown_files:
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None
        values, closed = frontmatter_scalar_values(markdown_text)
        contract = values.get("quality_contract")
        if contract is not None and "v2" in contract:
            relative_path = repo_relative_path(markdown_file, git_root)
            in_scope = is_interpretive_page(markdown_file, git_root)
            if not in_scope:
                findings.append(make_finding("warning", "quality_contract_v2_out_of_scope", relative_path, "quality_contract: v2 is limited to concepts/ and synthesis/ pages.", "Move the declaration to an interpretive page or remove it."))
            confidence, reviewed, basis = values.get("confidence"), values.get("human_reviewed"), values.get("evidence_basis")
            valid_scalars = contract == ["v2"] and closed and confidence is not None and len(confidence) == 1 and confidence[0] in allowed_confidence and reviewed in (["true"], ["false"]) and basis is not None and len(basis) == 1 and basis[0] in {"direct", "inference", "hypothesis"}
            if not valid_scalars:
                findings.append(make_finding("warning", "invalid_quality_contract_v2", relative_path, "quality_contract: v2 requires one valid confidence, human_reviewed, and evidence_basis scalar.", "Provide exactly one quality_contract: v2 and one valid scalar for each required field."))
            if in_scope and valid_scalars:
                if basis[0] in {"direct", "inference"} and not any(source == markdown_file.relative_to(git_root / WIKI_ROOT).as_posix() and predicate == "derived_from" and target.startswith("sources/") for source, predicate, target in relation_analysis.valid_relations):
                    findings.append(make_finding("warning", "missing_v2_source_provenance", relative_path, "A direct or inference v2 page needs a resolved derived_from relation to sources/.", "Add one or more canonical source-summary relations."))
                if basis[0] == "hypothesis" and (reviewed != ["false"] or confidence[0] not in {"low", "uncertain"}):
                    findings.append(make_finding("warning", "invalid_v2_hypothesis_state", relative_path, "A v2 hypothesis must be unreviewed with low or uncertain confidence.", "Keep it unreviewed and low/uncertain, or select the evidence basis that matches its support."))
            if in_scope:
                for heading, code in (("Counter-arguments", "missing_counter_arguments"), ("Data gaps", "missing_data_gaps")):
                    if heading_count(markdown_text, heading) != 1:
                        findings.append(make_finding("warning", code, relative_path, f"A v2 interpretive page must contain exactly one {heading} section.", f"Add one ## {heading} section."))
            continue
        if contract != ["v1"]:
            continue
        relative_path = repo_relative_path(markdown_file, git_root)
        confidence = values.get("confidence")
        human_reviewed = values.get("human_reviewed")
        if (
            not closed
            or confidence is None
            or len(confidence) != 1
            or confidence[0] not in allowed_confidence
            or human_reviewed is None
            or human_reviewed not in (["true"], ["false"])
        ):
            findings.append(
                make_finding(
                    "warning",
                    "invalid_quality_metadata",
                    relative_path,
                    "quality_contract: v1 requires one valid confidence and human_reviewed scalar.",
                    "Correct the v1 quality frontmatter manually.",
                )
            )
        if not is_interpretive_page(markdown_file, git_root):
            continue
        if heading_count(markdown_text, "Counter-arguments") != 1:
            findings.append(
                make_finding(
                    "warning",
                    "missing_counter_arguments",
                    relative_path,
                    "A v1 interpretive page must contain exactly one Counter-arguments section.",
                    "Add one ## Counter-arguments section with evidence or an explicit absence statement.",
                )
            )
        if heading_count(markdown_text, "Data gaps") != 1:
            findings.append(
                make_finding(
                    "warning",
                    "missing_data_gaps",
                    relative_path,
                    "A v1 interpretive page must contain exactly one Data gaps section.",
                    "Add one ## Data gaps section with known limitations or an explicit absence statement.",
                )
            )
    return findings


LIFECYCLE_STATES = {"draft", "review-needed", "accepted", "superseded"}


def check_lifecycle_metadata(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for markdown_file in markdown_files:
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None
        values, closed = frontmatter_scalar_values(markdown_text)
        lifecycle = values.get("lifecycle")
        if lifecycle is None:
            continue
        relative_path = repo_relative_path(markdown_file, git_root)
        if not is_interpretive_page(markdown_file, git_root):
            findings.append(
                make_finding(
                    "warning",
                    "lifecycle_out_of_scope",
                    relative_path,
                    "lifecycle metadata is limited to concepts/ and synthesis/ pages.",
                    "Remove lifecycle metadata from this page or move the declaration to an interpretive page.",
                )
            )
        elif not closed or len(lifecycle) != 1 or lifecycle[0] not in LIFECYCLE_STATES:
            findings.append(
                make_finding(
                    "warning",
                    "invalid_lifecycle_metadata",
                    relative_path,
                    "lifecycle requires exactly one allowed scalar: draft, review-needed, accepted, or superseded.",
                    "Correct the lifecycle frontmatter manually; automation does not set or transition lifecycle state.",
                )
            )
    return findings


def is_health_eligible_page(markdown_file: pathlib.Path, git_root: pathlib.Path) -> bool:
    relative = markdown_file.relative_to(git_root / WIKI_ROOT)
    return relative.as_posix() == "purpose.md" or relative.parts[:1] in {
        ("sources",),
        ("entities",),
        ("concepts",),
        ("synthesis",),
    }


def check_orphan_wiki_pages(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    wiki_root = git_root / WIKI_ROOT
    eligible = [path for path in markdown_files if is_health_eligible_page(path, git_root)]
    eligible_by_relative = {
        path.relative_to(wiki_root).as_posix(): path for path in eligible
    }
    inbound: set[str] = set()
    for markdown_file in markdown_files:
        relative_source = markdown_file.relative_to(wiki_root).as_posix()
        if not is_health_eligible_page(markdown_file, git_root) and relative_source != "index.md":
            continue
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None
        for raw_target in extract_wikilinks(markdown_text):
            normalized_target = normalize_wikilink_target(raw_target)
            if wikilink_target_error(raw_target, normalized_target) is None:
                inbound.add(normalized_target)
    findings: list[dict[str, str]] = []
    for relative, page in sorted(eligible_by_relative.items()):
        if relative in inbound:
            continue
        findings.append(
            make_finding(
                "warning",
                "orphan_wiki_page",
                repo_relative_path(page, git_root),
                "Eligible generated wiki page has no inbound resolved wikilink.",
                "Add a meaningful inbound wikilink or document an exemption in a later specification.",
            )
        )
    return findings


def normalized_page_basename(markdown_file: pathlib.Path) -> str:
    basename = markdown_file.stem.casefold()
    return re.sub(r"\s+", " ", basename).strip()


def check_possible_duplicate_page_names(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    groups: dict[str, list[pathlib.Path]] = {}
    for markdown_file in markdown_files:
        if is_health_eligible_page(markdown_file, git_root):
            groups.setdefault(normalized_page_basename(markdown_file), []).append(markdown_file)
    findings: list[dict[str, str]] = []
    for pages in groups.values():
        if len(pages) < 2:
            continue
        for page in sorted(pages, key=lambda path: repo_relative_path(path, git_root)):
            findings.append(
                make_finding(
                    "warning",
                    "possible_duplicate_page_name",
                    repo_relative_path(page, git_root),
                    "Eligible wiki pages share the same normalized filename.",
                    "Review the pages; keep both, rename one, or merge only through a separately authorized change.",
                )
            )
    return findings


def check_stale_pages(
    git_root: pathlib.Path,
    markdown_files: list[pathlib.Path],
    effective_date: datetime.date | None = None,
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    today = effective_date or datetime.date.today()
    for markdown_file in markdown_files:
        relative_path = repo_relative_path(markdown_file, git_root)
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None
        updated = parse_updated_frontmatter(markdown_text)
        if updated is None:
            continue
        if today - updated <= datetime.timedelta(days=STALE_AFTER_DAYS):
            continue
        findings.append(
            make_finding(
                "warning",
                "stale_page",
                relative_path,
                f"Wiki page updated date {updated.isoformat()} is older than {STALE_AFTER_DAYS} days.",
                "review the page against current repo files and update date_updated: only after validation.",
            )
        )
    return findings


def check_concept_induction(git_root: pathlib.Path) -> list[dict[str, str]]:
    """Warn when factual source coverage has outgrown durable interpretation."""
    wiki_root = git_root / WIKI_ROOT
    sources_root = wiki_root / "sources"
    concepts_root = wiki_root / "concepts"
    source_count = len(
        [path for path in sources_root.glob("*.md") if path.is_file() and not path.is_symlink()]
    )
    durable_concepts = [
        path
        for path in concepts_root.glob("*.md")
        if path.is_file() and not path.is_symlink() and path.name != "ideas.md"
    ]
    if source_count < CONCEPT_INDUCTION_SOURCE_THRESHOLD or durable_concepts:
        return []
    return [
        make_finding(
            "warning",
            "concept_induction_needed",
            repo_relative_path(sources_root, git_root),
            (
                f"{source_count} source summaries exist, but no durable concept page "
                "has been created beyond concepts/ideas.md."
            ),
            (
                "Review recurring themes across the sources; create or update a concept "
                "page with source_count, or record --concept-review none-warranted on "
                "the next ingest after documenting why no durable concept is supported."
            ),
        )
    ]


def is_markdown_fence(line: str) -> bool:
    return markdown_fence_marker(line) is not None


def markdown_fence_marker(line: str) -> str | None:
    stripped = line.lstrip()
    if stripped.startswith("```"):
        return "```"
    if stripped.startswith("~~~"):
        return "~~~"
    return None


def extract_markdown_code_references(markdown_text: str) -> list[str]:
    references: list[str] = []
    active_fence_marker: str | None = None
    for line in markdown_text.splitlines():
        fence_marker = markdown_fence_marker(line)
        if active_fence_marker is not None:
            if fence_marker == active_fence_marker:
                active_fence_marker = None
                continue
            reference = line.strip()
            if reference:
                references.append(reference)
            continue
        if fence_marker is not None:
            active_fence_marker = fence_marker
            continue
        for match in INLINE_CODE_SPAN_PATTERN.finditer(line):
            reference = match.group(1).strip()
            if reference:
                references.append(reference)
    return references


def normalize_repo_path_candidate(reference: str) -> str | None:
    candidate = reference.strip()
    line_reference = LINE_REFERENCE_PATTERN.fullmatch(candidate)
    if line_reference is not None:
        candidate = line_reference.group("path")
    if candidate.startswith("./"):
        candidate = candidate[2:]
    if not candidate or "/" not in candidate:
        return None
    if candidate.endswith("/"):
        return None
    if any(character.isspace() for character in candidate):
        return None
    if candidate.startswith(("Wiki/", "../", "/", "~", "http://", "https://")):
        return None
    if any(character in candidate for character in SHELL_INTERPOLATION_CHARS):
        return None
    if PLACEHOLDER_REPO_PATH_PATTERN.search(candidate):
        return None

    pure_path = pathlib.PurePosixPath(candidate)
    if pure_path.is_absolute() or ".." in pure_path.parts:
        return None
    return pure_path.as_posix()


def check_repo_path_drift(
    git_root: pathlib.Path, markdown_files: list[pathlib.Path]
) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    for markdown_file in markdown_files:
        relative_path = repo_relative_path(markdown_file, git_root)
        markdown_text, read_error = read_wiki_text(markdown_file, git_root)
        if read_error is not None:
            continue
        assert markdown_text is not None

        seen_candidates: set[str] = set()
        for reference in extract_markdown_code_references(markdown_text):
            candidate = normalize_repo_path_candidate(reference)
            if candidate is None or candidate in seen_candidates:
                continue
            seen_candidates.add(candidate)
            candidate_path = git_root / pathlib.Path(candidate)
            if not path_is_under(candidate_path, git_root):
                continue
            if candidate_path.exists():
                continue
            findings.append(
                make_finding(
                    "warning",
                    "missing_repo_path",
                    relative_path,
                    f"Wiki reference points to missing repo path {candidate}.",
                    (
                        "Verify whether the wiki reference is stale, update the "
                        "wiki after checking current repo files, or remove the "
                        "reference if it is only an example."
                    ),
                )
            )
    return findings


def find_init_conflicts(git_root: pathlib.Path) -> list[str]:
    conflicts: list[str] = []
    for relative_path in REQUIRED_DIRECTORIES:
        path = git_root / relative_path
        if path.is_symlink():
            conflicts.append(
                f"{relative_path.as_posix()}: expected real directory, found symlink"
            )
        elif path.exists() and not path.is_dir():
            conflicts.append(
                f"{relative_path.as_posix()}: expected directory, found file"
            )
        elif path.exists() and not path_is_under(path, git_root):
            conflicts.append(f"{relative_path.as_posix()}: resolves outside Git root")
    for relative_path in REQUIRED_FILES:
        path = git_root / relative_path
        if path.is_symlink():
            conflicts.append(
                f"{relative_path.as_posix()}: expected real file, found symlink"
            )
        elif path.exists() and not path.is_file():
            conflicts.append(
                f"{relative_path.as_posix()}: expected file, found directory"
            )
        elif path.exists() and not path_is_under(path, git_root):
            conflicts.append(f"{relative_path.as_posix()}: resolves outside Git root")
    return conflicts


def collect_missing_index_links(git_root: pathlib.Path) -> tuple[list[str], str | None]:
    index_path = git_root / WIKI_ROOT / "index.md"
    if not index_path.is_file():
        return [], None

    try:
        index_text = index_path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [], f"{WIKI_ROOT}/index.md: expected UTF-8 markdown, could not read"
    return [link for link in RECOMMENDED_INDEX_LINKS if link not in index_text], None


def append_missing_purpose_index_link(git_root: pathlib.Path) -> tuple[list[str], str | None]:
    index_path = git_root / WIKI_ROOT / "index.md"
    if not index_path.is_file() or index_path.is_symlink():
        return [], None

    try:
        index_text = index_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return [], f"{WIKI_ROOT}/index.md: expected readable UTF-8 markdown, could not update"

    if PURPOSE_INDEX_LINK in index_text:
        return [], None

    separator = "" if index_text.endswith("\n") else "\n"
    try:
        with index_path.open("a", encoding="utf-8") as handle:
            handle.write(f"{separator}{PURPOSE_INDEX_LINE}\n")
    except OSError:
        return [], f"{WIKI_ROOT}/index.md: could not append purpose link"
    return [PURPOSE_INDEX_LINK], None


def collect_init_paths(
    git_root: pathlib.Path,
) -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    create: list[pathlib.Path] = []
    skip: list[pathlib.Path] = []
    for relative_path in (*REQUIRED_DIRECTORIES, *REQUIRED_FILES):
        if (git_root / relative_path).exists():
            skip.append(relative_path)
        else:
            create.append(relative_path)
    return create, skip


def create_file_if_missing(path: pathlib.Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def apply_init_plan(
    git_root: pathlib.Path, file_contents: dict[str, str]
) -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    created: list[pathlib.Path] = []
    skipped: list[pathlib.Path] = []

    for relative_path in REQUIRED_DIRECTORIES:
        path = git_root / relative_path
        if path.exists():
            skipped.append(relative_path)
            continue
        path.mkdir(parents=True, exist_ok=True)
        created.append(relative_path)

    for relative_path in REQUIRED_FILES:
        path = git_root / relative_path
        content = file_contents[relative_path.as_posix()]
        if create_file_if_missing(path, content):
            created.append(relative_path)
        else:
            skipped.append(relative_path)

    return created, skipped


def print_path_section(heading: str, paths: list[pathlib.Path]) -> None:
    print(heading)
    if not paths:
        print("- (none)")
        return
    for path in paths:
        print(f"- {path.as_posix()}")


def print_text_section(heading: str, items: list[str]) -> None:
    print(heading)
    if not items:
        print("- (none)")
        return
    for item in items:
        print(f"- {item}")


def print_source_status(found: list[str], skipped: list[str]) -> None:
    print(f"Sources found: {format_source_status(found)}")
    print(f"Skipped sources: {format_source_status(skipped)}")


def sort_findings(findings: list[dict[str, str]]) -> list[dict[str, str]]:
    return sorted(
        findings,
        key=lambda finding: (
            SEVERITY_SORT_RANK.get(finding["severity"], 99),
            finding["path"],
            finding["code"],
            finding["message"],
        ),
    )


def render_text_findings(findings: list[dict[str, str]], quiet: bool) -> None:
    sorted_findings = sort_findings(findings)
    if not sorted_findings:
        if not quiet:
            print(f"No issues found in {WIKI_ROOT}/")
        return

    for index, finding in enumerate(sorted_findings):
        if index:
            print()
        for key, label in TEXT_FINDING_LABELS:
            print(f"{label} {finding[key]}")


REVIEW_COMPONENTS = (
    ("stale_date", 3, "Revalidate against current repository files and cited evidence."),
    ("missing_repo_path", 3, "Verify, update, or remove the stale path reference."),
    ("superseded_by_relation", 2, "Review the old page's replacement scope; preserve history."),
    ("hypothesis_basis", 1, "Seek direct evidence or retain it explicitly as a low-confidence hypothesis."),
    ("low_confidence", 1, "Recheck evidence, counter-arguments, and data gaps."),
)


def build_review_plan(git_root: pathlib.Path, markdown_files: list[pathlib.Path], findings: list[dict[str, str]], relations: RelationAnalysis) -> list[dict[str, object]]:
    finding_codes = {(f["path"], f["code"]) for f in findings}
    inbound = {target for _source, target in relations.valid_supersedes}
    items = []
    for page in markdown_files:
        path = repo_relative_path(page, git_root)
        text, error = read_wiki_text(page, git_root)
        if error is not None or text is None:
            continue
        values, closed = frontmatter_scalar_values(text)
        contract, confidence, reviewed, basis = values.get("quality_contract"), values.get("confidence"), values.get("human_reviewed"), values.get("evidence_basis")
        v1_valid = contract == ["v1"] and confidence is not None and len(confidence) == 1 and confidence[0] in {"high", "medium", "low", "uncertain"} and reviewed in (["true"], ["false"])
        v2_valid = contract == ["v2"] and closed and is_interpretive_page(page, git_root) and confidence is not None and len(confidence) == 1 and reviewed in (["true"], ["false"]) and basis is not None and len(basis) == 1
        source = page.relative_to(git_root / WIKI_ROOT).as_posix()
        if v2_valid and basis[0] in {"direct", "inference"}:
            v2_valid = any(s == source and p == "derived_from" and t.startswith("sources/") for s, p, t in relations.valid_relations)
        components = []
        if (path, "stale_page") in finding_codes: components.append(REVIEW_COMPONENTS[0])
        if (path, "missing_repo_path") in finding_codes: components.append(REVIEW_COMPONENTS[1])
        if source in inbound: components.append(REVIEW_COMPONENTS[2])
        if v2_valid and basis == ["hypothesis"] and reviewed == ["false"] and confidence and confidence[0] in {"low", "uncertain"}: components.append(REVIEW_COMPONENTS[3])
        if (v1_valid or v2_valid) and confidence and confidence[0] in {"low", "uncertain"}: components.append(REVIEW_COMPONENTS[4])
        if components:
            items.append({"path": path, "score": sum(c[1] for c in components), "components": [{"code": c[0], "score": c[1], "action": c[2]} for c in components]})
    return sorted(items, key=lambda item: (-item["score"], item["path"]))


def render_json_findings(findings: list[dict[str, str]], review_plan: list[dict[str, object]] | None = None) -> None:
    sorted_findings = sort_findings(findings)
    payload: dict[str, object] = {"findings": sorted_findings}
    if review_plan is not None: payload["review_plan"] = {"items": review_plan}
    print(json.dumps(payload, indent=2, sort_keys=True))


def render_findings(findings: list[dict[str, str]], as_json: bool, quiet: bool) -> None:
    if as_json:
        render_json_findings(findings)
    else:
        render_text_findings(findings, quiet)


def lint_exit_code(findings: list[dict[str, str]]) -> int:
    return 1 if any(finding["severity"] == "error" for finding in findings) else 0


def check_incomplete_ingest_transaction(git_root: pathlib.Path) -> list[dict[str, str]]:
    transaction = git_root / WIKI_ROOT / "synthesis" / ".ingest-transaction"
    if not transaction.exists() and not transaction.is_symlink():
        return []
    return [
        make_finding(
            "error",
            "incomplete_ingest_transaction",
            repo_relative_path(transaction, git_root),
            "An interrupted ingest transaction requires rollback recovery.",
            "Run project-wiki ingest --recover --rollback before analyze or apply.",
        )
    ]


def run_lint(args) -> int:
    cwd = pathlib.Path.cwd()
    git_root, message = resolve_repo_wiki_root(cwd)
    if git_root is None:
        print("No git repository found for current directory.")
        if message:
            print(message)
        return 2

    wiki_root = git_root / WIKI_ROOT
    if (
        not wiki_root.exists()
        or not wiki_root.is_dir()
        or wiki_root.is_symlink()
        or not path_is_under(wiki_root, git_root)
    ):
        print(f"No {WIKI_ROOT} directory found in the resolved Git root.")
        return 2

    markdown_files, findings, relation_analysis, _read_error_findings = analyze_lint(git_root)
    if args.review_plan:
        plan = build_review_plan(git_root, markdown_files, findings, relation_analysis)
        if args.json:
            render_json_findings(findings, plan)
        else:
            render_text_findings(findings, args.quiet)
            print("\nReview plan:")
            if not plan:
                print("- (no pages require review)")
            for item in plan:
                print(f"- {item['path']} | score: {item['score']}")
                for component in item["components"]:
                    print(f"  - {component['code']} (+{component['score']}): {component['action']}")
    else:
        render_findings(findings, args.json, args.quiet)
    return lint_exit_code(findings)


def analyze_lint(
    git_root: pathlib.Path,
    effective_date: datetime.date | None = None,
    include_lifecycle: bool = True,
) -> tuple[list[pathlib.Path], list[dict[str, str]], RelationAnalysis, list[dict[str, str]]]:
    """Assemble the lint evidence once for normal lint and review artifacts."""
    wiki_files, inventory_findings = collect_wiki_files(git_root)
    readable_wiki_files: list[pathlib.Path] = []
    read_error_findings: list[dict[str, str]] = []
    unreadable_wiki_files: set[pathlib.Path] = set()
    for wiki_file in wiki_files:
        _text, read_error = read_wiki_text(wiki_file, git_root)
        if read_error is not None:
            read_error_findings.append(read_error)
            unreadable_wiki_files.add(wiki_file)
        else:
            readable_wiki_files.append(wiki_file)
    markdown_files = [path for path in readable_wiki_files if path.suffix == ".md"]
    wiki_root = git_root / WIKI_ROOT
    index_coverage_findings = []
    if wiki_root / "index.md" not in unreadable_wiki_files:
        index_coverage_findings = check_index_coverage(git_root, markdown_files)
    relation_analysis = analyze_typed_relations(git_root, markdown_files)
    lifecycle_findings = (
        check_lifecycle_metadata(git_root, markdown_files) if include_lifecycle else []
    )
    findings = [
        *inventory_findings,
        *read_error_findings,
        *check_broken_wikilinks(git_root, markdown_files),
        *relation_analysis.findings,
        *index_coverage_findings,
        *check_purpose_compatibility(git_root),
        *check_raw_file_sizes(git_root, readable_wiki_files),
        *check_secret_like_content(git_root, readable_wiki_files),
        *check_stale_pages(git_root, markdown_files, effective_date),
        *lifecycle_findings,
        *check_quality_contract(git_root, markdown_files, relation_analysis),
        *check_orphan_wiki_pages(git_root, markdown_files),
        *check_possible_duplicate_page_names(git_root, markdown_files),
        *check_concept_induction(git_root),
        *check_repo_path_drift(git_root, markdown_files),
        *check_incomplete_ingest_transaction(git_root),
    ]
    return markdown_files, findings, relation_analysis, read_error_findings


def run_review_artifact(args) -> int:
    cwd = pathlib.Path.cwd()
    git_root, message = resolve_repo_wiki_root(cwd)
    if git_root is None:
        print("review-artifact: no report written (code=repository_invalid)")
        if message:
            print(message)
        return 1

    wiki_root = git_root / WIKI_ROOT
    if not wiki_root.is_dir() or wiki_root.is_symlink():
        print("review-artifact: no report written (code=subject_invalid)")
        return 1

    try:
        as_of = datetime.date.fromisoformat(args.as_of)
    except ValueError:
        print("review-artifact: no report written (code=as_of_invalid)")
        return 1
    if as_of.isoformat() != args.as_of:
        print("review-artifact: no report written (code=as_of_invalid)")
        return 1

    subject_argument = pathlib.Path(args.page)
    if (
        subject_argument.is_absolute()
        or ".." in subject_argument.parts
        or subject_argument.suffix != ".md"
        or len(subject_argument.parts) < 2
        or subject_argument.parts[0] not in {"concepts", "synthesis"}
    ):
        print("review-artifact: no report written (code=subject_invalid)")
        return 1
    subject = wiki_root / subject_argument
    if (
        subject.is_symlink()
        or not subject.is_file()
        or not path_is_under(subject.absolute(), wiki_root)
    ):
        print("review-artifact: no report written (code=subject_invalid)")
        return 1
    subject_text, subject_error = read_wiki_text(subject, git_root)
    if subject_error is not None or subject_text is None:
        print("review-artifact: no report written (code=subject_invalid)")
        return 1

    report_path, report_error = safe_external_report_path(
        args.report, git_root, wiki_root
    )
    if report_path is None:
        print("review-artifact: no report written (code=report_invalid)")
        return 1

    markdown_files, findings, relations, read_errors = analyze_lint(
        git_root, as_of, include_lifecycle=False
    )
    if read_errors:
        print("review-artifact: no report written (code=inventory_unreadable)")
        return 1
    if any(finding["code"] == "incomplete_ingest_transaction" for finding in findings):
        print("review-artifact: no report written (code=recovery_incomplete)")
        return 1

    subject_path = repo_relative_path(subject, git_root)
    subject_findings = sort_findings(
        [finding for finding in findings if finding["path"] == subject_path]
    )
    subject_plan = [
        item
        for item in build_review_plan(git_root, markdown_files, findings, relations)
        if item["path"] == subject_path
    ]
    payload = {
        "artifact_kind": "review_artifact",
        "as_of": args.as_of,
        "findings": subject_findings,
        "format_version": 1,
        "profile": "feature10_review_plan_v1",
        "review_plan": {"items": subject_plan},
        "subject": {
            "bytes": len(subject_text.encode("utf-8")),
            "kind": "concept" if subject_argument.parts[0] == "concepts" else "synthesis",
            "path": subject_path,
            "sha256": sha256_bytes(subject.read_bytes()),
        },
        "summary": {
            "findings": len(subject_findings),
            "review_plan_items": len(subject_plan),
        },
    }
    try:
        write_discovery_plan_no_replace(
            report_path, canonical_json_bytes(payload) + b"\n"
        )
    except OSError:
        print("review-artifact: no report written (code=report_invalid)")
        return 1
    print(
        "review-artifact: wrote report "
        f"(findings={len(subject_findings)}, review_plan_items={len(subject_plan)})"
    )
    return 0


def trim_summary_text(value: str, limit: int) -> str:
    summary = " ".join(value.split())
    if len(summary) <= limit:
        return summary
    truncated = summary[:limit].rsplit(" ", 1)[0].rstrip()
    return f"{truncated}..." if truncated else f"{summary[:limit].rstrip()}..."


def wikilink_from_normalized_target(normalized_target: str) -> str:
    return f"[[{pathlib.PurePosixPath(normalized_target).with_suffix('').as_posix()}]]"


def format_wikilink_page(page: str) -> str:
    raw_page = page.strip()
    if raw_page.startswith("[[") and raw_page.endswith("]]"):
        raw_page = raw_page[2:-2]
    normalized_target = normalize_wikilink_target(raw_page)
    target_error = wikilink_target_error(raw_page, normalized_target)
    if target_error is not None:
        raise ValueError(target_error)
    return wikilink_from_normalized_target(normalized_target)


def read_query_index(
    git_root: pathlib.Path,
) -> tuple[str | None, list[str], str | None]:
    wiki_root = git_root / WIKI_ROOT
    if (
        not wiki_root.exists()
        or not wiki_root.is_dir()
        or wiki_root.is_symlink()
        or not path_is_under(wiki_root, git_root)
    ):
        return None, [], f"No {WIKI_ROOT} directory found in the resolved Git root."

    index_path = wiki_root / "index.md"
    if not index_path.is_file() or index_path.is_symlink():
        return None, [], f"No {WIKI_ROOT}/index.md found in the resolved Git root."

    index_text, read_error = read_wiki_text(index_path, git_root)
    if read_error is not None:
        return None, [], read_error["message"]
    assert index_text is not None

    candidate_pages: list[str] = []
    seen_pages: set[str] = set()
    for raw_target in extract_wikilinks(index_text):
        normalized_target = normalize_wikilink_target(raw_target)
        if wikilink_target_error(raw_target, normalized_target) is not None:
            continue
        page = wikilink_from_normalized_target(normalized_target)
        if page not in seen_pages:
            seen_pages.add(page)
            candidate_pages.append(page)
    return index_text, candidate_pages, None


def build_query_packet(git_root: pathlib.Path, question: str) -> dict[str, object]:
    _index_text, candidate_pages, error = read_query_index(git_root)
    if error is not None:
        raise ValueError(error)
    return {
        "question": question,
        "index_path": f"{WIKI_ROOT}/index.md",
        "candidate_pages": candidate_pages,
        "answer_contract": [
            f"Read {WIKI_ROOT}/index.md first.",
            "Direct claims require [[wikilink]] citations.",
            "Put synthesis or inference under a labeled Inference section.",
        ],
        "not_covered_template": [
            f"Say `{WIKI_ROOT}/` does not currently cover the topic.",
            "List pages consulted.",
            "Suggest the source type to ingest next.",
        ],
    }


def parse_evidence_consulted_target(raw_value: str) -> tuple[str | None, str | None]:
    """Return a canonical evidence target without changing generic wikilinks."""
    if "\n" in raw_value or "\r" in raw_value:
        return None, "Evidence consulted page must be a single line."
    value = raw_value.strip()
    if not value:
        return None, "Evidence consulted page must name a target."

    has_open = value.startswith("[[")
    has_close = value.endswith("]]")
    if has_open != has_close:
        return None, "Evidence consulted page brackets must enclose the whole value."
    if has_open:
        value = value[2:-2]
    if "[" in value or "]" in value:
        return None, "Evidence consulted page contains malformed brackets."

    target_and_heading, alias_separator, alias = value.partition("|")
    if alias_separator and (not alias or "|" in alias or "#" in alias):
        return None, "Evidence consulted page has an invalid alias."
    target, heading_separator, heading = target_and_heading.partition("#")
    if heading_separator and (not heading or "#" in heading):
        return None, "Evidence consulted page has an invalid heading."
    if not target:
        return None, "Evidence consulted page must name a target."

    target_suffix = pathlib.PurePosixPath(target).suffix
    if target_suffix not in ("", ".md"):
        return None, "Evidence consulted page must have no suffix or a .md suffix."
    normalized_target = normalize_wikilink_target(target)
    target_error = wikilink_target_error(target, normalized_target)
    if target_error is not None:
        return None, f"Evidence consulted page {target_error}."
    return normalized_target, None


def extract_evidence_date_updated(markdown_text: str) -> str | None:
    """Return one literal date_updated scalar from strict top-of-file metadata."""
    lines = markdown_text.splitlines()
    if not lines or lines[0] != "---":
        return None

    values: list[str] = []
    malformed = False
    closed = False
    for line in lines[1:]:
        if line == "---":
            closed = True
            break
        match = EVIDENCE_DATE_UPDATED_PATTERN.fullmatch(line)
        if match is not None:
            values.append(match.group(1).strip(" \t"))
        elif line.lstrip(" \t").startswith("date_updated"):
            malformed = True
    if not closed or malformed or len(values) != 1 or not values[0]:
        return None
    return values[0]


def build_evidence_packet(
    git_root: pathlib.Path, consulted_pages: list[str]
) -> dict[str, object]:
    """Build a read-only byte-identity receipt for explicitly consulted pages."""
    wiki_root = git_root / WIKI_ROOT
    descriptors: list[dict[str, str | None]] = []
    seen_paths: set[str] = set()
    for raw_page in consulted_pages:
        normalized_target, parse_error = parse_evidence_consulted_target(raw_page)
        if parse_error is not None:
            raise ValueError(parse_error)
        assert normalized_target is not None
        relative_path = pathlib.Path(normalized_target)
        page_path = wiki_root / relative_path
        if (
            path_has_symlink_component(wiki_root, relative_path)
            or not path_is_under(page_path, wiki_root)
            or page_path.is_symlink()
        ):
            raise ValueError("Evidence consulted page must stay inside Wiki and must not be a symlink.")
        if not page_path.is_file():
            raise ValueError("Evidence consulted page must resolve to an existing Markdown file.")
        try:
            raw_bytes = page_path.read_bytes()
            markdown_text = raw_bytes.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            raise ValueError("Evidence consulted page could not be read as UTF-8 text.") from None

        canonical_path = page_path.relative_to(git_root).as_posix()
        if canonical_path in seen_paths:
            continue
        seen_paths.add(canonical_path)
        descriptors.append(
            {
                "path": canonical_path,
                "wikilink": wikilink_from_normalized_target(normalized_target),
                "sha256": sha256_bytes(raw_bytes),
                "date_updated": extract_evidence_date_updated(markdown_text),
            }
        )
    return {"pages": descriptors}


def render_query_packet(packet: dict[str, object], as_json: bool) -> None:
    if as_json:
        print(json.dumps(packet, indent=2, sort_keys=True))
        return

    print(f"Index: {packet['index_path']}")
    print("Candidate pages:")
    candidate_pages = packet["candidate_pages"]
    if isinstance(candidate_pages, list) and candidate_pages:
        for page in candidate_pages:
            print(f"- {page}")
    else:
        print("- (none)")

    print("Answer contract:")
    answer_contract = packet["answer_contract"]
    if isinstance(answer_contract, list):
        for item in answer_contract:
            print(f"- {item}")

    print("Not-covered template:")
    not_covered_template = packet["not_covered_template"]
    if isinstance(not_covered_template, list):
        for item in not_covered_template:
            print(f"- {item}")

    evidence_packet = packet.get("evidence_packet")
    if isinstance(evidence_packet, dict):
        print("Evidence packet:")
        pages = evidence_packet.get("pages")
        if isinstance(pages, list) and pages:
            for page in pages:
                if not isinstance(page, dict):
                    continue
                print(
                    f"- {page['path']} | {page['sha256']} | "
                    f"date_updated: {page['date_updated']}"
                )
        else:
            print("- (none)")


def append_wiki_log_entry(
    git_root: pathlib.Path,
    entry_type: str,
    title: str,
    pages: list[str],
    insight: str,
) -> None:
    log_path, log_error = wiki_write_file(git_root, pathlib.Path("log.md"))
    if log_error is not None:
        raise ValueError(log_error)
    assert log_path is not None
    page_label = "Pages consulted:" if entry_type == "query" else "Pages touched:"
    page_list = ", ".join(format_wikilink_page(page) for page in pages) if pages else "(none)"
    entry_title = trim_summary_text(title, LOG_TITLE_MAX_CHARS)
    entry_insight = trim_summary_text(insight, LOG_INSIGHT_MAX_CHARS)
    entry = "\n".join(
        [
            "",
            f"## [{datetime.date.today().isoformat()}] {entry_type} | {entry_title}",
            f"- {page_label} {page_list}",
            f"- Key insight: {entry_insight}",
            "",
        ]
    )
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(entry)


def run_query(args) -> int:
    cwd = pathlib.Path.cwd()
    git_root, message = resolve_repo_wiki_root(cwd)
    if git_root is None:
        print("No git repository found for current directory.")
        if message:
            print(message)
        return 2

    try:
        packet = build_query_packet(git_root, args.question)
        if args.evidence:
            packet["evidence_packet"] = build_evidence_packet(git_root, args.consulted)
    except ValueError as error:
        print(str(error))
        return 2

    if args.key_insight or args.not_covered:
        source_suggestion = args.suggest_source or "ingest curated source notes"
        if args.not_covered:
            title = f"not-covered: {args.question}"
            insight = (
                f"{WIKI_ROOT}/ does not currently cover this topic; "
                f"next ingest source type: {source_suggestion}."
            )
        else:
            title = args.question
            insight = args.key_insight
        for label, value in (
            ("query title", title),
            ("key insight", insight),
            ("source suggestion", source_suggestion),
            *[
                (f"consulted page {index}", page)
                for index, page in enumerate(args.consulted, 1)
            ],
        ):
            unsafe_error = validate_persisted_wiki_text(label, value)
            if unsafe_error is not None:
                print(unsafe_error)
                return 2
        try:
            append_wiki_log_entry(git_root, "query", title, args.consulted, insight)
        except ValueError as error:
            print(str(error))
            return 2

    render_query_packet(packet, args.json)
    return 0


def is_video_url(url: str) -> bool:
    normalized_url = url.lower()
    return any(marker in normalized_url for marker in VIDEO_URL_MARKERS)


def has_disallowed_raw_policy_content(text: str) -> bool:
    normalized_text = text.lower()
    return any(phrase in normalized_text for phrase in DISALLOWED_RAW_PHRASES)


def unsafe_wiki_text_reason(text: str) -> str | None:
    encoded_size = len(text.encode("utf-8"))
    if encoded_size > RAW_SIZE_WARNING_BYTES:
        return "is larger than the raw size policy allows."
    if has_secret_like_content(text):
        return "contains secret-looking material."
    if has_disallowed_raw_policy_content(text):
        return "appears to contain transcripts, logs, dumps, private data, or active task state."
    return None


def validate_curated_source_text(text: str) -> str | None:
    reason = unsafe_wiki_text_reason(text)
    if reason is not None:
        return f"Unsafe raw material was not stored. Curated source text {reason}"
    return None


def validate_persisted_wiki_text(label: str, value: str) -> str | None:
    if not value:
        return None
    reason = unsafe_wiki_text_reason(value)
    if reason is not None:
        return f"Unsafe wiki content was not stored. {label} {reason}"
    return None


def normalize_source_record(args) -> tuple[dict[str, str] | None, str | None]:
    if not args.text and not args.file and not args.url:
        return None, "Provide one of --text, --file, or --url."
    if args.file and args.text:
        return None, "Use either --file or --text for curated source text, not both."

    source_text = ""
    kind = "text"
    provenance = "inline text"

    if args.file:
        source_path = pathlib.Path(args.file)
        try:
            source_text = source_path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None, f"Could not read curated source file: {args.file}"
        kind = "file"
        provenance = source_path.as_posix()
    elif args.url:
        kind = "url"
        provenance = args.url
        if args.text:
            source_text = args.text
        elif is_video_url(args.url):
            return (
                None,
                "Provide a transcript, summary, or curated notes before ingesting video sources.",
            )
    else:
        source_text = args.text

    if source_text:
        unsafe_error = validate_curated_source_text(source_text)
        if unsafe_error is not None:
            return None, unsafe_error

    return {
        "kind": kind,
        "title": args.title,
        "provenance": provenance,
        "text": source_text,
    }, None


def normalized_content(text: str) -> bytes:
    """Return the stable byte representation used for receipt identity."""
    return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def effective_analysis_date(args) -> tuple[str | None, str | None]:
    requested_date = args.effective_date or datetime.date.today().isoformat()
    if not ISO_DATE_PATTERN.fullmatch(requested_date):
        return None, "--effective-date must use YYYY-MM-DD."
    try:
        datetime.date.fromisoformat(requested_date)
    except ValueError:
        return None, "--effective-date must be a valid calendar date."
    return requested_date, None


def safe_source_locator(args, source_record: dict[str, str], content_digest: str) -> str:
    if source_record["kind"] == "text":
        return f"inline:{content_digest}"
    if source_record["kind"] == "file":
        # The path itself is deliberately not persisted: it may be machine-specific.
        resolved = pathlib.Path(args.file).resolve(strict=True)
        return f"file:{sha256_bytes(str(resolved).encode('utf-8'))}"
    try:
        parsed = urllib.parse.urlsplit(args.url)
        host = (parsed.hostname or "").lower()
        scheme = parsed.scheme.lower()
        path = parsed.path or "/"
        port = parsed.port
    except ValueError as error:
        raise ValueError("invalid URL source locator") from error
    if not scheme or not host:
        raise ValueError("invalid URL source locator")
    port_suffix = f":{port}" if port is not None else ""
    return f"url:{scheme}://{host}{port_suffix}{path}"


def canonical_json_bytes(value: dict[str, object], *, omit_digest: bool = False) -> bytes:
    payload = dict(value)
    if omit_digest:
        payload.pop("plan_digest", None)
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def safe_external_plan_path(plan_argument: str, wiki_root: pathlib.Path) -> tuple[pathlib.Path | None, str | None]:
    plan_path = pathlib.Path(plan_argument)
    if plan_path.exists() or plan_path.is_symlink():
        return None, "Plan file already exists; analysis refuses to overwrite it."
    parent = plan_path.parent
    if not parent.exists() or not parent.is_dir() or parent.is_symlink():
        return None, "Plan parent must exist and be a real non-symlink directory."
    absolute_parent = parent.absolute()
    for ancestor in (absolute_parent, *absolute_parent.parents):
        if ancestor.is_symlink():
            return None, "Plan parent ancestry must not contain a symlink."
    resolved_parent = parent.resolve()
    resolved_plan = resolved_parent / plan_path.name
    if path_is_under(resolved_plan, wiki_root):
        return None, "Plan file must resolve outside the wiki."
    return resolved_plan, None


def safe_external_report_path(
    report_argument: str, git_root: pathlib.Path, wiki_root: pathlib.Path
) -> tuple[pathlib.Path | None, str | None]:
    report_path = pathlib.Path(report_argument)
    if report_path.is_absolute():
        return None, "Report path must be repository-relative."
    if report_path.exists() or report_path.is_symlink():
        return None, "Report file already exists; review-artifact refuses to overwrite it."
    parent = git_root / report_path.parent
    if not parent.exists() or not parent.is_dir() or parent.is_symlink():
        return None, "Report parent must exist and be a real non-symlink directory."
    absolute_parent = parent.absolute()
    for ancestor in (absolute_parent, *absolute_parent.parents):
        if ancestor.is_symlink():
            return None, "Report parent ancestry must not contain a symlink."
    resolved_report = parent.resolve() / report_path.name
    if not path_is_under(resolved_report, git_root):
        return None, "Report file must resolve inside the Git root."
    if path_is_under(resolved_report, wiki_root) or path_is_under(resolved_report, git_root / ".git"):
        return None, "Report file must resolve outside the wiki and Git metadata."
    return resolved_report, None


def planned_output(relative_path: str, before: bytes | None, after: bytes) -> dict[str, str]:
    return {
        "content_base64": base64.b64encode(after).decode("ascii"),
        "content_digest": sha256_bytes(after),
        "expected_pre_state": "absent" if before is None else sha256_bytes(before),
        "path": relative_path,
    }


def receipt_file_data(path: pathlib.Path) -> tuple[dict[str, object] | None, str | None]:
    if not path.exists():
        return {"schema_version": RECEIPTS_SCHEMA_VERSION, "tool_version": VERSION, "receipts": []}, None
    if not path.is_file() or path.is_symlink():
        return None, "Ingest receipts path must be a regular non-symlink file."
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None, "Ingest receipts file is invalid."
    if not isinstance(data, dict) or not isinstance(data.get("receipts"), list):
        return None, "Ingest receipts file is invalid."
    return data, None


def existing_source_page_count(wiki_root: pathlib.Path) -> int:
    source_root = wiki_root / "sources"
    if not source_root.is_dir() or source_root.is_symlink():
        return 0

    count = 0
    pending = [source_root]
    while pending:
        current = pending.pop()
        try:
            entries = sorted(current.iterdir(), key=lambda path: path.as_posix())
        except OSError:
            continue
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir():
                pending.append(entry)
            elif entry.is_file() and entry.suffix == ".md":
                count += 1
    return count


def render_new_interpretive_page(
    page_type: str, title: str, key_idea: str, provenance: str, render_date: str
) -> str:
    """Render the v1 quality-contract scaffold for a new concept or synthesis page."""
    return "\n".join(
        [
            "---",
            f"type: {page_type}",
            "tags:",
            f"  - wiki/{page_type}",
            f"date_updated: {render_date}",
            "source_count: 1",
            "quality_contract: v1",
            "confidence: low",
            "human_reviewed: false",
            "---",
            "",
            f"# {title}",
            "",
            key_idea,
            "",
            f"_Updated from {provenance} {render_date}._",
            "",
            "## Counter-arguments",
            "",
            "No counter-evidence has been recorded yet.",
            "",
            "## Data gaps",
            "",
            "No known data gaps have been recorded yet.",
            "",
        ]
    )


def plan_ingest_analysis(
    args, git_root: pathlib.Path, wiki_root: pathlib.Path, source_record: dict[str, str],
    target_paths: list[tuple[str, pathlib.Path]], new_path: pathlib.Path | None,
    concept_pages: list[str], cap_exceeded: bool,
) -> tuple[dict[str, object] | None, str | None]:
    content_digest = sha256_bytes(normalized_content(source_record["text"]))
    render_date, render_date_error = effective_analysis_date(args)
    if render_date_error is not None:
        return None, render_date_error
    assert render_date is not None
    try:
        locator = safe_source_locator(args, source_record, content_digest)
    except (OSError, ValueError):
        return None, "Could not normalize curated source locator."
    receipts_path = wiki_root / "sources" / ".ingest-receipts.json"
    receipts, receipt_error = receipt_file_data(receipts_path)
    if receipt_error:
        return None, receipt_error
    assert receipts is not None
    existing = receipts["receipts"]
    assert isinstance(existing, list)
    no_op = any(
        isinstance(item, dict)
        and item.get("locator") == locator
        and item.get("content_sha256") == content_digest
        for item in existing
    )
    findings: list[dict[str, str]] = []
    if cap_exceeded:
        findings.append({"category": "page_cap_exceeded", "severity": "blocking", "message": "Ingest touches more than the 15 page hard cap."})
    if no_op:
        findings.append({"category": "unchanged_receipt", "severity": "info", "message": "Matching receipt makes this analysis a zero-write no-op."})
    if not receipts_path.exists():
        source_page_count = existing_source_page_count(wiki_root)
        if source_page_count:
            findings.append(
                {
                    "category": "legacy_receipts_absent",
                    "severity": "info",
                    "message": (
                        f"{source_page_count} existing source page(s) predate ingest "
                        "receipts; exact receipt matching starts with new applied plans."
                    ),
                }
            )

    outputs: list[dict[str, str]] = []
    if not no_op and not cap_exceeded:
        for page, target_path in target_paths:
            before = target_path.read_bytes()
            after = before + "\n".join(["", f"## Update {render_date}", trim_summary_text(args.key_idea, LOG_INSIGHT_MAX_CHARS), "", f"_Updated from {args.title} {render_date}._", ""]).encode("utf-8")
            outputs.append(planned_output(target_path.relative_to(wiki_root).as_posix(), before, after))
        touched_pages = [format_wikilink_page(page) for page, _path in target_paths]
        if args.new_page:
            assert new_path is not None
            before = new_path.read_bytes() if new_path.exists() else None
            if before is not None:
                after = before + "\n".join(["", f"## Update {render_date}", trim_summary_text(args.key_idea, LOG_INSIGHT_MAX_CHARS), "", f"_Updated from {args.title} {render_date}._", ""]).encode("utf-8")
            else:
                page_type = "synthesis" if new_path.parent.name == "synthesis" else "concept"
                after = render_new_interpretive_page(
                    page_type,
                    args.new_page_title or args.title,
                    args.key_idea,
                    args.title,
                    render_date,
                ).encode("utf-8")
            outputs.append(planned_output(new_path.relative_to(wiki_root).as_posix(), before, after))
            touched_pages.append(format_wikilink_page(args.new_page))
            if before is None:
                index_path = wiki_root / "index.md"
                index_before = index_path.read_bytes()
                link = format_wikilink_page(args.new_page)
                if link not in index_before.decode("utf-8"):
                    outputs.append(planned_output("index.md", index_before, index_before + f"\n- {link} - {args.new_page_title or args.title}\n".encode("utf-8")))
        log_path = wiki_root / "log.md"
        log_before = log_path.read_bytes()
        log_after = log_before
        for entry_type, pages, insight in (("ingest", touched_pages, args.key_idea), ("concept-review", concept_pages, "updated a concept page" if args.concept_review == "updated" else "no durable concept warranted after reviewing recurring themes")):
            page_label = "Pages touched:"
            page_list = ", ".join(format_wikilink_page(page) for page in pages) if pages else "(none)"
            log_after += "\n".join(["", f"## [{render_date}] {entry_type} | {trim_summary_text(args.title, LOG_TITLE_MAX_CHARS)}", f"- {page_label} {page_list}", f"- Key insight: {trim_summary_text(insight, LOG_INSIGHT_MAX_CHARS)}", ""]).encode("utf-8")
        outputs.append(planned_output("log.md", log_before, log_after))
        receipt = {"content_sha256": content_digest, "locator": locator, "schema_version": RECEIPTS_SCHEMA_VERSION, "tool_version": VERSION}
        receipt_data = dict(receipts)
        receipt_data["schema_version"] = RECEIPTS_SCHEMA_VERSION
        receipt_data["tool_version"] = VERSION
        receipt_data["receipts"] = sorted([*existing, receipt], key=lambda item: (str(item.get("locator", "")), str(item.get("content_sha256", ""))))
        receipt_before = receipts_path.read_bytes() if receipts_path.exists() else None
        outputs.append(planned_output("sources/.ingest-receipts.json", receipt_before, canonical_json_bytes(receipt_data) + b"\n"))
    output_paths = [output["path"] for output in outputs]
    duplicate_output_paths = sorted(
        path for path in set(output_paths) if output_paths.count(path) > 1
    )
    if duplicate_output_paths:
        return (
            None,
            "Analysis rejects duplicate output path(s): "
            + ", ".join(duplicate_output_paths),
        )
    plan: dict[str, object] = {"admitted_content_sha256": content_digest, "effective_date": render_date, "findings": findings, "format_version": PLAN_FORMAT_VERSION, "locator": locator, "outputs": sorted(outputs, key=lambda item: item["path"]), "page_cap": INGEST_PAGE_CAP, "receipt_status": "no-op" if no_op else "new", "title": args.title}
    plan["plan_digest"] = sha256_bytes(canonical_json_bytes(plan, omit_digest=True))
    return plan, None


def render_ingest_result(result: dict[str, object], as_json: bool, quiet: bool) -> None:
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True))
        return
    if quiet:
        return

    print("Ingest source accepted.")
    print(f"Source kind: {result['kind']}")
    print(f"Title: {result['title']}")
    print(f"Provenance: {result['provenance']}")
    print(f"Raw preservation: {result['raw_preservation']}")
    print(f"Concept review: {result['concept_review']}")
    touched_pages = result.get("touched_pages", [])
    if isinstance(touched_pages, list):
        print("Pages touched:")
        for page in touched_pages:
            print(f"- {page}")


def wiki_page_path(
    git_root: pathlib.Path, page: str
) -> tuple[pathlib.Path | None, str | None]:
    try:
        wikilink = format_wikilink_page(page)
    except ValueError as error:
        return None, str(error)

    normalized_target = normalize_wikilink_target(wikilink[2:-2])
    page_path = git_root / WIKI_ROOT / pathlib.Path(normalized_target)
    wiki_root = git_root / WIKI_ROOT
    if not path_is_under(page_path, wiki_root):
        return None, "target must stay inside Wiki"
    return page_path, None


def append_page_update(path: pathlib.Path, content: str, provenance: str) -> None:
    update_date = datetime.date.today().isoformat()
    entry = "\n".join(
        [
            "",
            f"## Update {update_date}",
            trim_summary_text(content, LOG_INSIGHT_MAX_CHARS),
            "",
            f"_Updated from {provenance} {update_date}._",
            "",
        ]
    )
    with path.open("a", encoding="utf-8") as handle:
        handle.write(entry)


def update_index_for_new_page(
    git_root: pathlib.Path, page: str, title: str
) -> str | None:
    index_path, index_error = wiki_write_file(git_root, pathlib.Path("index.md"))
    if index_error is not None:
        return index_error
    assert index_path is not None
    wikilink = format_wikilink_page(page)
    index_text = index_path.read_text(encoding="utf-8")
    if wikilink in index_text:
        return None
    with index_path.open("a", encoding="utf-8") as handle:
        handle.write(f"\n- {wikilink} - {title}\n")
    return None


def slugify_title(title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return slug or "curated-source"


def next_curated_raw_path(
    git_root: pathlib.Path, title: str
) -> tuple[pathlib.Path | None, str | None]:
    raw_root, raw_root_error = wiki_write_directory(
        git_root, pathlib.Path("raw") / "curated"
    )
    if raw_root_error is not None:
        return None, raw_root_error
    raw_slug = slugify_title(title)
    suffix = 1
    while True:
        raw_filename = f"{raw_slug}.md" if suffix == 1 else f"{raw_slug}-{suffix}.md"
        raw_relative_path = pathlib.Path("raw") / "curated" / raw_filename
        raw_path, raw_file_error = wiki_write_file(git_root, raw_relative_path)
        if raw_file_error is not None:
            return None, raw_file_error
        assert raw_path is not None
        if not raw_path.exists():
            return raw_path, None
        suffix += 1


def preserve_curated_raw_source(
    git_root: pathlib.Path, title: str, text: str, provenance: str
) -> tuple[str | None, str | None]:
    unsafe_error = validate_curated_source_text(text)
    if unsafe_error is not None:
        return None, unsafe_error

    raw_root, raw_root_error = wiki_write_directory(
        git_root, pathlib.Path("raw") / "curated"
    )
    if raw_root_error is not None:
        return None, raw_root_error
    assert raw_root is not None
    raw_root.mkdir(parents=True, exist_ok=True)
    raw_path, raw_path_error = next_curated_raw_path(git_root, title)
    if raw_path_error is not None:
        return None, raw_path_error
    assert raw_path is not None
    raw_note = "\n".join(
        [
            f"# {title}",
            "",
            f"Provenance: {provenance}",
            f"Date: {datetime.date.today().isoformat()}",
            "",
            "## Curated Source",
            "",
            text,
            "",
        ]
    )
    raw_path.write_text(raw_note, encoding="utf-8")
    return repo_relative_path(raw_path, git_root), None


def ingest_transaction_path(wiki_root: pathlib.Path) -> pathlib.Path:
    return wiki_root / "synthesis" / ".ingest-transaction"


def load_applyable_plan(plan_argument: str, git_root: pathlib.Path, wiki_root: pathlib.Path) -> tuple[list[tuple[pathlib.Path, bytes, bytes | None]], str | None]:
    plan_path = pathlib.Path(plan_argument)
    if not plan_path.is_file() or plan_path.is_symlink() or path_is_under(plan_path, wiki_root):
        return [], "Plan file must be a regular file outside the wiki."
    for ancestor in (plan_path.absolute(), *plan_path.absolute().parents):
        if ancestor.is_symlink():
            return [], "Plan file ancestry must not contain a symlink."
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return [], "Plan file is invalid."
    if not isinstance(plan, dict) or plan.get("format_version") != PLAN_FORMAT_VERSION:
        return [], "Plan format version is unsupported."
    digest = plan.get("plan_digest")
    if not isinstance(digest, str) or digest != sha256_bytes(canonical_json_bytes(plan, omit_digest=True)):
        return [], "Plan digest does not match its canonical contents."
    outputs = plan.get("outputs")
    if not isinstance(outputs, list) or len(outputs) > INGEST_PAGE_CAP + 3:
        return [], "Plan outputs are invalid or exceed the ingest page cap."
    staged: list[tuple[pathlib.Path, bytes, bytes | None]] = []
    seen: set[str] = set()
    for output in outputs:
        if not isinstance(output, dict) or not all(isinstance(output.get(key), str) for key in ("path", "content_base64", "content_digest", "expected_pre_state")):
            return [], "Plan output is invalid."
        relative = pathlib.PurePosixPath(output["path"])
        if relative.is_absolute() or ".." in relative.parts or relative.as_posix() in seen:
            return [], "Plan contains an unsafe or duplicate output path."
        seen.add(relative.as_posix())
        target, error = wiki_write_file(git_root, pathlib.Path(relative))
        if error is not None or target is None:
            return [], error or "Plan output target is unsafe."
        try:
            content = base64.b64decode(output["content_base64"], validate=True)
        except (ValueError, TypeError):
            return [], "Plan output content is not valid Base64."
        if sha256_bytes(content) != output["content_digest"]:
            return [], "Plan output digest does not match its content."
        before = target.read_bytes() if target.exists() else None
        expected = output["expected_pre_state"]
        if (before is None and expected != "absent") or (before is not None and sha256_bytes(before) != expected):
            return [], f"Plan target pre-state drifted: {relative.as_posix()}"
        staged.append((target, content, before))
    return staged, None


def atomic_write_bytes(path: pathlib.Path, value: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(value)
        temporary = pathlib.Path(handle.name)
    os.replace(temporary, path)


def maybe_inject_ingest_failure(point: str) -> None:
    if os.environ.get("OBSIDIAN_WIKI_TEST_FAILURE") == point:
        raise OSError(f"test-only failure injection at {point}")


def run_ingest_apply(args) -> int:
    git_root, message = resolve_repo_wiki_root(pathlib.Path.cwd())
    if git_root is None:
        print("No git repository found for current directory.")
        if message:
            print(message)
        return 2
    wiki_root = git_root / WIKI_ROOT
    transaction = ingest_transaction_path(wiki_root)
    if transaction.exists() or transaction.is_symlink():
        print("Recovery is required before ingest apply can run.")
        return 2
    _transaction_parent, transaction_parent_error = wiki_write_directory(
        git_root, pathlib.Path("synthesis")
    )
    if transaction_parent_error is not None:
        print(transaction_parent_error)
        return 2
    outputs, error = load_applyable_plan(args.plan, git_root, wiki_root)
    if error is not None:
        print(error)
        return 2
    journal = {"version": 1, "outputs": [{"path": target.relative_to(wiki_root).as_posix(), "before": None if before is None else base64.b64encode(before).decode("ascii")} for target, _after, before in outputs]}
    try:
        transaction.mkdir()
        atomic_write_bytes(transaction / "journal.json", canonical_json_bytes(journal) + b"\n")
        maybe_inject_ingest_failure("after-journal")
        for index, (target, content, _before) in enumerate(outputs, 1):
            atomic_write_bytes(target, content)
            maybe_inject_ingest_failure(f"after-replace-{index}")
        maybe_inject_ingest_failure("before-cleanup")
        shutil.rmtree(transaction)
    except OSError as apply_error:
        print(f"Apply failed; recovery is required: {apply_error}")
        return 2
    print(f"Applied reviewed ingest plan: {args.plan}")
    return 0


def run_ingest_recover(args) -> int:
    git_root, _message = resolve_repo_wiki_root(pathlib.Path.cwd())
    if git_root is None:
        print("No git repository found for current directory.")
        return 2
    wiki_root = git_root / WIKI_ROOT
    transaction = ingest_transaction_path(wiki_root)
    journal_path = transaction / "journal.json"
    if not journal_path.is_file() or journal_path.is_symlink():
        print("No ingest recovery is required.")
        return 0
    try:
        journal = json.loads(journal_path.read_text(encoding="utf-8"))
        outputs = journal["outputs"]
        if not isinstance(outputs, list):
            raise ValueError
        restores: list[tuple[pathlib.Path, bytes | None]] = []
        for item in outputs:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                raise ValueError
            relative = pathlib.PurePosixPath(item["path"])
            target, error = wiki_write_file(git_root, pathlib.Path(relative))
            if error is not None or target is None or relative.is_absolute() or ".." in relative.parts:
                raise ValueError
            before = item.get("before")
            if before is not None and not isinstance(before, str):
                raise ValueError
            restores.append(
                (
                    target,
                    None if before is None else base64.b64decode(before, validate=True),
                )
            )
        for target, before in restores:
            if before is None:
                if target.exists():
                    target.unlink()
            else:
                atomic_write_bytes(target, before)
        shutil.rmtree(transaction)
    except (OSError, UnicodeDecodeError, ValueError, KeyError, TypeError):
        print("Ingest recovery journal is invalid; no files were changed.")
        return 2
    print("Ingest rollback recovery completed.")
    return 0


def run_ingest(args) -> int:
    cwd = pathlib.Path.cwd()
    git_root, message = resolve_repo_wiki_root(cwd)
    if git_root is None:
        print("No git repository found for current directory.")
        if message:
            print(message)
        return 2

    wiki_root = git_root / WIKI_ROOT
    if (
        not wiki_root.exists()
        or not wiki_root.is_dir()
        or wiki_root.is_symlink()
        or not path_is_under(wiki_root, git_root)
    ):
        print(f"No {WIKI_ROOT} directory found in the resolved Git root.")
        return 2
    if args.preserve_raw:
        print(
            "Raw preservation is not supported by Project Wiki. "
            f"Keep raw sources immutable outside {WIKI_ROOT}/ and ingest curated summaries or notes."
        )
        return 2
    if not args.concept_review:
        print("Ingest requires --concept-review updated or --concept-review none-warranted.")
        return 2

    source_record, error = normalize_source_record(args)
    if error is not None:
        print(error)
        return 2
    assert source_record is not None

    for label, value in (
        ("title", args.title),
        ("key idea", args.key_idea),
        ("source provenance", source_record["provenance"]),
        ("new page title", args.new_page_title or ""),
        *[
            (f"target page {index}", page)
            for index, page in enumerate(args.target_page, 1)
        ],
        ("new page", args.new_page),
    ):
        unsafe_error = validate_persisted_wiki_text(label, value)
        if unsafe_error is not None:
            print(unsafe_error)
            return 2

    touched_page_names = list(args.target_page)
    if args.new_page:
        touched_page_names.append(args.new_page)
    if not touched_page_names:
        print("Provide at least one --target-page or --new-page.")
        return 2
    cap_exceeded = len(touched_page_names) > INGEST_PAGE_CAP
    if cap_exceeded and not args.analyze:
        print("Ingest touches more than the 15 page hard cap.")
        return 2
    concept_pages = [
        page
        for page in touched_page_names
        if pathlib.PurePosixPath(page).parts[:1] == ("concepts",)
    ]
    if args.concept_review == "updated" and not concept_pages:
        print("--concept-review updated requires a concepts/ target or new page.")
        return 2

    new_path: pathlib.Path | None = None
    if args.new_page and not args.new_page_reason:
        print("New page creation requires --new-page-reason.")
        return 2
    if args.new_page:
        new_path, new_error = wiki_page_path(git_root, args.new_page)
        if new_error is not None:
            print(new_error)
            return 2
        assert new_path is not None
        wiki_relative = new_path.relative_to(wiki_root).as_posix()
        new_relative = pathlib.Path(wiki_relative)
        _new_write_path, new_write_error = wiki_write_file(git_root, new_relative)
        if new_write_error is not None:
            print(new_write_error)
            return 2
        _new_parent_path, new_parent_error = wiki_write_directory(
            git_root, new_relative.parent
        )
        if new_parent_error is not None:
            print(new_parent_error)
            return 2

    _log_path, log_error = wiki_write_file(git_root, pathlib.Path("log.md"))
    if log_error is not None:
        print(log_error)
        return 2
    if args.new_page:
        _index_path, index_error = wiki_write_file(git_root, pathlib.Path("index.md"))
        if index_error is not None:
            print(index_error)
            return 2
    target_paths: list[tuple[str, pathlib.Path]] = []
    for page in args.target_page:
        target_path, target_error = wiki_page_path(git_root, page)
        if target_error is not None:
            print(target_error)
            return 2
        assert target_path is not None
        if not target_path.is_file() or target_path.is_symlink():
            print(f"Target page does not exist: {format_wikilink_page(page)}")
            return 2
        target_paths.append((page, target_path))

    if args.analyze:
        declared_paths = [
            path.relative_to(wiki_root).as_posix() for _page, path in target_paths
        ]
        if new_path is not None:
            declared_paths.append(new_path.relative_to(wiki_root).as_posix())
        duplicate_paths = sorted(
            path for path in set(declared_paths) if declared_paths.count(path) > 1
        )
        if duplicate_paths:
            print(
                "Analysis rejects duplicate output path(s): "
                + ", ".join(duplicate_paths)
            )
            return 2
        transaction_path = wiki_root / "synthesis" / ".ingest-transaction"
        if transaction_path.exists() or transaction_path.is_symlink():
            print("Recovery is required before ingest analysis can run.")
            return 2
        assert args.plan
        plan_path, plan_path_error = safe_external_plan_path(args.plan, wiki_root)
        if plan_path_error is not None:
            print(plan_path_error)
            return 2
        assert plan_path is not None
        plan, plan_error = plan_ingest_analysis(
            args, git_root, wiki_root, source_record, target_paths, new_path,
            concept_pages, cap_exceeded,
        )
        if plan_error is not None:
            print(plan_error)
            return 2
        assert plan is not None
        plan_path.write_bytes(canonical_json_bytes(plan) + b"\n")
        if not args.quiet:
            print(f"Ingest analysis plan written: {plan_path}")
        return 0

    touched_pages: list[str] = []
    for page, target_path in target_paths:
        append_page_update(target_path, args.key_idea, args.title)
        touched_pages.append(format_wikilink_page(page))

    if args.new_page:
        assert new_path is not None
        new_path.parent.mkdir(parents=True, exist_ok=True)
        new_title = args.new_page_title or args.title
        if new_path.exists():
            append_page_update(new_path, args.key_idea, args.title)
        else:
            page_type = "synthesis" if new_path.parent.name == "synthesis" else "concept"
            new_path.write_text(
                render_new_interpretive_page(
                    page_type,
                    new_title,
                    args.key_idea,
                    args.title,
                    datetime.date.today().isoformat(),
                ),
                encoding="utf-8",
            )
            index_error = update_index_for_new_page(git_root, args.new_page, new_title)
            if index_error is not None:
                print(index_error)
                return 2
        touched_pages.append(format_wikilink_page(args.new_page))

    raw_preservation = "skipped"

    if touched_pages:
        try:
            append_wiki_log_entry(
                git_root,
                "ingest",
                args.title,
                touched_pages,
                args.key_idea,
            )
        except ValueError as error:
            print(str(error))
            return 2
    try:
        append_wiki_log_entry(
            git_root,
            "concept-review",
            args.title,
            concept_pages,
            (
                "updated a concept page"
                if args.concept_review == "updated"
                else "no durable concept warranted after reviewing recurring themes"
            ),
        )
    except ValueError as error:
        print(str(error))
        return 2

    result: dict[str, object] = {
        "kind": source_record["kind"],
        "title": source_record["title"],
        "provenance": source_record["provenance"],
        "raw_preservation": raw_preservation,
        "target_pages": args.target_page,
        "new_page": args.new_page,
        "touched_pages": touched_pages,
        "concept_review": args.concept_review,
    }
    render_ingest_result(result, args.json, args.quiet)
    return 0


def run_init(args) -> int:
    cwd = pathlib.Path.cwd()
    git_root, message = resolve_repo_wiki_root(cwd)
    if git_root is None:
        print("No git repository found for current directory.")
        candidates = find_candidate_child_repos(cwd)
        if candidates:
            print("Candidate child repositories:")
            for candidate in candidates:
                print(f"- {candidate.relative_to(cwd)}")
        print("Next: cd into the intended repo before running project-wiki init")
        return 2

    if not args.quiet:
        print(f"Resolved Git root: {git_root}")
    conflicts = find_init_conflicts(git_root)
    template_contents, missing_templates = load_template_contents()
    file_contents, found_sources, skipped_sources = build_init_file_contents(
        git_root, template_contents
    )
    would_create, would_skip = collect_init_paths(git_root)
    if args.dry_run:
        if not args.quiet:
            print_path_section("Would create paths:", would_create)
            print_path_section("Would skip existing paths:", would_skip)
            print_source_status(found_sources, skipped_sources)
        if conflicts:
            print_text_section("Conflicts:", conflicts)
            return 2
        if missing_templates:
            print_text_section("Template assets missing:", missing_templates)
            return 2
        missing_index_links, index_read_error = collect_missing_index_links(git_root)
        if index_read_error:
            print_text_section("Conflicts:", [index_read_error])
            return 2
        purpose_index_links = [
            link for link in missing_index_links if link == PURPOSE_INDEX_LINK
        ]
        remaining_index_links = [
            link for link in missing_index_links if link != PURPOSE_INDEX_LINK
        ]
        if purpose_index_links:
            print_text_section("Would add index links:", purpose_index_links)
        if remaining_index_links:
            print_text_section("Missing recommended index links:", remaining_index_links)
        if not args.quiet:
            print(f"Next: review {WIKI_ROOT}/index.md")
        return 0

    if conflicts:
        print_text_section("Conflicts:", conflicts)
        return 2

    if missing_templates:
        print_text_section("Template assets missing:", missing_templates)
        return 2

    missing_index_links, index_read_error = collect_missing_index_links(git_root)
    if index_read_error:
        print_text_section("Conflicts:", [index_read_error])
        return 2

    created, skipped = apply_init_plan(git_root, file_contents)
    added_index_links, index_update_error = append_missing_purpose_index_link(git_root)
    if index_update_error is not None:
        print_text_section("Conflicts:", [index_update_error])
        return 2
    remaining_index_links = [
        link for link in missing_index_links if link not in added_index_links
    ]
    if not args.quiet:
        print_path_section("Created paths:", created)
        print_path_section("Skipped existing paths:", skipped)
        print_source_status(found_sources, skipped_sources)
        if added_index_links:
            print_text_section("Added index links:", added_index_links)
    if remaining_index_links:
        print_text_section("Missing recommended index links:", remaining_index_links)
    if not args.quiet:
        print(f"Next: review {WIKI_ROOT}/index.md")
        print(
            "Optional features: see README.md for the dashboard, research-policy, and query-evidence templates."
        )
    return 0


def discovery_finding(code: str, severity: str, path: str | None) -> dict[str, str | None]:
    remediation = {
        "root_invalid": "Root is absent, unsafe, outside the Git root, or not a real directory; supply a safe root.",
        "plan_invalid": "Plan path is unsafe, existing, or not creatable; supply a new external path.",
        "recovery_incomplete": "Run project-wiki ingest --recover --rollback first.",
        "unsupported_file": "Extension is outside the supported set; no action is required.",
        "binary_file": "NUL content was detected; exclude or convert the file to text.",
        "unreadable_file": "File could not be read; repair access if it should be inspected.",
        "invalid_utf8": "File is not valid UTF-8; convert it before inspection.",
        "depth_limit": "Maximum depth was reached; narrow ROOT.",
        "entry_limit": "Maximum entries were reached; narrow ROOT.",
        "file_limit": "Maximum supported files were reached; narrow ROOT.",
        "bytes_limit": "File exceeds the per-file read limit; narrow or convert it.",
    }[code]
    return {"code": code, "severity": severity, "path": path, "remediation": remediation}


def discovery_path_tokens(path: pathlib.Path) -> list[str]:
    parts = re.split(r"[^A-Za-z0-9]+", path.as_posix().lower())
    return [token for token in DISCOVERY_PATH_TOKENS if token in parts]


def discovery_text_signals(text: str) -> list[str]:
    signals: set[str] = set()
    frontmatter = False
    frontmatter_closed = False
    for line in text.splitlines():
        stripped = line.strip()
        if not frontmatter and stripped == "---":
            frontmatter = True
            continue
        if frontmatter and not frontmatter_closed and stripped == "---":
            frontmatter_closed = True
            continue
        if frontmatter and not frontmatter_closed:
            match = re.match(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:", line)
            if match and match.group(1).lower() in DISCOVERY_TEXT_TOKENS:
                signals.add(f"frontmatter:{match.group(1).lower()}")
            continue
        heading = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*$", line)
        if heading:
            lower = heading.group(1).lower()
            for token in DISCOVERY_TEXT_TOKENS:
                if re.search(rf"(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])", lower):
                    signals.add(f"heading:{token}")
        key = re.match(r"^([A-Za-z][A-Za-z0-9_-]*)\s*:", line)
        if key and key.group(1).lower() in DISCOVERY_TEXT_TOKENS:
            signals.add(f"key:{key.group(1).lower()}")
    return sorted(signals)


def discovery_candidate(relative_path: pathlib.Path, text: str) -> dict[str, object] | None:
    signals = [f"path:{token}" for token in discovery_path_tokens(relative_path)]
    signals.extend(discovery_text_signals(text))
    signals = sorted(set(signals))
    if not signals:
        return None
    return {"path": relative_path.as_posix(), "signals": signals}


def write_discovery_plan_no_replace(path: pathlib.Path, payload: bytes) -> None:
    temporary: pathlib.Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
            temporary = pathlib.Path(handle.name)
        os.link(temporary, path, follow_symlinks=False)
        temporary.unlink()
        temporary = None
    finally:
        if temporary is not None:
            try:
                temporary.unlink()
            except FileNotFoundError:
                pass


def extraction_label(value: str) -> str | None:
    normalized = re.sub(r"\s+", " ", value.strip().lower())
    return EXTRACTION_LABELS.get(normalized)


def extraction_fence(line: str) -> tuple[str, int] | None:
    match = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
    if not match:
        return None
    marker = match.group(1)
    return marker[0], len(marker)


def extraction_signal(prefix: str, label: str) -> str:
    normalized = re.sub(r"\s+", " ", label.strip().lower())
    return f"{prefix}:{normalized}"


def extraction_item(
    kind: str, signal: str, text: str, source_path: str, start_line: int, end_line: int
) -> dict[str, object] | None:
    text = text.strip()
    if not text:
        return None
    return {
        "kind": kind,
        "signal": signal,
        "text": text,
        "location": {
            "path": source_path,
            "start_line": start_line,
            "end_line": max(start_line, end_line),
        },
    }


def extraction_items(text: str, source_path: str) -> tuple[list[dict[str, object]], bool]:
    lines = text.splitlines()
    items: list[dict[str, object]] = []
    frontmatter_unclosed = False
    body_start = 0
    if lines and lines[0].strip() == "---":
        closing = None
        for index in range(1, len(lines)):
            if lines[index].strip() == "---":
                closing = index
                break
        if closing is None:
            frontmatter_unclosed = True
            return [], frontmatter_unclosed
        for index in range(1, closing):
            match = re.match(r"^([A-Za-z][A-Za-z0-9 _-]*)\s*:\s*(.*?)\s*$", lines[index])
            if not match:
                continue
            kind = extraction_label(match.group(1))
            item = extraction_item(
                kind or "", extraction_signal("frontmatter", match.group(1)),
                match.group(2), source_path, index + 1, index + 1,
            ) if kind else None
            if item:
                items.append(item)
        body_start = closing + 1

    fence: tuple[str, int] | None = None
    headings: list[tuple[int, int, str]] = []
    for index in range(body_start, len(lines)):
        line = lines[index]
        marker = extraction_fence(line)
        if fence is not None:
            if marker is not None and marker[0] == fence[0] and marker[1] >= fence[1]:
                fence = None
            continue
        if marker is not None:
            fence = marker
            continue
        heading = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*$", line)
        if heading:
            headings.append((index, len(heading.group(1)), heading.group(2)))
            continue
        label = re.match(r"^([A-Za-z][A-Za-z0-9 _-]*)\s*:\s*(.*?)\s*$", line)
        if label:
            kind = extraction_label(label.group(1))
            item = extraction_item(
                kind or "", extraction_signal("label", label.group(1)), label.group(2),
                source_path, index + 1, index + 1,
            ) if kind else None
            if item:
                items.append(item)

    for position, (index, level, heading_text) in enumerate(headings):
        kind = extraction_label(heading_text)
        if not kind:
            continue
        end = len(lines)
        for next_index, next_level, _ in headings[position + 1:]:
            if next_level <= level:
                end = next_index
                break
        body_lines: list[str] = []
        body_fence: tuple[str, int] | None = None
        for body_line in lines[index + 1:end]:
            marker = extraction_fence(body_line)
            if body_fence is not None:
                if marker is not None and marker[0] == body_fence[0] and marker[1] >= body_fence[1]:
                    body_fence = None
                continue
            if marker is not None:
                body_fence = marker
                continue
            if body_fence is None:
                body_lines.append(body_line)
        body = "\n".join(body_lines)
        item = extraction_item(
            kind, extraction_signal("heading", heading_text),
            body, source_path, index + 1, end,
        )
        if item:
            items.append(item)
    items.sort(key=lambda item: (
        item["location"]["start_line"], item["location"]["end_line"],
        item["kind"], item["signal"], item["text"],
    ))
    return items, frontmatter_unclosed


def extraction_finding(code: str, severity: str, path: str | None) -> dict[str, str | None]:
    remediation = {
        "source_invalid": "Supply one regular, repository-local Markdown source outside the wiki.",
        "secret_looking_content": "Remove or redact high-confidence secret-looking material before extraction.",
        "report_invalid": "Supply a new external report path with an existing safe parent.",
        "recovery_incomplete": "Run project-wiki ingest --recover --rollback first.",
        "unsupported_file": "Supply a .md or .markdown source.",
        "binary_file": "Exclude or convert the source to text.",
        "invalid_utf8": "Convert the source to valid UTF-8.",
        "bytes_limit": "Use a source no larger than 262144 bytes.",
        "frontmatter_unclosed": "Close the opening frontmatter block or remove it.",
        "item_limit": "Narrow the source or review the bounded partial plan.",
    }[code]
    return {"code": code, "severity": severity, "path": path, "remediation": remediation}


def run_source_extract(args) -> int:
    git_root, message = resolve_repo_wiki_root(pathlib.Path.cwd())
    if git_root is None:
        print("source-extract: no plan written (code=source_invalid)")
        if message:
            print(message, file=sys.stderr)
        return 1
    wiki_root = git_root / WIKI_ROOT
    source_argument = pathlib.Path(args.source)
    source = source_argument if source_argument.is_absolute() else pathlib.Path.cwd() / source_argument
    try:
        relative_source = source.relative_to(git_root.resolve())
        if path_has_symlink_component(git_root.resolve(), relative_source):
            raise ValueError("source contains a symlink component")
        source = source.resolve(strict=True)
        if not path_is_under(source, git_root) or path_is_under(source, wiki_root):
            raise ValueError("source is outside the allowed repository boundary")
        if not source.is_file() or source.is_symlink():
            raise ValueError("source is not a regular file")
    except (OSError, ValueError):
        print("source-extract: no plan written (code=source_invalid)")
        return 1
    if source.suffix.lower() not in EXTRACTION_EXTENSIONS:
        print("source-extract: no plan written (code=unsupported_file)")
        return 1
    plan_path, plan_error = safe_external_plan_path(args.plan, wiki_root)
    if plan_error or plan_path is None:
        print("source-extract: no plan written (code=report_invalid)")
        if plan_error:
            print(plan_error, file=sys.stderr)
        return 1
    transaction = wiki_root / "synthesis" / ".ingest-transaction"
    if transaction.exists() or transaction.is_symlink():
        print("source-extract: no plan written (code=recovery_incomplete)")
        print("Run project-wiki ingest --recover --rollback first.", file=sys.stderr)
        return 1
    try:
        with source.open("rb") as handle:
            data = handle.read(DISCOVERY_MAX_BYTES + 1)
    except OSError:
        print("source-extract: no plan written (code=source_invalid)")
        return 1
    if len(data) > DISCOVERY_MAX_BYTES:
        print("source-extract: no plan written (code=bytes_limit)")
        return 1
    if b"\0" in data:
        print("source-extract: no plan written (code=binary_file)")
        return 1
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        print("source-extract: no plan written (code=invalid_utf8)")
        return 1
    if has_secret_like_content(text):
        print("source-extract: no plan written (code=secret_looking_content)")
        return 1
    relative_path = source.relative_to(git_root.resolve()).as_posix()
    items, frontmatter_unclosed = extraction_items(text, relative_path)
    findings: list[dict[str, str | None]] = []
    if frontmatter_unclosed:
        findings.append(extraction_finding("frontmatter_unclosed", "warning", relative_path))
    if len(items) > EXTRACTION_MAX_ITEMS:
        items = items[:EXTRACTION_MAX_ITEMS]
        findings.append(extraction_finding("item_limit", "warning", relative_path))
    plan = {
        "format_version": EXTRACTION_FORMAT_VERSION,
        "items": items,
        "findings": sorted(findings, key=lambda item: (item["path"] or "", item["code"] or "")),
        "plan_kind": "source_extraction",
        "profile": "deterministic_v1",
        "source": {"bytes": len(data), "path": relative_path, "sha256": f"sha256:{sha256_bytes(data)}"},
        "summary": {"items": len(items)},
    }
    try:
        write_discovery_plan_no_replace(plan_path, canonical_json_bytes(plan) + b"\n")
    except OSError:
        print("source-extract: no plan written (code=report_invalid)")
        return 1
    print(f"source-extract: wrote plan (items={len(items)}, findings={len(findings)})")
    return 2 if findings else 0


def run_source_discover(args) -> int:
    git_root, message = resolve_repo_wiki_root(pathlib.Path.cwd())
    if git_root is None:
        print("source-discover: no plan written (code=root_invalid)")
        if message:
            print(message, file=sys.stderr)
        return 1

    wiki_root = git_root / WIKI_ROOT
    root_argument = pathlib.Path(args.root)
    root = root_argument if root_argument.is_absolute() else pathlib.Path.cwd() / root_argument
    try:
        if root.is_symlink() or not root.is_dir():
            raise ValueError("root is not a real directory")
        relative_argument = root.relative_to(git_root.resolve())
        if path_has_symlink_component(git_root.resolve(), relative_argument):
            raise ValueError("root contains a symlink component")
        root = root.resolve(strict=True)
        if not path_is_under(root, git_root):
            raise ValueError("root is outside the Git repository")
        relative_root = root.relative_to(git_root.resolve())
    except (OSError, ValueError):
        print("source-discover: no plan written (code=root_invalid)")
        return 1

    plan_path, plan_error = safe_external_plan_path(args.plan, wiki_root)
    if plan_error or plan_path is None:
        print("source-discover: no plan written (code=plan_invalid)")
        if plan_error:
            print(plan_error, file=sys.stderr)
        return 1

    transaction = wiki_root / "synthesis" / ".ingest-transaction"
    if transaction.exists() or transaction.is_symlink():
        print("source-discover: no plan written (code=recovery_incomplete)")
        print("Run project-wiki ingest --recover --rollback first.", file=sys.stderr)
        return 1

    candidates: list[dict[str, object]] = []
    findings: list[dict[str, str | None]] = []
    files_considered = 0
    skipped = 0
    entry_count = 1
    stopped = False

    def visit(directory: pathlib.Path, depth: int) -> None:
        nonlocal files_considered, skipped, entry_count, stopped
        if stopped:
            return
        try:
            entries = sorted(os.scandir(directory), key=lambda entry: entry.name)
        except OSError:
            findings.append(discovery_finding("unreadable_file", "warning", repo_relative_path(directory, git_root)))
            return
        for entry in entries:
            if stopped:
                return
            if entry_count >= DISCOVERY_MAX_ENTRIES:
                findings.append(discovery_finding("entry_limit", "error", repo_relative_path(directory, git_root)))
                stopped = True
                return
            entry_count += 1
            relative = pathlib.Path(entry.path).relative_to(git_root.resolve())
            safe_path = relative.as_posix()
            if entry.is_symlink() or not (entry.is_dir(follow_symlinks=False) or entry.is_file(follow_symlinks=False)):
                skipped += 1
                continue
            if entry.is_dir(follow_symlinks=False):
                if entry.name in DISCOVERY_IGNORED_DIRS or entry.name == WIKI_ROOT.name:
                    skipped += 1
                    continue
                if depth >= DISCOVERY_MAX_DEPTH:
                    findings.append(discovery_finding("depth_limit", "error", safe_path))
                    stopped = True
                    return
                visit(pathlib.Path(entry.path), depth + 1)
                continue
            if pathlib.Path(entry.name).suffix.lower() not in DISCOVERY_EXTENSIONS:
                skipped += 1
                findings.append(discovery_finding("unsupported_file", "warning", safe_path))
                continue
            if files_considered >= DISCOVERY_MAX_FILES:
                findings.append(discovery_finding("file_limit", "error", safe_path))
                stopped = True
                return
            files_considered += 1
            try:
                with pathlib.Path(entry.path).open("rb") as handle:
                    data = handle.read(DISCOVERY_MAX_BYTES + 1)
            except OSError:
                findings.append(discovery_finding("unreadable_file", "warning", safe_path))
                continue
            if len(data) > DISCOVERY_MAX_BYTES:
                findings.append(discovery_finding("bytes_limit", "warning", safe_path))
                continue
            if b"\0" in data:
                findings.append(discovery_finding("binary_file", "warning", safe_path))
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError:
                findings.append(discovery_finding("invalid_utf8", "warning", safe_path))
                continue
            candidate = discovery_candidate(relative, text)
            if candidate is not None:
                candidates.append(candidate)

    visit(root, 0)
    candidates.sort(key=lambda item: str(item["path"]))
    findings.sort(key=lambda item: (item["path"] or "", item["code"]))
    plan = {
        "candidates": candidates,
        "findings": findings,
        "format_version": DISCOVERY_FORMAT_VERSION,
        "plan_kind": "source_discovery",
        "root": relative_root.as_posix() or ".",
        "summary": {"candidates": len(candidates), "files_considered": files_considered, "skipped": skipped},
    }
    try:
        write_discovery_plan_no_replace(plan_path, canonical_json_bytes(plan) + b"\n")
    except OSError:
        print("source-discover: no plan written (code=plan_invalid)")
        return 1
    print(f"source-discover: wrote plan (candidates={len(candidates)}, findings={len(findings)})")
    return 2 if any(finding["severity"] == "error" for finding in findings) else 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="project-wiki",
        description="Repo-local Wiki helper for Project Wiki",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """\
            project-wiki init creates a Wiki skeleton in the current Git repository.
            Use project-wiki init --dry-run to preview changes without writing files.
            query prepares index-first support packets; ingest updates curated wiki pages.
            """
        ),
    )
    parser.set_defaults(func=lambda _args: parser.print_help() or 0)

    subcommands = parser.add_subparsers(dest="command")

    version = subcommands.add_parser("version", help="print helper version")
    version.set_defaults(
        func=lambda _args: print(f"project-wiki {VERSION}") or 0
    )

    init = subcommands.add_parser(
        "init", help="initialize Wiki in the current Git repository"
    )
    init.add_argument(
        "--dry-run",
        action="store_true",
        help="report planned changes without writing files",
    )
    init.add_argument(
        "--quiet",
        action="store_true",
        help="suppress routine success and preview output",
    )
    init.set_defaults(func=run_init)

    lint = subcommands.add_parser("lint", help="lint Wiki structure")
    lint.add_argument("--json", action="store_true", help="render lint findings as JSON")
    lint.add_argument("--review-plan", action="store_true", help="render a read-only review plan")
    lint.add_argument(
        "--quiet",
        action="store_true",
        help="suppress the no-issues success message",
    )
    lint.set_defaults(func=run_lint)

    review_artifact = subcommands.add_parser(
        "review-artifact", help="write a deterministic external page-review report"
    )
    review_artifact.add_argument(
        "page", help="one concepts/ or synthesis/ Markdown page below Wiki/"
    )
    review_artifact.add_argument("--report", required=True, help="new external JSON report path")
    review_artifact.add_argument(
        "--as-of", required=True, help="effective freshness date (YYYY-MM-DD)"
    )
    review_artifact.set_defaults(func=run_review_artifact)

    query = subcommands.add_parser(
        "query", help="prepare an index-first Obsidian wiki query"
    )
    query.add_argument(
        "question", help="question or topic to answer from Wiki"
    )
    query.add_argument(
        "--json", action="store_true", help="render query support packet as JSON"
    )
    query.add_argument(
        "--evidence",
        action="store_true",
        help="add byte-identity descriptors for explicitly consulted wiki pages",
    )
    query.add_argument(
        "--quiet",
        action="store_true",
        help="accepted for LLM workflows; query evidence remains visible",
    )
    query.add_argument(
        "--consulted",
        action="append",
        default=[],
        help="wiki page consulted by the agent, e.g. concepts/ideas",
    )
    query.add_argument(
        "--key-insight",
        default="",
        help="concise insight or not-covered result to append to log.md",
    )
    query.add_argument(
        "--not-covered",
        action="store_true",
        help="log the query as not covered by current wiki pages",
    )
    query.add_argument(
        "--suggest-source",
        default="",
        help="source type to suggest when the topic is not covered",
    )
    query.set_defaults(func=run_query)

    discover = subcommands.add_parser(
        "source-discover", help="discover likely source documents without writing Wiki content"
    )
    discover.add_argument("root", help="bounded directory inside the current Git repository")
    discover.add_argument("--plan", required=True, help="new external discovery-plan path")
    discover.set_defaults(func=run_source_discover)

    extract = subcommands.add_parser(
        "source-extract", help="extract explicit evidence markers without writing Wiki content"
    )
    extract.add_argument("source", help="one repository-local Markdown source file")
    extract.add_argument("--plan", required=True, help="new external extraction-plan path")
    extract.set_defaults(func=run_source_extract)

    ingest = subcommands.add_parser(
        "ingest", help="ingest curated source material into Wiki"
    )
    ingest.add_argument("--text", help="curated source text")
    ingest.add_argument("--file", help="path to curated source text file")
    ingest.add_argument(
        "--url",
        help="source URL used as provenance; pair with --text for curated content",
    )
    ingest.add_argument(
        "--analyze",
        action="store_true",
        help="write a canonical external ingest plan without mutating the wiki",
    )
    ingest.add_argument(
        "--apply",
        action="store_true",
        help="apply an approved external ingest plan without regenerating content",
    )
    ingest.add_argument(
        "--recover",
        action="store_true",
        help="recover an interrupted ingest transaction; requires --rollback",
    )
    ingest.add_argument(
        "--rollback",
        action="store_true",
        help="required with --recover; restore transaction pre-states",
    )
    ingest.add_argument(
        "--plan",
        default="",
        help="new external plan path required with --analyze",
    )
    ingest.add_argument(
        "--effective-date",
        default="",
        help="YYYY-MM-DD date to render inside --analyze output; defaults to today",
    )
    ingest.add_argument(
        "--quiet",
        action="store_true",
        help="suppress routine ingest acknowledgement output",
    )
    ingest.add_argument("--title", default="", help="short source title")
    ingest.add_argument(
        "--target-page",
        action="append",
        default=[],
        help="existing wiki page to update",
    )
    ingest.add_argument(
        "--new-page",
        default="",
        help="new wiki page to create only when no existing page covers the concept",
    )
    ingest.add_argument("--new-page-title", default="", help="heading for --new-page")
    ingest.add_argument(
        "--new-page-reason",
        default="",
        help="explicit reason the new page is warranted",
    )
    ingest.add_argument(
        "--key-idea", default="", help="concise durable idea to add and log"
    )
    ingest.add_argument(
        "--concept-review",
        default="",
        choices=("updated", "none-warranted"),
        help="explicit result of reviewing recurring themes across the ingest batch",
    )
    ingest.add_argument(
        "--preserve-raw",
        action="store_true",
        help="unsupported compatibility flag; raw sources stay immutable outside Wiki/",
    )
    ingest.add_argument(
        "--summary-page",
        action="store_true",
        help="compatibility no-op; synthesis pages are allowed without a special flag",
    )
    ingest.add_argument("--json", action="store_true", help="render ingest result as JSON")
    ingest.set_defaults(func=run_ingest)

    return parser


def main(argv: list[str] | None = None) -> int:
    _script_path = pathlib.Path(__file__)
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "ingest":
        modes = sum(bool(value) for value in (args.analyze, args.apply, args.recover))
        if modes > 1:
            parser.error("choose exactly one of --analyze, --apply, or --recover")
        if args.analyze and not args.plan:
            parser.error("ingest --analyze requires --plan FILE")
        if args.apply and not args.plan:
            parser.error("ingest --apply requires --plan FILE")
        if args.recover and not args.rollback:
            parser.error("ingest --recover requires --rollback")
        if args.rollback and not args.recover:
            parser.error("--rollback is only supported with ingest --recover")
        if args.plan and not (args.analyze or args.apply):
            parser.error("--plan is only supported with ingest --analyze or --apply")
        if args.apply:
            return run_ingest_apply(args)
        if args.recover:
            return run_ingest_recover(args)
        if not args.title or not args.key_idea:
            parser.error("ingest requires --title and --key-idea")
    return args.func(args)


if __name__ == "__main__": raise SystemExit(main())
