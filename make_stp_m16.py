# -*- coding: utf-8 -*-
"""3D データ (STP) の M1.6 ねじを、株式会社カネコの A4 図面書式で 2D の図面にする。

元の資料: 依頼者から受け取った STP ファイル (製品名 M1_6_FAI4_6、Creo Parametric で出力、単位 mm)。
外形の寸法は STP の面・稜線の座標から読み取った値。公差、表面処理の指定はデータに無い。
その後の指示: 材質は S45C。注記はすべて削除。頭部の十字溝を二面幅 2・深さ 1.1 の六角穴に変更。

読み取った形 (STP の座標 x = 軸方向。頭の端面が x = -0.5、ねじ先が x = 6.3):
- 頭部: φ4.6 × 3.0。両端の角は C0.1 (φ4.4 と φ4.6 の円の位置から)。
- 段: φ2.6 × 0.5 の円筒のあと 45° で φ2.0 まで細くなる (C0.3 にあたる)。段の長さは合わせて 0.8。
- 軸: φ1.6 × 3.0、先端は C0.1。ねじの表示 (コスメティックねじ) は谷の径 φ1.25、
  長さ 2.9 (段の座面から 0.1 離れた所からねじ先まで)。
- 元の十字溝 (指示で六角穴に変更): 溝幅 0.25、端面での長さ 1.5、中心の深さ 0.875。
六角穴の深さ 1.1 は、六角の平らな面が続く深さとし、その先はドリル先 118° の円すいとして描いた (寸法は入れない)。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, hdim, leader, load_template, fill_title, render, vdim  # noqa: E402
from make_knurl_screw import fmt  # noqa: E402

DK = 4.6        # 頭部の径
LK = 3.0        # 頭部の長さ
CK = 0.1        # 頭部の両端の面取り
DC = 2.6        # 段の径
LC1 = 0.5       # 段の円筒部の長さ
LC = 0.8        # 段の長さ (45° の面取りを含む)
DC2 = 2.0       # 段の面取りの小径 (座面側)
D = 1.6         # ねじの呼び径
D1 = 1.25       # ねじの谷の径 (STP のねじ表示の径)
LS = 3.0        # 軸の長さ
LT = 2.9        # ねじ部の長さ
CE = 0.1        # ねじ先の面取り
L = LK + LC + LS
HS = 2.0        # 六角穴の二面幅
HT = 1.1        # 六角穴の深さ
S = 10.0        # 尺度 10/1
TITLE = {"品番": "", "図番": "", "得意先": "", "品名": "六角穴付きねじ M1.6 頭部φ4.6",
         "尺度": "10/1", "材質": "S45C"}
FILE = "六角穴付きねじ_M1.6_頭部φ4.6.pdf"


def draw(sh):
    R, rc, rc2, rd, r1 = DK / 2, DC / 2, DC2 / 2, D / 2, D1 / 2
    e = HS / math.cos(math.radians(30))          # 六角穴の対角距離
    tp = HT + (e / 2) / math.tan(math.radians(59))   # 六角穴の底 (ドリル先 118°)
    Y0 = 38.0
    gap = 34.0
    left = -(S * DK + gap + S * L) / 2 - 10.0
    HX = left + S * R
    X0 = HX + S * R + gap
    xc = LK + LC                     # 段の座面
    xt = L - LT                      # ねじの始まり

    def P(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (頭部を左)
    prof = [(0, R - CK), (CK, R), (LK - CK, R), (LK, R - CK), (LK, rc), (LK + LC1, rc),
            (xc, rc2), (xc, rd), (L - CE, rd), (L, rd - CE)]
    for sg in (1, -1):
        for (xa, ya), (xb, yb) in zip(prof, prof[1:]):
            sh.line(*P(xa, sg * ya), *P(xb, sg * yb), 6)
        sh.line(*P(xt, sg * r1), *P(L - CE, sg * r1), 1)              # ねじの谷の径 (細線)
    for yy in (e / 2, e / 4, -e / 4, -e / 2):                         # 六角穴 (かくれ線)
        sh.line(*P(0, yy), *P(HT, yy), 1, 2)
        sh.line(*P(HT, yy), *P(tp, 0), 1, 2)
    sh.line(*P(0, -(R - CK)), *P(0, R - CK), 6)                       # 頭の端面
    sh.line(*P(L, -(rd - CE)), *P(L, rd - CE), 6)                     # ねじ先
    for x, r in ((CK, R), (LK - CK, R), (LK + LC1, rc), (L - CE, rd), (xt, rd)):
        sh.line(*P(x, -r), *P(x, r), 6)                                # 面取りの境・ねじの始まり
    sh.line(*P(-0.4, 0), *P(L + 0.4, 0), 1, 6)                        # 中心線

    # ---- 頭部側から見た図 (第三角法: 左側面図を左に置く)
    sh.circle(HX, Y0, S * R, 6)
    sh.circle(HX, Y0, S * (R - CK), 6)
    R6 = S * e / 2                                                     # 六角穴 (角を上下に置く)
    pts = [(HX + R6 * math.cos(math.radians(90 + 60 * i)), Y0 + R6 * math.sin(math.radians(90 + 60 * i)))
           for i in range(7)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, 6)
    sh.line(HX - S * R - 3, Y0, HX + S * R + 3, Y0, 1, 6)
    sh.line(HX, Y0 - S * R - 3, HX, Y0 + S * R + 3, 1, 6)

    # ---- 寸法 (正面図)
    top = Y0 + S * R + 8.0
    hdim(sh, P(0, 0)[0], P(LK, 0)[0], top, P(0, R - CK)[1], P(LK, R)[1], fmt(LK))
    hdim(sh, P(LK, 0)[0], P(xc, 0)[0], top, P(LK, R)[1], P(xc, rc2)[1], fmt(LC))
    hdim(sh, P(xc, 0)[0], P(L, 0)[0], top, P(xc, rc2)[1], P(L, rd - CE)[1], fmt(LS))
    bot = Y0 - S * R - 7.0
    hdim(sh, P(xt, 0)[0], P(L, 0)[0], bot, P(xt, -rd)[1], P(L, -(rd - CE))[1], fmt(LT))
    hdim(sh, P(0, 0)[0], P(HT, 0)[0], bot, P(0, -e / 2)[1], P(HT, -e / 2)[1], fmt(HT))
    hdim(sh, P(0, 0)[0], P(L, 0)[0], bot - 9.0, P(0, -(R - CK))[1], P(L, -(rd - CE))[1], fmt(L))
    vdim(sh, P(0, -R)[1], P(0, R)[1], X0 - 7.0, P(CK, -R)[0], P(CK, R)[0], f"φ{fmt(DK)}")
    leader(sh, *P(LK + LC1 / 2, rc), P(LK, 0)[0] + 9.0, Y0 + S * R + 1.5, f"φ{fmt(DC)}", size=3.5)
    leader(sh, *P(LK + LC1 + 0.15, -(rc - 0.15)), P(xc, 0)[0] + 3.0, Y0 - S * R + 1.0,
           f"C{fmt(rc - rc2)}", size=3.5)
    leader(sh, *P(xt + 1.2, rd), P(xt + 1.2, 0)[0] + 7.0, Y0 + S * rd + 9.0, f"M{fmt(D)}")
    leader(sh, *P(L - CE / 2, -(rd - CE / 2)), P(L, 0)[0] + 4.0, Y0 - S * rd - 6.0,
           f"C{fmt(CE)}", size=3.5)
    leader(sh, *P(CK / 2, R - CK / 2), X0 - 4.0, top + 6.0, f"両端 C{fmt(CK)}", size=3.5, side="L")

    # ---- 寸法 (頭部側から見た図)
    xs = S * HS / 2
    hdim(sh, HX - xs, HX + xs, Y0 + S * R + 8.0, Y0 + R6 / 2, Y0 + R6 / 2, fmt(HS))
    a = math.radians(150)
    leader(sh, HX + R6 * math.cos(a) * 0.9, Y0 + R6 * math.sin(a) * 0.9, HX - S * R + 2.0,
           Y0 + S * R + 4.0, "六角穴", sub=f"深さ{fmt(HT)}", size=3.5, side="L")
    leader(sh, HX + S * R * 0.7071, Y0 - S * R * 0.7071, HX + S * R - 2.0, Y0 - S * R - 7.0,
           f"φ{fmt(DK)}", size=3.5)


def main(out):
    sh = Sheet()
    load_template(sh)
    fill_title(sh, TITLE)
    draw(sh)
    path = os.path.join(out, FILE)
    render(sh, path, TITLE["品名"])
    print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
