#!/bin/sh
# Maakt de lichte webversie (texturen los, gekwantiseerd): sh web.sh   (vereist npx @gltf-transform/cli)
set -e; cd "$(dirname "$0")"; T=${TMPDIR:-/tmp}/landschap_web.glb
python3 strip.py ../model/landschap.glb "$T"
${GLTF:-npx @gltf-transform/cli} quantize "$T" "$T.q.glb" --quantize-position 14
python3 -c 'import sys,base64;open(sys.argv[2],"w").write("{\"glb\":\""+base64.b64encode(open(sys.argv[1],"rb").read()).decode()+"\"}")' "$T.q.glb" ../viewer/landschap.json
cp ../model/pad.json ../model/texturen/*.jpg ../viewer/
