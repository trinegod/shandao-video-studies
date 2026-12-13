"""Read-only PNG/manifest validation before resuming or exporting a take."""
import argparse
import hashlib
import json
import re
import struct
import zlib
from pathlib import Path


def validate_png(path, dimensions):
    data = path.read_bytes()
    if data[:8] != b'\x89PNG\r\n\x1a\n':
        raise ValueError(f'Bad PNG signature: {path}')
    pos, compressed, kinds = 8, bytearray(), []
    while pos < len(data):
        if pos + 12 > len(data):
            raise ValueError(f'Truncated chunk: {path}')
        size = struct.unpack('>I', data[pos:pos+4])[0]
        kind = data[pos+4:pos+8]
        end = pos + size + 12
        if end > len(data):
            raise ValueError(f'Truncated payload: {path}')
        payload = data[pos+8:end-4]
        crc = struct.unpack('>I', data[end-4:end])[0]
        if zlib.crc32(kind + payload) & 0xffffffff != crc:
            raise ValueError(f'CRC failure: {path}')
        kinds.append(kind)
        if kind == b'IHDR':
            if len(payload) != 13:
                raise ValueError(f'Bad header: {path}')
            w, h, bits, color, compression, filtering, interlace = struct.unpack('>IIBBBBB', payload)
            if (w, h) != tuple(dimensions) or (bits, color, compression, filtering, interlace) != (8, 2, 0, 0, 0):
                raise ValueError(f'Unexpected image format: {path}')
        elif kind == b'IDAT':
            compressed.extend(payload)
        elif kind == b'IEND':
            if size or end != len(data):
                raise ValueError(f'Invalid PNG ending: {path}')
        pos = end
    if not kinds or kinds[0] != b'IHDR' or kinds[-1] != b'IEND' or kinds.count(b'IHDR') != 1 or kinds.count(b'IEND') != 1 or not compressed:
        raise ValueError(f'Missing PNG structure: {path}')
    decoder = zlib.decompressobj()
    pixels = decoder.decompress(compressed) + decoder.flush()
    row = 1 + dimensions[0] * 3
    if not decoder.eof or decoder.unused_data or len(pixels) != row * dimensions[1] or any(pixels[i] > 4 for i in range(0, len(pixels), row)):
        raise ValueError(f'Invalid decompressed scanlines: {path}')
    return hashlib.sha256(data).hexdigest(), len(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--allow-incomplete', action='store_true')
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    reports = []
    for job_path in sorted(args.root.rglob('job.json')):
        folder = job_path.parent
        job = json.loads(job_path.read_text())
        wanted = {f'{i:04d}.png' for i in job['frames']}
        present = {p.name for p in folder.glob('*.png') if re.fullmatch(r'\d{4}\.png', p.name)}
        if present - wanted or (not args.allow_incomplete and wanted != present):
            raise ValueError(f'Unexpected or missing frames: {folder}')
        hashes_path = folder / 'hashes.json'
        hashes = json.loads(hashes_path.read_text()) if hashes_path.exists() else {}
        if not args.allow_incomplete and set(hashes) != wanted:
            raise ValueError(f'Incomplete hash manifest: {folder}')
        sizes = []
        for name in sorted(present):
            sha, size = validate_png(folder / name, (job['width'], job['height']))
            if name in hashes and sha != hashes[name]:
                raise ValueError(f'Hash mismatch: {folder / name}')
            sizes.append(size)
        reports.append({'folder': str(folder), 'study': job['study'], 'mode': job['mode'], 'frames': len(present), 'samples': job['samples'], 'bytes': sum(sizes), 'largest_frame_bytes': max(sizes, default=0)})
    if not reports:
        raise ValueError('No frame job manifests found')
    result = {'status': 'passed', 'jobs': reports, 'validated_frames': sum(x['frames'] for x in reports)}
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
