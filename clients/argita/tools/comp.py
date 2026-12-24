import cv2, numpy as np, glob, json, sys, os
lapd, sited, qf, outd = sys.argv[1:5]
lap = sorted(glob.glob(lapd + '/l*.png')); site = sorted(glob.glob(sited + '/s*.png'))
Q = json.load(open(qf)); os.makedirs(outd, exist_ok=True)
n = len(site)
for i in range(n):
    li = min(i, len(lap) - 1)
    L = cv2.imread(lap[li]).astype(np.float32)
    S = cv2.imread(site[i])
    S = cv2.resize(S, (2560, 1600), interpolation=cv2.INTER_CUBIC) if False else S
    q = np.array(Q[li], np.float32)
    c = q.mean(0); q = c + (q - c) * 1.012   # grow slightly to cover green edges
    h, w = S.shape[:2]
    M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), q)
    W = cv2.warpPerspective(S, M, (L.shape[1], L.shape[0]), flags=cv2.INTER_AREA if False else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32)
    # soft greenness matte
    b, g, r = L[..., 0], L[..., 1], L[..., 2]
    gm = np.clip((g - np.maximum(r, b)) / 60.0, 0, 1)
    poly = np.zeros(L.shape[:2], np.uint8); cv2.fillConvexPoly(poly, q.astype(np.int32), 255)
    poly = cv2.erode(poly, np.ones((3, 3), np.uint8))
    a = np.maximum(gm, (poly > 0) * 0.0)
    a = np.where(poly > 0, np.clip(gm * 1.6, 0, 1), gm * 0)  # inside screen: replace green
    a = cv2.GaussianBlur(a, (3, 3), 0)[..., None]
    # screen light: tiny gloss + vignette
    Ld = L.copy(); Ld[..., 1] = np.minimum(g, np.maximum(r, b) * 1.02 + 4)  # despill plate only
    O = Ld * (1 - a) + W * a
    cv2.imwrite(f'{outd}/c{i:04d}.png', np.clip(O, 0, 255).astype(np.uint8))
print('done', n)
