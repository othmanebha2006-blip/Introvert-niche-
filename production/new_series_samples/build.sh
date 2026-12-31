for v in A B C; do { echo "<!doctype html><meta charset=utf-8><style>body{margin:0;background:#000}</style><body data-v=$v><canvas id=c width=1080 height=1920></canvas>"
for f in geo.js world.js face.js s1_kit.js yr.js; do echo '<script>'; cat $f; echo; echo '</script>'; done; } > $v.html; done
