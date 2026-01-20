import os
import struct
from PIL import Image
import io

class LZWCompressor:
    def __init__(self, max_dict_size=65536):
        self.max_dict_size = max_dict_size

    def compress(self, input_bytes):
        """
        Compresses bytes using LZW algorithm.
        Returns a bytearray of compressed data (16-bit codes).
        """
        dictionary = {bytes([i]): i for i in range(256)}
        next_code = 256
        w = bytes()
        compressed_data = bytearray()

        # Helper to append 16-bit code
        def append_code(code):
            # Using Big Endian for 16-bit codes
            compressed_data.extend(struct.pack('>H', code))

        for b in input_bytes:
            c = bytes([b])
            wc = w + c
            if wc in dictionary:
                w = wc
            else:
                append_code(dictionary[w])
                if len(dictionary) < self.max_dict_size:
                    dictionary[wc] = next_code
                    next_code += 1
                w = c

        if w:
            append_code(dictionary[w])

        return compressed_data

    def decompress(self, compressed_bytes):
        """
        Decompresses bytes using LZW algorithm.
        Expects 16-bit codes.
        """
        dictionary = {i: bytes([i]) for i in range(256)}
        next_code = 256

        # Read 16-bit codes
        codes = []
        for i in range(0, len(compressed_bytes), 2):
            if i + 2 <= len(compressed_bytes):
                code = struct.unpack('>H', compressed_bytes[i:i+2])[0]
                codes.append(code)

        if not codes:
            return bytes()

        w = dictionary[codes[0]]
        decompressed_data = bytearray(w)

        for k in codes[1:]:
            if k in dictionary:
                entry = dictionary[k]
            elif k == next_code:
                entry = w + bytes([w[0]])
            else:
                raise ValueError(f"Bad compressed k: {k}")

            decompressed_data.extend(entry)

            if len(dictionary) < self.max_dict_size:
                dictionary[next_code] = w + bytes([entry[0]])
                next_code += 1

            w = entry

        return decompressed_data

def compress_image(input_path, output_path):
    """
    Compresses an image by optimizing it using Pillow.
    Preserves the format based on extension.
    """
    try:
        with Image.open(input_path) as img:
            # Check format
            fmt = img.format
            if not fmt:
                # If format is not detected, infer from extension
                ext = os.path.splitext(input_path)[1].lower()
                if ext in ['.jpg', '.jpeg']:
                    fmt = 'JPEG'
                elif ext == '.png':
                    fmt = 'PNG'
                elif ext == '.gif':
                    fmt = 'GIF'
                elif ext == '.webp':
                    fmt = 'WEBP'
                else:
                    # Fallback to saving as is, maybe just copying?
                    # But we want to try to compress.
                    pass

            # Options for compression
            save_args = {'optimize': True}

            if fmt == 'JPEG':
                save_args['quality'] = 60 # Reduce quality for compression
            elif fmt == 'WEBP':
                save_args['quality'] = 75
            elif fmt == 'PNG':
                save_args['compress_level'] = 9 # Max compression

            img.save(output_path, format=fmt, **save_args)
            return True
    except Exception as e:
        print(f"Image compression failed: {e}")
        return False

def compress_generic(input_path, output_path):
    """
    Compresses any file using LZW.
    """
    try:
        with open(input_path, 'rb') as f:
            data = f.read()

        compressor = LZWCompressor()
        compressed = compressor.compress(data)

        with open(output_path, 'wb') as f:
            f.write(compressed)
        return True
    except Exception as e:
        print(f"Generic compression failed: {e}")
        return False

def process_file(input_path, output_path):
    """
    Decides how to compress the file based on extension.
    """
    ext = os.path.splitext(input_path)[1].lower()
    image_exts = ['.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp', '.tiff']

    if ext in image_exts:
        # Try image compression
        # Note: If image compression results in larger file (sometimes happens with optimize=True on already optimized images),
        # we might want to keep original. But the requirement is "compresses files".
        # We will try.
        success = compress_image(input_path, output_path)
        if success:
            return True
        else:
            # Fallback to generic if image loading fails
            return compress_generic(input_path, output_path)
    else:
        return compress_generic(input_path, output_path)

if __name__ == "__main__":
    # Test LZW
    comp = LZWCompressor()
    original = b"TOBEORNOTTOBEORTOBEORNOT"
    compressed = comp.compress(original)
    decompressed = comp.decompress(compressed)
    print(f"Original: {original}")
    print(f"Compressed: {compressed}")
    print(f"Decompressed: {decompressed}")
    assert original == decompressed
    print("LZW Test Passed")
