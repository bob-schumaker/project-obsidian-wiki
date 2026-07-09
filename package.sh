#!/bin/sh
set -eu

repo_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
helper="$repo_dir/skills/project-obsidian-wiki/scripts/obsidian_wiki.py"
output="$repo_dir/dist/obsidian-wiki-install"
archive=0
dry_run=0
force=0
install_bootstrap=0

if [ -n "${CODEX_HOME:-}" ]; then
  target="${CODEX_HOME%/}/skills"
else
  target="$HOME/.codex/skills"
fi

usage() {
  cat <<'EOF'
Usage: ./package.sh [options]

Build the packaged obsidian-wiki-install bootstrap skill.

Options:
  --output PATH   package directory to write (default: ./dist/obsidian-wiki-install)
  --archive       also create a zip archive next to the package directory
  --force         replace an existing package output or installed bootstrap skill
  --install       copy the packaged bootstrap skill to ${CODEX_HOME:-~/.codex}/skills
  --target PATH   Codex skills directory for --install
  --dry-run       print package/copy actions without writing
  -h, --help      show this help

Output:
  Packaged skill directory: ./dist/obsidian-wiki-install
  Packaged skill entry:     ./dist/obsidian-wiki-install/SKILL.md
EOF
}

die() {
  printf '%s\n' "$*" >&2
  exit 2
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --output)
      shift
      [ "$#" -gt 0 ] || die "--output requires a path"
      output=$1
      ;;
    --archive)
      archive=1
      ;;
    --force)
      force=1
      ;;
    --install)
      install_bootstrap=1
      ;;
    --target)
      shift
      [ "$#" -gt 0 ] || die "--target requires a path"
      target=$1
      ;;
    --dry-run)
      dry_run=1
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      die "Unknown option: $1"
      ;;
  esac
  shift
done

set -- "$helper" package --output "$output"
[ "$archive" -eq 1 ] && set -- "$@" --archive
[ "$force" -eq 1 ] && set -- "$@" --force
[ "$dry_run" -eq 1 ] && set -- "$@" --dry-run

python3 "$@"

printf 'Packaged skill directory: %s\n' "$output"
printf 'Packaged skill entry: %s\n' "$output/SKILL.md"
if [ "$archive" -eq 1 ]; then
  printf 'Packaged skill archive: %s\n' "${output%/}.zip"
fi

if [ "$install_bootstrap" -eq 0 ]; then
  exit 0
fi

[ -n "$target" ] || die "--target must not be empty"
destination="${target%/}/obsidian-wiki-install"

if [ "$dry_run" -eq 1 ]; then
  printf 'Would copy packaged skill to: %s\n' "$destination"
  printf 'Dry run only; no packaged skill was copied.\n'
  exit 0
fi

[ -d "$output" ] || die "Package output is missing: $output"

if [ -e "$destination" ] || [ -L "$destination" ]; then
  [ "$force" -eq 1 ] || die "Destination exists: $destination (rerun with --force to replace it)"
  rm -rf "$destination"
fi

mkdir -p "$target"
cp -R "$output" "$destination"

printf 'Installed packaged skill: %s\n' "$destination"
printf 'Restart Codex, then run $obsidian-wiki-install.\n'
