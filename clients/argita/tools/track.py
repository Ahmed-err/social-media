import cv2, numpy as np, glob, json, sys
lap = sorted(glob.glob(sys.argv[1] + '/l*.png'))
def gmask(img):
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    return cv2.inRange(h, (35, 60, 50), (90, 255, 255))
def corners(m):
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    c = max(cs, key=cv2.contourArea)
    hull = cv2.convexHull(c)
    for eps in np.linspace(0.01, 0.08, 30):
        a = cv2.approxPolyDP(hull, eps * cv2.arcLength(hull, True), True)
        if len(a) == 4: break
    p = a.reshape(-1, 2).astype(float) if len(a) == 4 else None
    if p is None:
        p = hull.reshape(-1, 2).astype(float)
        s = p.sum(1); d = p[:, 0] - p[:, 1]
        p = np.array([p[s.argmin()], p[d.argmax()], p[s.argmax()], p[d.argmin()]])
    # order TL, TR, BR, BL
    s = p.sum(1); d = p[:, 0] - p[:, 1]
    return [p[s.argmin()].tolist(), p[d.argmax()].tolist(), p[s.argmax()].tolist(), p[d.argmin()].tolist()]
Q = []
for f in lap:
    Q.append(corners(gmask(cv2.imread(f))))
Q = np.array(Q)
# temporal smoothing
k = 9; pad = np.pad(Q, ((k//2, k//2), (0, 0), (0, 0)), mode='edge')
S = np.stack([pad[i:i+len(Q)] for i in range(k)]).mean(0)
print('max jitter', np.abs(Q - S).max())
json.dump(S.tolist(), open(sys.argv[2], 'w'))
print(S[0].round(), S[-1].round())
