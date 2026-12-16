set -euo pipefail
p=$1
export PATH="$p/bin:$PATH" UV_CACHE_DIR="$p/uv-cache" UV_PYTHON_INSTALL_DIR="$p/python"
mkdir -p "$p/bin"
curl -fsSL https://astral.sh/uv/0.13.6/install.sh -o "$p/uv-install.sh"
UV_UNMANAGED_INSTALL="$p/bin" sh "$p/uv-install.sh"
uv venv --python 3.12.16 "$p/venv"
uv pip install --python "$p/venv/bin/python" --index-url https://download.pytorch.org/whl/cpu 'torch==2.11.0+cpu'
sed '/^torch==/d' "$p/requirements.txt" > "$p/requirements-no-torch.txt"
uv pip install --python "$p/venv/bin/python" -r "$p/requirements-no-torch.txt"
touch "$p/python-ready"
