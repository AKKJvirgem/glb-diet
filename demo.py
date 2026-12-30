"""Generate a small GLB with real PNGs, a duplicate and two material slots."""
import json
import struct
import zlib
from pathlib import Path


def png(n, color):
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data +
                struct.pack('>I', zlib.crc32(kind + data)))
    header = struct.pack('>IIBBBBB', n, n, 8, 2, 0, 0, 0)
    pixels = (b'\0' + color * n) * n
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header) +
            chunk(b'IDAT', zlib.compress(pixels)) + chunk(b'IEND', b''))


def sample():
    cloth = png(2048, b'\x80\x32\x22')
    normal = png(1024, b'\x80\x80\xff')
    binary = bytearray()
    views, images = [], []
    for name, data in [('Cloth', cloth), ('Normal', normal), ('Cloth copy', cloth)]:
        images.append(dict(name=name, bufferView=len(views), mimeType='image/png'))
        views.append(dict(buffer=0, byteOffset=len(binary), byteLength=len(data)))
        binary.extend(data)
        binary.extend(b'\0' * (-len(binary) % 4))
    doc = dict(asset=dict(version='2.0'), buffers=[dict(byteLength=len(binary))],
               bufferViews=views, images=images, textures=[dict(source=i) for i in range(3)],
               materials=[dict(name='Coat', normalTexture=dict(index=1),
                               pbrMetallicRoughness=dict(baseColorTexture=dict(index=0))),
                          dict(name='Sleeve', pbrMetallicRoughness=dict(baseColorTexture=dict(index=2)))])
    raw = json.dumps(doc).encode()
    raw += b' ' * (-len(raw) % 4)
    return (struct.pack('<4sIIII', b'glTF', 2, len(raw)+len(binary)+28, len(raw), 0x4E4F534A)
            + raw + struct.pack('<I4s', len(binary), b'BIN\0') + binary)


if __name__ == '__main__':
    with Path('sample.glb').open('xb') as output:
        output.write(sample())
    print('Created sample.glb. Try: python diet.py sample.glb --budget 12 --protect 1')
