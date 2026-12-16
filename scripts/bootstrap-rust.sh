set -euo pipefail
p=$1
export CARGO_HOME="$p/cargo" RUSTUP_HOME="$p/rustup"
curl -fsSL https://static.rust-lang.org/rustup/dist/x86_64-unknown-linux-gnu/rustup-init -o "$p/rustup-init"
chmod +x "$p/rustup-init"
"$p/rustup-init" -y --profile minimal --default-toolchain 1.100.0 --no-modify-path
touch "$p/rust-ready"
