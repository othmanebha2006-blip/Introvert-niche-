{ echo "<!doctype html><meta charset=utf-8><style>body{margin:0;background:#000}</style><body><canvas id=c width=1080 height=1920></canvas><script>const MAP=$(cat map.json);</script>"
for f in geo.js world.js face.js s1_kit.js base.js ep.js; do echo '<script>'; cat $f; echo; echo '</script>'; done; } > ep.html
