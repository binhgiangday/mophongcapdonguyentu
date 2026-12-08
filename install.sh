#!/usr/bin/env bash
set -euo pipefail

repo_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
tools_dir="$repo_dir/.atomistic-tools"
mkdir -p "$tools_dir/bin" "$tools_dir/cache/mesa"

if [[ ! -x "$tools_dir/bin/pixi" ]]; then
    staging=$(mktemp -d)
    trap 'rm -rf -- "$staging"' EXIT
    asset=pixi-x86_64-unknown-linux-musl.tar.gz
    curl --fail --silent --show-error --location --retry 2 \
        "https://github.com/prefix-dev/pixi/releases/download/v0.86.0/$asset" \
        --output "$staging/$asset"
    (
        cd "$staging"
        printf '%s  %s\n' 2cc953162d7e5d2023d2063743c7c7a1a1f3230d603e25203943246309803479 "$asset" | sha256sum --check
        tar -xzf "$asset" pixi
    )
    install -m 0755 "$staging/pixi" "$tools_dir/bin/pixi"
fi

export PIXI_CACHE_DIR="${PIXI_CACHE_DIR:-$tools_dir/cache/pixi}"
export XDG_CACHE_HOME="$tools_dir/cache"
"$tools_dir/bin/pixi" install --locked --manifest-path "$repo_dir/pixi.toml"

if [[ ! -x "$tools_dir/python/bin/python" ]]; then
    python3.12 -m venv "$tools_dir/python"
fi
python="$tools_dir/python/bin/python"
"$python" -m pip --disable-pip-version-check --no-cache-dir install --only-binary=:all: \
    'lammps==2025.7.22.4.0' 'mpich==4.3.2' 'ovito==3.17.2' 'numpy==2.5.5' \
    'PySide6-Essentials==6.12.1' 'shiboken6==6.12.1' 'traits==7.3.0'
"$python" -m pip --disable-pip-version-check --no-cache-dir check
