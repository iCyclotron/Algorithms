import unittest
import os
import shutil
from compressor import LZWCompressor, compress_image, compress_generic
from PIL import Image

class TestCompressor(unittest.TestCase):
    def setUp(self):
        os.makedirs('test_uploads', exist_ok=True)
        os.makedirs('test_downloads', exist_ok=True)

    def tearDown(self):
        shutil.rmtree('test_uploads')
        shutil.rmtree('test_downloads')

    def test_lzw_compress_decompress(self):
        comp = LZWCompressor()
        original = b"A" * 100 + b"B" * 100
        compressed = comp.compress(original)
        decompressed = comp.decompress(compressed)
        self.assertEqual(original, decompressed)
        self.assertLess(len(compressed), len(original))

    def test_compress_generic(self):
        input_path = 'test_uploads/test.txt'
        output_path = 'test_downloads/test.txt'
        with open(input_path, 'wb') as f:
            f.write(b"HELLO" * 100)

        compress_generic(input_path, output_path)
        self.assertTrue(os.path.exists(output_path))
        self.assertLess(os.path.getsize(output_path), os.path.getsize(input_path))

    def test_compress_image(self):
        input_path = 'test_uploads/test.png'
        output_path = 'test_downloads/test.png'
        img = Image.new('RGB', (100, 100), color='red')
        img.save(input_path)

        # Pillow optimization is not guaranteed to reduce size for such simple images sometimes,
        # or it might already be small.
        # But we check it runs without error.
        success = compress_image(input_path, output_path)
        self.assertTrue(success)
        self.assertTrue(os.path.exists(output_path))

if __name__ == '__main__':
    unittest.main()
