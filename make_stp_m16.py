# -*- coding: utf-8 -*-
"""3D データ (STP) の M1.6 十字溝付きねじを、株式会社カネコの A4 図面書式で 2D の図面にする。

元の資料: 依頼者から受け取った STP ファイル (製品名 M1_6_FAI4_6、Creo Parametric で出力、単位 mm)。
寸法はすべて STP の面・稜線の座標から読み取った値。公差、材質、表面処理の指定はデータに無い。

読み取った形 (STP の座標 x = 軸方向。頭の端面が x = -0.5、ねじ先が x = 6.3):
- 頭部: φ4.6 × 3.0。両端の角は C0.1 (φ4.4 と φ4.6 の円の位置から)。
- 段: φ2.6 × 0.5 の円筒のあと 45° で φ2.0 まで細くなる (C0.3 にあたる)。段の長さは合わせて 0.8。
- 軸: φ1.6 × 3.0、先端は C0.1。ねじの表示 (コスメティックねじ) は谷の径 φ1.25、
  長さ 2.9 (段の座面から 0.1 離れた所からねじ先まで)。
- 頭部の端面の十字溝: 溝幅 0.25、端面での長さ 1.5。溝の端の壁は斜めで、深さ 0.75 で中心から 0.375 の位置。
  底は中心に向かって深くなり、中心の深さ 0.875。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, hdim, leader, load_template, fill_title, render, vdim  # noqa: E402
from make_knurl_screw import fmt  # noqa: E402
from make_polepiece import notes  # noqa: E402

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
XW = 0.25       # 十字溝の幅
XL = 1.5        # 十字溝の端面での長さ
XD = 0.75       # 十字溝の端の深さ (中心から 0.375 の位置)
XR = 0.375      # 十字溝の端の壁が底と交わる位置 (中心から)
XD0 = 0.875     # 十字溝の中心の深さ
S = 10.0        # 尺度 10/1
TITLE = {"品番": "", "図番": "", "得意先": "", "品名": "十字溝付きねじ M1.6 頭部φ4.6",
         "尺度": "10/1", "材質": "S45C"}
FILE = "十字溝付きねじ_M1.6_頭部φ4.6.pdf"


def draw(sh):
    R, rc, rc2, rd, r1 = DK / 2, DC / 2, DC2 / 2, D / 2, D1 / 2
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
        # 十字溝 (かくれ線): 縦の溝の端の壁と底、横の溝の側面
        sh.line(*P(0, sg * XL / 2), *P(XD, sg * XR), 1, 2)
        sh.line(*P(XD, sg * XR), *P(XD0, 0), 1, 2)
        sh.line(*P(0, sg * XW / 2), *P(XD0 - XW / 2 / 3, sg * XW / 2), 1, 2)
    sh.line(*P(0, -(R - CK)), *P(0, R - CK), 6)                       # 頭の端面
    sh.line(*P(L, -(rd - CE)), *P(L, rd - CE), 6)                     # ねじ先
    for x, r in ((CK, R), (LK - CK, R), (LK + LC1, rc), (L - CE, rd), (xt, rd)):
        sh.line(*P(x, -r), *P(x, r), 6)                                # 面取りの境・ねじの始まり
    sh.line(*P(-0.4, 0), *P(L + 0.4, 0), 1, 6)                        # 中心線

    # ---- 頭部側から見た図 (第三角法: 左側面図を左に置く)
    sh.circle(HX, Y0, S * R, 6)
    sh.circle(HX, Y0, S * (R - CK), 6)
    w, l, r = S * XW / 2, S * XL / 2, S * XR
    cross = [(w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l),
             (w, -l), (w, -w), (l, -w), (l, w)]
    for (xa, ya), (xb, yb) in zip(cross, cross[1:] + cross[:1]):
        sh.line(HX + xa, Y0 + ya, HX + xb, Y0 + yb, 6)
    for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):                 # 溝の端の壁と底の境
        if sx:
            sh.line(HX + sx * r, Y0 - w, HX + sx * r, Y0 + w, 1)
        else:
            sh.line(HX - w, Y0 + sy * r, HX + w, Y0 + sy * r, 1)
    for sx in (1, -1):                                                 # 底の面どうしの境 (谷)
        for sy in (1, -1):
            sh.line(HX, Y0, HX + sx * w, Y0 + sy * w, 1)
    sh.line(HX - S * R - 3, Y0, HX + S * R + 3, Y0, 1, 6)
    sh.line(HX, Y0 - S * R - 3, HX, Y0 + S * R + 3, 1, 6)

    # ---- 寸法 (正面図)
    top = Y0 + S * R + 8.0
    hdim(sh, P(0, 0)[0], P(LK, 0)[0], top, P(0, R - CK)[1], P(LK, R)[1], fmt(LK))
    hdim(sh, P(LK, 0)[0], P(xc, 0)[0], top, P(LK, R)[1], P(xc, rc2)[1], fmt(LC))
    hdim(sh, P(xc, 0)[0], P(L, 0)[0], top, P(xc, rc2)[1], P(L, rd - CE)[1], fmt(LS))
    bot = Y0 - S * R - 7.0
    hdim(sh, P(xt, 0)[0], P(L, 0)[0], bot, P(xt, -rd)[1], P(L, -(rd - CE))[1], fmt(LT))
    hdim(sh, P(0, 0)[0], P(XD, 0)[0], bot, P(0, -XL / 2)[1], P(XD, -XR)[1], "", outside=True)
    sh.text(P(XD, 0)[0] + 7.0, bot + 1.0, fmt(XD), 4.5)                # 幅が狭いので数値は右に出す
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
    ht = Y0 + S * R + 8.0
    hdim(sh, HX - w, HX + w, ht, Y0 + l, Y0 + l, fmt(XW), size=4.0, outside=True)
    vdim(sh, Y0 - l, Y0 + l, HX - S * R - 6.0, HX - w, HX - w, fmt(XL), size=4.0)
    leader(sh, HX + S * R * 0.7071, Y0 - S * R * 0.7071, HX + S * R - 2.0, Y0 - S * R - 7.0,
           f"φ{fmt(DK)}", size=3.5)

    # ---- 注記
    notes(sh, [
        "1. 寸法は 3D データ (STP) から読み取った値。公差の指定はデータに無い。",
        f"2. 十字溝: 幅 {fmt(XW)}、端面での長さ {fmt(XL)}。溝の端は斜めで、深さ {fmt(XD)} で",
        f"   中心から {fmt(XR)} の位置まで細くなる。底は中心で深さ {fmt(XD0)}。",
        f"3. ねじ部 M{fmt(D)} (並目) は 3D データのねじ表示 (谷の径 φ{fmt(D1)}) による。",
    ], y0=-6.0)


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
