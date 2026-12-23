"""Index pictures -> sprites. A figure is a short list of 8x16 pieces placed freely, so no piece is wasted on nothing."""
import numpy as np


def cover(mask):
    """fewest 8x16 boxes over the marked points: [(y, x)]"""
    ys, xs = np.where(mask)
    if not len(ys): return []
    best = None
    for off in range(8):
        boxes = []
        for x0 in range(xs.min()-off, xs.max()+1, 8):
            r = np.where(mask[:, max(x0, 0):x0+8].any(1))[0]
            while len(r): boxes.append((int(r[0]), int(x0))); r = r[r >= r[0]+16]
        if best is None or len(boxes) < len(best): best = boxes
    return best


def tiles816(px):
    """16 x 8 indices -> 32 bytes"""
    b = 1 << np.arange(7, -1, -1); p = px.astype(np.uint8)
    return np.stack([((p & 1)*b).sum(1), ((p >> 1 & 1)*b).sum(1)], 1).astype(np.uint8).tobytes()


def figure(img, ax, ay, pal_a, pal_b, most=7, slot=256):
    """32 bytes: count, then y, x, palette of each piece; then the tiles. Second-layer pieces come first (in front)"""
    img = img.copy(); H, W = img.shape
    for tryb in range(4):
        A = cover((img > 0) & (img < 5)); B = cover(img >= 5)
        if len(A)+len(B) <= most: break
        n = [((img[max(y, 0):y+16, max(x, 0):x+8]) >= 5).sum() for y, x in B]; y, x = B[int(np.argmin(n))]; s = img[max(y, 0):y+16, max(x, 0):x+8]; s[s >= 5] = np.array([0, 0, 0, 0, 0, 2, 3, 3])[s[s >= 5]]
    big = np.zeros((H+32, W+32), np.uint8); big[16:16+H, 16:16+W] = img; head = bytearray([len(A)+len(B)]); body = b''
    for lay, L, pal in ((1, B, pal_b), (0, A, pal_a)):
        for y, x in L:
            t = big[y+16:y+32, x+16:x+24]; t = np.where(t >= 5, t-4, 0) if lay else np.where(t < 5, t, 0)
            head += bytes(((y-ay+16) & 255, (x-ax+8) & 255, pal)); body += tiles816(t)
    assert len(head) <= 32; r = bytes(head)+b'\0'*(32-len(head))+body; assert len(r) <= slot; return r


def grid(img, cols, rows):
    """plain block of cols x rows 8x16 pieces, column by column of each row"""
    return b''.join(tiles816(img[r*16:r*16+16, c*8:c*8+8]) for r in range(rows) for c in range(cols))
