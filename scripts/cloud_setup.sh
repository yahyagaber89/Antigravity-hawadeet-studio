#!/usr/bin/env bash
# Idempotent Cloud Environment Bootstrap for Antigravity-hawadeet-studio
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "[Antigravity-hawadeet-studio] Bootstrapping cloud studio environment in ${REPO_ROOT}..."

# 1. Create standard studio runtime directories
mkdir -p \
  "${REPO_ROOT}/media/raw_footage" \
  "${REPO_ROOT}/media/filmora_exports" \
  "${REPO_ROOT}/media/ready_for_upload" \
  "${REPO_ROOT}/media/broll" \
  "${HOME}/.local/share/fonts/hawadeet"

# 2. Register bundled Cairo Arabic broadcast fonts with Linux fontconfig
if [ -d "${REPO_ROOT}/assets/fonts" ]; then
  cp -f "${REPO_ROOT}/assets/fonts/"*.ttf "${HOME}/.local/share/fonts/hawadeet/" 2>/dev/null || true
  if command -v fc-cache >/dev/null 2>&1; then
    fc-cache -f "${HOME}/.local/share/fonts/hawadeet" >/dev/null 2>&1 || true
  fi
fi

# 3. Ensure non-interactive bash shells load environment exports cleanly
if [ -f "${HOME}/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "${HOME}/.bashrc" 2>/dev/null || true
fi

FALLBACK_PYTHONPATH="export PYTHONPATH=\"${REPO_ROOT}:/opt/pipx/venvs/pytest/lib/python3.12/site-packages:/opt/pipx/venvs/check-jsonschema/lib/python3.12/site-packages:/usr/lib/python3/dist-packages:\${PYTHONPATH:-}\""
if [ -f "${HOME}/.bashrc" ]; then
  grep -qxF "${FALLBACK_PYTHONPATH}" "${HOME}/.bashrc" || echo "${FALLBACK_PYTHONPATH}" >> "${HOME}/.bashrc"
fi

# 4. Install system multimedia & Arabic font packages when apt mirror is reachable
if command -v apt-get >/dev/null 2>&1 && curl -sI --max-time 4 http://archive.ubuntu.com/ubuntu/ >/dev/null 2>&1; then
  echo "[Antigravity-hawadeet-studio] Installing ffmpeg and Arabic OpenType fonts via apt-get..."
  DEBIAN_FRONTEND=noninteractive sudo apt-get update -qq || true
  DEBIAN_FRONTEND=noninteractive sudo apt-get install -y -qq \
    ffmpeg fonts-noto-core fonts-hosny-amiri fontconfig libcairo2 libpango-1.0-0 || true
fi

# 5. Install full Python dependencies when PyPI is reachable
if curl -sI --max-time 4 https://pypi.org/simple/ >/dev/null 2>&1; then
  echo "[Antigravity-hawadeet-studio] Installing Python dependencies from pyproject.toml..."
  python3 -m pip install --no-input --quiet -e "${REPO_ROOT}[dev]"
else
  echo "[Antigravity-hawadeet-studio] Note: PyPI egress restricted in current sandbox; using preinstalled Python 3.12 + PyAV + Playwright + Pillow runtime."
fi

echo "[Antigravity-hawadeet-studio] Cloud bootstrap complete."
