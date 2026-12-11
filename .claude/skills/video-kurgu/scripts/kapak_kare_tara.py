"""Ham çekimleri tarar: yüz önden mi, ağız düz mü, net mi, yaslanmış mı -> skor."""
import cv2, json, sys, math, numpy as np
D = "/tmp/claude-0/-home-user-aysunbektas-com/7359fac8-e048-5336-a58c-069672dfdf3f/scratchpad"
det = cv2.FaceDetectorYN.create(f"{D}/kapak/models/yunet.onnx", "", (540, 960), 0.8)
rows = []
for name in ["IMG_7182", "IMG_7184", "IMG_7187"]:
    cap = cv2.VideoCapture(f"{D}/spot/px/{name}.mkv")
    fps = cap.get(cv2.CAP_PROP_FPS); step = int(round(fps / 3))  # 3 kare/sn
    i = 0
    while True:
        ok = cap.grab()
        if not ok: break
        if i % step == 0:
            ok, fr = cap.retrieve()
            sm = cv2.resize(fr, (540, 960))
            _, faces = det.detect(sm)
            if faces is not None and len(faces) == 1:
                f = faces[0] * 2
                x, y, w, h = f[:4]; re, le, no, rm, lm = f[4:14].reshape(5, 2)
                ed = np.linalg.norm(le - re)
                emid = (le + re) / 2
                yaw = (no[0] - emid[0]) / ed
                roll = math.degrees(math.atan2(le[1] - re[1], le[0] - re[0]))
                mroll = math.degrees(math.atan2(lm[1] - rm[1], lm[0] - rm[0]))
                mtilt = abs(mroll - roll)
                mw = np.linalg.norm(lm - rm) / ed
                gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
                x0, y0 = int(max(x, 0)), int(max(y, 0))
                crop = gray[y0:int(y + h), x0:int(x + w)]
                sharp = cv2.Laplacian(crop, cv2.CV_64F).var() if crop.size else 0
                rows.append(dict(src=name, t=round(i / fps, 2), w=round(float(w)), cy=round(float(y + h / 2)),
                                 yaw=round(float(yaw), 3), roll=round(roll, 1), mtilt=round(mtilt, 1),
                                 mw=round(float(mw), 3), sharp=round(float(sharp), 1), sc=round(float(f[14] / 2), 3)))
        i += 1
    print(name, len(rows), file=sys.stderr)
json.dump(rows, open(f"{D}/kapak/scan.json", "w"))
