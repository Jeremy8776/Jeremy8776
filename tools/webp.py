"""Writes an animated WebP out of frames that are each compressed alone.

The usual encoders keep pixels of the frame before where the new ones are nearly the same. In moving film that leaves
blocks and ghosts on every soft surface. Here a frame never shows through, and only the box that changed is stored.
Format: https://developers.google.com/speed/webp/docs/riff_container
"""
import io
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image


def _chunk(name: bytes, data: bytes) -> bytes:
    return name + struct.pack("<I", len(data)) + data + b"\0" * (len(data) % 2)


def _int24(value: int) -> bytes:
    return struct.pack("<I", value)[:3]


def _picture(pixels: np.ndarray, quality: int) -> bytes:
    """The VP8 part of a normal still WebP."""
    file = io.BytesIO()
    Image.fromarray(pixels).save(file, "WEBP", quality=quality, method=6)
    data = file.getvalue()
    assert data[12:16] == b"VP8 ", "a frame must be lossy and without transparency"
    return data[12:]


def _changed(before: np.ndarray | None, now: np.ndarray) -> tuple[int, int, int, int]:
    """Left, top, right, bottom of what is new. A frame may only start at an even pixel."""
    high, wide = now.shape[:2]
    if before is None:
        return 0, 0, wide, high
    new = (before != now).any(axis=2)
    rows, cols = np.flatnonzero(new.any(axis=1)), np.flatnonzero(new.any(axis=0))
    if not len(rows):
        return 0, 0, 2, 2
    return int(cols[0]) & ~1, int(rows[0]) & ~1, int(cols[-1]) + 1, int(rows[-1]) + 1


def write(to: Path, frames: list[np.ndarray], milliseconds: int, quality: int) -> None:
    high, wide = frames[0].shape[:2]
    boxes = [_changed(frames[i - 1] if i else None, frame) for i, frame in enumerate(frames)]
    with ThreadPoolExecutor(8) as workers:
        parts = list(workers.map(lambda job: _picture(job[0][job[1][1]:job[1][3], job[1][0]:job[1][2]].copy(), quality), zip(frames, boxes)))
    body = _chunk(b"VP8X", bytes([0x02, 0, 0, 0]) + _int24(wide - 1) + _int24(high - 1)) + _chunk(b"ANIM", struct.pack("<IH", 0xFFFFFFFF, 0))
    for (left, top, right, bottom), part in zip(boxes, parts):
        head = b"".join(_int24(v) for v in (left // 2, top // 2, right - left - 1, bottom - top - 1, milliseconds))
        body += _chunk(b"ANMF", head + bytes([0x02]) + part)  # 2: put it on top as it is, with no blending
    to.write_bytes(b"RIFF" + struct.pack("<I", len(body) + 4) + b"WEBP" + body)
