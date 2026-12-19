#!/bin/bash
# One-time setup for the HORRORLORE-style pipeline (Linux, Python 3.11+ / 3.13).
# Installs Blender-as-a-Python-module, Kokoro TTS, audio/image libs, ffmpeg, and downloads the
# TTS model + Montserrat font (all from GitHub; no Hugging Face needed).
set -e
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || (apt-get update && apt-get install -y ffmpeg)
pip install -q bpy kokoro-onnx onnxruntime soundfile scipy numpy pillow fonttools
mkdir -p assets/tts assets/fonts
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
[ -f assets/tts/kokoro-v1.0.onnx ] || curl -L -o assets/tts/kokoro-v1.0.onnx $K/kokoro-v1.0.onnx
[ -f assets/tts/voices-v1.0.bin ]  || curl -L -o assets/tts/voices-v1.0.bin  $K/voices-v1.0.bin
if [ ! -f assets/fonts/Montserrat-Black.ttf ]; then
  curl -L -o assets/fonts/Montserrat-VF.ttf "https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf"
  (cd assets/fonts && python3 - <<'PY'
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
for w, n in ((800, 'ExtraBold'), (900, 'Black'), (700, 'Bold')):
    instantiateVariableFont(TTFont('Montserrat-VF.ttf'), {'wght': w}).save(f'Montserrat-{n}.ttf')
PY
  )
fi
python3 -c "import bpy, kokoro_onnx; print('setup OK, Blender', bpy.app.version_string)"
