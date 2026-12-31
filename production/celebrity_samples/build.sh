#!/bin/bash
# build.sh NODE_FOLDER VOICE_FOLDER OUT NAME : bundles one sample (paper, plush or pixel) into OUT, ready for render.js
cd "$(dirname "$0")" && mkdir -p "$3" && cp -r fonts "$3/" && cp ../legend_roulette/render.js "$3/" && echo '<!doctype html><body style="margin:0;background:#000"><script src="bundle.js"></script>' > "$3/index.html" && NODE_PATH="$1/node_modules" "$1/node_modules/.bin/esbuild" "$4.js" --bundle --alias:voice="$2" --outfile="$3/bundle.js" --log-level=warning
