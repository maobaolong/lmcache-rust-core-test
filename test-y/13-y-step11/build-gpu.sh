#!/usr/bin/env bash
set -euo pipefail
: "${OWNER:?supply verified owner email}"
image=lmcache/vllm-openai@sha256:80f17c561c204eb8b9f9e541626cfa6b2011ca11b444474488fcb27704333e20
docker run --rm --entrypoint bash --user "$(id -u):$(id -g)" --label "gpudesk.owner=$OWNER" \
    -e NVIDIA_VISIBLE_DEVICES=none -e CUDA_VISIBLE_DEVICES= -e HOME=/bench/home \
    -v "$PWD:/bench" -w /bench --cpuset-cpus 80-87 --memory=29g "$image" -ec \
    'bash build.sh >build.log 2>&1 && bash prepare_gpu.sh'
