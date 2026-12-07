from pathlib import Path
import hashlib
import json
import re
import shutil
import struct
import sys
import zlib

root = Path(__file__).resolve().parent
asset_id = sys.argv[1]
assert re.fullmatch(r'[0-9]{2}-[a-z0-9-]+', asset_id)
record_path = root / 'results' / (asset_id + '.json')
record = json.loads(record_path.read_text())
source = Path(record['generatedSource'])
data = source.read_bytes()
assert data[:8] == b'\x89PNG\r\n\x1a\n'
position = 8
compressed = []
ended = False
while position < len(data):
    length = struct.unpack('>I', data[position:position + 4])[0]
    kind = data[position + 4:position + 8]
    body = data[position + 8:position + 8 + length]
    crc = struct.unpack('>I', data[position + 8 + length:position + 12 + length])[0]
    assert zlib.crc32(kind + body) & 0xffffffff == crc
    if kind == b'IHDR':
        record['width'], record['height'] = struct.unpack('>II', body[:8])
    if kind == b'IDAT':
        compressed.append(body)
    position += length + 12
    if kind == b'IEND':
        ended = True
        break
assert ended and position == len(data) and zlib.decompress(b''.join(compressed))
record['sha256'] = hashlib.sha256(data).hexdigest()
record.setdefault('file', 'concepts/' + asset_id + '.png')
destination = root / record['file']
destination.parent.mkdir(exist_ok=True)
if not destination.exists():
    shutil.copy2(source, destination)
assert hashlib.sha256(destination.read_bytes()).hexdigest() == record['sha256']
record['integrityChecked'] = True
record_path.write_text(json.dumps(record, indent=2) + '\n')
print(asset_id, 'saved', record['width'], record['height'])
