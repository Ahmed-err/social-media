cd "$(dirname "$0")"; timeout 100 node shot.js snap "$@"; cd /tmp/claude-0/s/922289675591/scratchpad; python3 - "$@" <<'P'
import cv2,numpy as np,sys
i=[cv2.resize(cv2.imread(f'x_{k}.jpg'),(324,576),interpolation=3) for k in sys.argv[1:]]
while len(i)%6:i.append(i[0]*0)
cv2.imwrite('sh1.jpg',np.vstack([np.hstack(i[a:a+6]) for a in range(0,len(i),6)]))
P
