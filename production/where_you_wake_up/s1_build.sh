cd "$(dirname "$0")"
{ echo '<!doctype html><meta charset=utf-8><style>body{margin:0;background:#000}</style><canvas id="c" width=1080 height=1920></canvas>'
for f in geo.js s1_world.js face.js s1_kit.js s1_tiger.js s1_main.js; do echo '<script>'; cat $f; echo; echo '</script>'; done; } > style1.html
