#!/usr/bin/env bash
# From the course repository root: bash assignments/02-network-models/report/export.sh
set -euo pipefail
project_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_root"

for tool in pandoc typst; do
  command -v "$tool" >/dev/null 2>&1 || {
    printf 'Missing required tool: %s\n' "$tool" >&2
    exit 1
  }
done
for image in results/network_comparison.png results/degree_distribution.png; do
  [[ -f "$image" ]] || {
    printf 'Missing %s. Run uv run er-ba-models --output results first.\n' "$image" >&2
    exit 1
  }
done

mkdir -p build
pandoc README.md \
  --from=markdown-implicit_figures \
  --to=typst --standalone --wrap=none \
  --syntax-highlighting=idiomatic \
  --template=report/template.typ.template \
  --lua-filter=report/layout.lua \
  --fail-if-warnings \
  --output=build/report.typ

typst compile --root "$project_root" build/report.typ report.pdf
printf 'PDF generated: %s/report.pdf\n' "$project_root"
