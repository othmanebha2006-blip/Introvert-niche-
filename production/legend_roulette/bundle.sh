#!/bin/bash
# needs: npm i three esbuild in the folder given as $1
cd "$(dirname "$0")" && NODE_PATH="$1/node_modules" "$1/node_modules/.bin/esbuild" "${2:-main.js}" --bundle --outfile=bundle.js --log-level=warning
