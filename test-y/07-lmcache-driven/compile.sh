source env.sh
mkdir -p tmp evidence
uv pip install --python "$PYO3_PYTHON" --target "$p/extra" -r server.txt
cp -a y8 y9
gzip -dc frames.patch.gz | (cd y9 && git apply -)
bash build.sh y8 y9
