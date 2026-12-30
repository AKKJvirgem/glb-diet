import tempfile
import unittest
from pathlib import Path
from container_glb import payload, read_glb
from demo import sample
from inventory import inspect_glb
from pixels import dimensions


class ReaderTests(unittest.TestCase):
    def test_duplicates_and_usage(self):
        with tempfile.TemporaryDirectory() as folder:
            model = Path(folder) / 'example.glb'
            model.write_bytes(sample())
            report = inspect_glb(model)
            self.assertEqual(report['skipped'], [])
            self.assertEqual(report['images'][0]['ids'], [0, 2])
            self.assertEqual(len(report['images'][0]['slots']), 2)
            self.assertEqual(report['unique_bytes'], 27962024)
            self.assertEqual(report['entry_bytes'], 50331644)
            model.write_bytes(model.read_bytes()[:-1])
            with self.assertRaises(ValueError):
                read_glb(model)

    def test_ignore_uri(self):
        with self.assertRaises(ValueError):
            payload({}, b'', {'uri': 'file.png'})

    def test_bad_bounds(self):
        doc = dict(buffers=[dict(byteLength=4)], bufferViews=[dict(buffer=0, byteLength=5)])
        for index in (-1, 0, True):
            with self.assertRaises(ValueError):
                payload(doc, b'1234', dict(bufferView=index))

    def test_progressive_jpeg(self):
        header = bytes.fromhex('ff d8 ff e0 00 02 ff c2 00 0b 08 00 09 00 06 01 01 11 00')
        self.assertEqual(dimensions(header), (6, 9))

    def test_webp(self):
        data = b'RIFF' + bytes(4) + b'WEBPVP8X' + bytes(8) + bytes([7, 0, 0, 2, 0, 0])
        self.assertEqual(dimensions(data), (8, 3))

    def test_broken_header(self):
        for data in (b'', b'\xff\xd8\xff\xc0\0\0', bytes(40)):
            with self.assertRaises(ValueError):
                dimensions(data)
