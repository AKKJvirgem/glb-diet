"""Read dimensions only. No image decoding or pixel allocation."""
import struct


def dimensions(data):
    if len(data) >= 24 and data[:16] == b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR':
        w, h = struct.unpack_from('>II', data, 16)
    elif data[:2] == b'\xff\xd8':
        w, h = jpeg_size(data)
    elif len(data) >= 30 and data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        tag = bytes(data[12:16])
        if tag == b'VP8X':
            w, h = (1 + int.from_bytes(data[i:i+3], 'little') for i in (24, 27))
        elif tag == b'VP8L' and data[20] == 47:
            bits = struct.unpack_from('<I', data, 21)[0]
            w, h = (bits & 16383) + 1, ((bits >> 14) & 16383) + 1
        elif tag == b'VP8 ' and data[23:26] == b'\x9d\x01\x2a':
            w, h = (v & 16383 for v in struct.unpack_from('<HH', data, 26))
        else:
            raise ValueError('Unknown WebP header')
    else:
        raise ValueError('Unsupported or truncated image')
    if min(w, h) < 1 or max(w, h) > 131072:
        raise ValueError('Invalid or extreme dimensions')
    return w, h


def jpeg_size(data):
    i = 2
    while i + 4 <= len(data) and data[i] == 255:
        i += 1
        if data[i] == 255:
            continue
        marker = data[i]
        i += 1
        if marker in (217, 218):
            break
        size = struct.unpack_from('>H', data, i)[0]
        if size < 2 or i + size > len(data):
            break
        if marker in (192, 193, 194, 195, 197, 198, 199, 201, 202, 203, 205, 206, 207) and size >= 8:
            h, w = struct.unpack_from('>HH', data, i + 3)
            return w, h
        i += size
    raise ValueError('Missing JPEG frame')
