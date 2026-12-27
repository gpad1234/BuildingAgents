#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
NODE_DIR="$SCRIPT_DIR/.tools/node-v22.24.0-darwin-x64"

export PATH="$NODE_DIR/bin:$PATH"
export NPM_CONFIG_CACHE="$SCRIPT_DIR/.npm-cache"

cd "$SCRIPT_DIR"
npm run dev -- --host 127.0.0.1
