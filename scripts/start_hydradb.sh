#!/bin/sh
set -eu

name=customsghost-hydradb
if docker container inspect "$name" >/dev/null 2>&1; then
    docker start "$name"
    exit
fi

root="$PWD/data/hydradb"
mkdir -p "$root/store"
if [ ! -s "$root/auth-token" ]; then
    (umask 077; openssl rand -hex 32 > "$root/auth-token")
fi
docker run -d --name "$name" \
    -p 127.0.0.1:7687:7687 -p 127.0.0.1:9090:9090 \
    -v "$root/store:/data" \
    -v "$root/auth-token:/run/secrets/auth-token:ro" \
    -e CLOUD_PROVIDER=local -e LOCAL_PATH=/data \
    -e GRAPH_NAMESPACE=default -e GRAPH_ID=default \
    -e GRAPH_CELL_ID=cell-0 -e GRAPH_CELLS=cell-0 -e GRAPH_NODE_ID=node-0 \
    -e GRAPH_ADVERTISED_BOLT_ADDR=127.0.0.1:7687 \
    -e GRAPH_BOLT_NODE_ADDRESSES=node-0=127.0.0.1:7687 \
    -e GRAPH_AUTH_TOKEN_FILE=/run/secrets/auth-token -e GRAPH_ALLOW_PLAINTEXT=true \
    ghcr.io/hydra-db/hydradb:0.5.0
