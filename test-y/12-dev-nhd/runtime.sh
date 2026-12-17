#!/usr/bin/env bash
# Run from the host's new work directory. One GPU per container.
set -euo pipefail
: "${GPU_INDEX:?provide one physical GPU index}"
: "${OWNER:?provide the verified account email}"
: "${CONTAINER:?provide a unique container name}"
[[ $GPU_INDEX =~ ^[0-9]+$ ]]
image=lmcache/vllm-openai@sha256:80f17c561c204eb8b9f9e541626cfa6b2011ca11b444474488fcb27704333e20
docker run --rm -d --name "$CONTAINER" --label "gpudesk.owner=$OWNER" \
    --gpus "device=$GPU_INDEX" --entrypoint bash --user "$(id -u):$(id -g)" \
    --shm-size=3g --memory=29g --ulimit memlock=-1 --cpuset-cpus 100-107 \
    -e HOME=/bench/home -e CUDA_VISIBLE_DEVICES=0 -v "$PWD:/bench" -w /bench \
    "$image" -c "sleep ${LIMIT_SECONDS:-2400}"
expected=$(nvidia-smi -i "$GPU_INDEX" --query-gpu=uuid --format=csv,noheader)
actual=$(docker exec "$CONTAINER" nvidia-smi --query-gpu=uuid --format=csv,noheader)
test "$actual" = "$expected"
docker exec "$CONTAINER" python -c 'import torch;assert torch.cuda.device_count()==1;print(torch.cuda.get_device_properties(0))'
