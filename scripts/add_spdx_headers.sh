#!/bin/sh
# add_spdx_headers.sh — Idempotently add SPDX license headers to source files.
#
# Usage: sh scripts/add_spdx_headers.sh
#
# Backend (backend/app/*.py)      → AGPL-3.0-or-later
# Worker  (worker/*.ts)           → AGPL-3.0-or-later
# Frontend (frontend/src/*.ts/tsx) → MIT
#
# Skips files that already contain an SPDX-License-Identifier line.
# POSIX shell — no bashisms.

set -eu

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

add_header_if_missing() {
    _dir="$1"
    _pattern="$2"
    _header="$3"
    _comment_char="$4"

    # shellcheck disable=SC2086
    find "$_dir" -type f -name "$_pattern" 2>/dev/null | while IFS= read -r file; do
        # Skip generated/cache directories and test/story files
        case "$file" in
            */__pycache__/*) continue ;;
            */node_modules/*) continue ;;
            */.venv/*) continue ;;
            */.next/*) continue ;;
            *.stories.*|*.test.*|*.spec.*) continue ;;
            */worker.py) continue ;;
        esac

        # Skip if already has SPDX header
        if grep -q 'SPDX-License-Identifier' "$file" 2>/dev/null; then
            continue
        fi

        # Check for shebang, encoding, or Next.js directive on first line
        # "use client" and "use server" MUST remain the first line in Next.js
        _first_line=$(head -1 "$file")
        case "$_first_line" in
            '#!'*|' -*-'*|'# -*-'*|'"use client"'|'"use server"')
                # Insert after first line
                printf '%s\n%s %s\n' "$_first_line" "$_comment_char" "$_header" > "$file.tmp"
                tail -n +2 "$file" >> "$file.tmp"
                mv "$file.tmp" "$file"
                ;;
            *)
                # Insert at top
                printf '%s %s\n' "$_comment_char" "$_header" > "$file.tmp"
                cat "$file" >> "$file.tmp"
                mv "$file.tmp" "$file"
                ;;
        esac

        printf '  Added: %s\n' "$file"
    done
}

printf 'Adding SPDX headers...\n'

# Backend Python files → AGPL-3.0-or-later
add_header_if_missing "$ROOT/backend/app" '*.py' 'SPDX-License-Identifier: AGPL-3.0-or-later' '#'

# Worker TypeScript files → AGPL-3.0-or-later
add_header_if_missing "$ROOT/worker" '*.ts' 'SPDX-License-Identifier: AGPL-3.0-or-later' '//'

# Frontend TypeScript files → MIT
add_header_if_missing "$ROOT/frontend/src" '*.ts' 'SPDX-License-Identifier: MIT' '//'
add_header_if_missing "$ROOT/frontend/src" '*.tsx' 'SPDX-License-Identifier: MIT' '//'

printf 'Done.\n'
