"""Bounded GLB 2 reader. Never resolve file or network references."""
import json
import struct
from pathlib import Path


def read_glb(path):
    with Path(path).open('rb') as stream:
        data = stream.read(256 * 1024**2 + 1)
    if len(data) > 256 * 1024**2:
        raise ValueError('GLB exceeds 256 MiB limit')
    if len(data) < 20 or struct.unpack_from('<4sII', data) != (b'glTF', 2, len(data)):
        raise ValueError('Invalid GLB v2 header or file length')
    offset, doc, binary = 12, None, None
    while offset < len(data):
        if offset + 8 > len(data):
            raise ValueError('Truncated chunk header')
        length, kind = struct.unpack_from('<I4s', data, offset)
        offset += 8
        if length % 4 or length > len(data) - offset:
            raise ValueError('Bad chunk size or alignment')
        chunk = memoryview(data)[offset:offset + length]
        if doc is None:
            if kind != b'JSON' or length > 16 * 1024**2:
                raise ValueError('Expected JSON first, at most 16 MiB')
            doc = json.loads(bytes(chunk).decode('utf-8'))
            if not isinstance(doc, dict) or doc.get('asset', {}).get('version') != '2.0':
                raise ValueError('Expected a glTF 2.0 document')
        elif kind == b'BIN\0' and binary is None:
            binary = chunk
        elif kind in (b'JSON', b'BIN\0'):
            raise ValueError('Duplicate chunk')
        offset += length
    return doc, binary if binary is not None else memoryview(b'')


def element(items, i):
    if type(i) is not int or not 0 <= i < len(items):
        raise ValueError('Invalid array index')
    return items[i]


def payload(doc, binary, image):
    if 'uri' in image:
        raise ValueError('External or data URI skipped')
    view = element(doc.get('bufferViews', []), image.get('bufferView'))
    if view.get('buffer') != 0 or 'uri' in element(doc.get('buffers', []), 0):
        raise ValueError('Not embedded in BIN')
    start, size = view.get('byteOffset', 0), view.get('byteLength')
    limit = doc['buffers'][0]['byteLength']
    if not all(type(v) is int for v in (start, size, limit)) or start < 0 or size <= 0 or start + size > min(limit, len(binary)):
        raise ValueError('Image outside embedded buffer')
    return binary[start:start + size]
