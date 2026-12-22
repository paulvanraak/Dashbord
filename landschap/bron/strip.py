"""Verwijdert ingesloten texturen uit een GLB; de viewer laadt ze als losse bestanden."""
import sys, json, struct
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); bin_ = b[28+n:]
iv = sorted((i['bufferView'] for i in j.get('images', [])), reverse=True)
for m in j['materials']:
    m.pop('normalTexture', None); m.get('pbrMetallicRoughness', {}).pop('baseColorTexture', None)
for k in ('images', 'textures', 'samplers'): j.pop(k, None)
keep = [i for i in range(len(j['bufferViews'])) if i not in iv]; mp = {o: i for i, o in enumerate(keep)}; out = b''; bv = []
parts = []; L = 0
for i in keep:
    v = dict(j['bufferViews'][i]); d = bin_[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]; d += b'\0'*(-len(d) % 4); v['byteOffset'] = L; L += len(d); parts.append(d); bv.append(v)
j['bufferViews'] = bv; j['buffers'] = [{'byteLength': L}]
for a in j['accessors']:
    if 'bufferView' in a: a['bufferView'] = mp[a['bufferView']]
s = json.dumps(j, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4); out = b''.join(parts)
open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(s)+L)+struct.pack('<I4s', len(s), b'JSON')+s+struct.pack('<I4s', L, b'BIN\0')+out)
