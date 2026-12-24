# -*- coding: utf-8 -*-
"""先端穴付き六角ボルト M33×105 の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

元の資料: FAX の手書き図 (2026/12/23 受信)。
- 二面幅 50、首下 105 (軸部 φ33 が 60、ねじ 30、先端 15)、先端 φ28、穴 φ7 (先端から 7)。
- 材質 10.9T、並目。付属品: ナット (M33)。
依頼の指定: 頭部高さは一般的な六角ボルトの高さ、ねじ部 M33、先端側径 φ28。
こちらで決めた値 (要確認):
- 頭部高さ 21 (ISO 4014 の M33 の呼び k)。対角 57.7 は参考寸法。頭の外側の角は 30° 面取り。
- ねじは M33×3.5 (並目)。ねじ端は φ28 まで C2.5、先端の角は C1。穴は貫通とした。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, arrow, hdim, leader, load_template, fill_title, render, vdim  # noqa: E402

THICK, THIN = 6, 1
K, W = 21.0, 50.0                 # 頭部の高さ、二面幅
RE = W / math.sqrt(3)             # 対角の半径
T30 = math.tan(math.radians(30))
D, P_ = 33.0, 3.5                 # ねじの呼び径、ピッチ
D3 = D - 1.22687 * P_             # おねじの谷の径
LS, LT, LE = 60.0, 30.0, 15.0     # 軸部、ねじ部、先端の長さ
L = LS + LT + LE                  # 首下長さ
DE = 28.0                         # 先端の径
DH, XH = 7.0, L - 7.0             # 穴の径と位置
CT, CE = 2.5, 1.0                 # ねじ端の面取り、先端の面取り
X0, Y0 = -30.0, 30.0              # 座面の中心の用紙上の位置
HX = -97.0                        # 頭部側から見た図の中心

TITLE = {"品番": "", "図番": "", "得意先": "", "品名": "先端穴付き六角ボルト M33×105",
         "尺度": "1/1", "材質": "10.9T"}
FILE = "先端穴付き六角ボルト_M33x105.pdf"


def P(x, y):
    return X0 + x, Y0 + y


def both(sh, pts, pen=THICK):
    for sg in (1, -1):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            sh.line(*P(x1, sg * y1), *P(x2, sg * y2), pen)


def face(sh, x, r):
    sh.line(*P(x, -r), *P(x, r), THICK)


def chamfer(r):
    """頭の 30° 面取りが、軸から r の位置で端面から引っ込む量。"""
    return (r - W / 2) * T30


def draw_head(sh):
    """対角を上下に向けた正面図 (3 面が見える向き)。面取りは外側の端だけ。"""
    a, h = chamfer(RE), W / 2
    both(sh, [(-K, h), (-K + a, RE), (0.0, RE)])
    both(sh, [(-K + a, RE / 2), (0.0, RE / 2)])
    face(sh, -K, h)
    face(sh, 0.0, RE)
    us = [-RE / 2 + RE * i / 24 for i in range(25)]
    faces = [[(u, chamfer(math.hypot(h, u))) for u in us]]
    side = [(h * math.sin(math.radians(60)) + u / 2, chamfer(math.hypot(h, u))) for u in us]
    faces += [side, [(-y, c) for y, c in side]]
    for pts in faces:
        for (y1, c1), (y2, c2) in zip(pts, pts[1:]):
            sh.line(*P(-K + c1, y1), *P(-K + c2, y2), THICK)


def draw_front(sh):
    R, r3, re, rh = D / 2, D3 / 2, DE / 2, DH / 2
    xt = LS + LT                                   # ねじ部の終わり
    draw_head(sh)
    both(sh, [(0.0, R), (xt - CT, R), (xt, R - CT)])
    both(sh, [(xt, re), (L - CE, re), (L, re - CE)])
    both(sh, [(LS, r3), (xt - CT + (R - r3), r3)], THIN)      # ねじの谷の径
    face(sh, LS, R)                                # 軸部とねじ部の境
    face(sh, xt - CT, R)
    face(sh, xt, max(R - CT, re))
    face(sh, L - CE, re)
    face(sh, L, re - CE)
    sh.circle(*P(XH, 0), rh, THICK)
    sh.line(*P(XH, -rh - 2.5), *P(XH, rh + 2.5), THIN, 6)
    sh.line(*P(-K - 3, 0), *P(L + 3, 0), THIN, 6)


def draw_end(sh):
    pts = [(HX + RE * math.cos(math.radians(a)), Y0 + RE * math.sin(math.radians(a)))
           for a in range(30, 391, 60)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, THICK)
    sh.circle(HX, Y0, W / 2, THICK)
    sh.line(HX - W / 2 - 3, Y0, HX + W / 2 + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - RE - 3, HX, Y0 + RE + 3, THIN, 6)
    hdim(sh, HX - W / 2, HX + W / 2, Y0 + RE + 9.0, Y0 + RE / 2, Y0 + RE / 2, f"{W:g}")
    vdim(sh, Y0 - RE, Y0 + RE, HX - W / 2 - 8.0, HX - 1.0, HX - 1.0, f"({2 * RE:.1f})")


def dims(sh):
    R, re, rh = D / 2, DE / 2, DH / 2
    top = Y0 + RE + 10.0
    hdim(sh, P(-K, 0)[0], P(0, 0)[0], top, P(-K, W / 2)[1], P(0, RE)[1], f"{K:g}")
    hdim(sh, P(0, 0)[0], P(L, 0)[0], top, P(0, RE)[1], P(L, re - CE)[1], f"{L:g}")

    y1 = Y0 - 22.0
    hdim(sh, P(XH, 0)[0], P(L, 0)[0], y1, P(XH, -rh - 2.5)[1], P(L, -(re - CE))[1], f"{L - XH:g}")
    y2 = Y0 - RE - 9.0
    hdim(sh, P(0, 0)[0], P(LS, 0)[0], y2, P(0, -RE)[1], P(LS, -R)[1], f"{LS:g}")
    hdim(sh, P(LS, 0)[0], P(LS + LT, 0)[0], y2, P(LS, -R)[1], P(LS + LT, -re)[1], f"{LT:g}")
    hdim(sh, P(LS + LT, 0)[0], P(L, 0)[0], y2, P(LS + LT, -re)[1], P(L, -(re - CE))[1], f"{LE:g}")

    # 軸部の径 (外形の中に書く。文字は中心線を避けて上側)
    x = P(32.0, 0)[0]
    sh.line(x, Y0 - R, x, Y0 + R)
    arrow(sh, x, Y0 - R, 0, -1)
    arrow(sh, x, Y0 + R, 0, 1)
    sh.text(x - 1.0, Y0 + 7.5, f"φ{D:g}", 4.5, ang=90, align="C")
    vdim(sh, Y0 - re, Y0 + re, P(L, 0)[0] + 9.0, P(L - CE, 0)[0], P(L - CE, 0)[0], f"φ{DE:g}")

    leader(sh, *P(72.0, R), P(54.0, 0)[0], Y0 + 25.0, f"M{D:g}×{P_:g}", size=4.5, side="L")
    a = math.radians(105)
    leader(sh, *P(XH + rh * math.cos(a), rh * math.sin(a)), P(91.0, 0)[0], Y0 + 25.0,
           f"φ{DH:g} 貫通", size=4.5, side="L")
    leader(sh, *P(LS + LT - CT / 2, -(R - CT / 2)), P(83.0, 0)[0], Y0 - 26.0, f"C{CT:g}",
           size=3.5, side="L")
    leader(sh, *P(L - CE / 2, re - CE / 2), P(L, 0)[0] + 6.0, Y0 + 22.0, f"C{CE:g}", size=3.5)


def draw_notes(sh):
    sh.text(-130.0, -22.0, "注記", 4.0)
    for i, s in enumerate([f"1. ねじはメートル並目ねじ M{D:g}×{P_:g}。",
                           f"2. 付属品: ナット (M{D:g} 並目)。",
                           "3. 指示なき公差は JIS B 0405-m とする。",
                           "4. ( ) は参考寸法。"]):
        sh.text(-126.0, -29.0 - 5.5 * i, s, 3.5)


def main(out):
    sh = Sheet()
    load_template(sh)
    fill_title(sh, TITLE)
    draw_front(sh)
    draw_end(sh)
    dims(sh)
    draw_notes(sh)
    path = os.path.join(out, FILE)
    render(sh, path, TITLE["品名"])
    print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
