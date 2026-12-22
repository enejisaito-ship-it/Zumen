# -*- coding: utf-8 -*-
"""ストリッパボルト NTS-001 (M3×5-φ4.5×10) の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

元の資料: 得意先の購入品図面 (ミスミ 外ネジ式ストリッパボルト SMSBF4.5-L10-F5 のカタログ図)。
依頼の指示: 材質は SUS303。ミスミの規格表 (型式・材質・寸法の表) は記入しない。
品番 NTS-001、品名 ストリッパボルトM3×5-Φ4.5×10。

カタログの寸法表から読んだ値 (De9 = 4.5 の行): A 7、B 2.5、C 1.6、E 3、T 5。
L 10 (フリー指定タイプの公差 ±0.05)、F 5、ねじ M3×0.5 (図面への手書き「M3-0.5P」)。
段部の径 φ4.5。許容差は指示で 1/100 の桁まで (-0.02/-0.05、カタログの e9)。はめあい記号 e9 は指示で記入しない。
表面粗さ (Ra) は指示で記入しない。
段の端面 (φ7 と φ4.5、φ4.5 とねじの逃げ) は、端面全体を 1 本の縦線で引く。
ねじの始まりは、カタログ図と同じく、ねじの逃げから 45° の面取りで山の径に上がる形にし、面取りの両端に縦線を引く。
首下の逃げ (詳細 A): カタログの詳細図の形をなぞり、幅 2.5 以下、T (φ5) 以下を記入した。
寸法の無い形 (頭部の面取り、ねじの逃げ、ねじ先の面取り、詳細 A の溝の大きさ) は図の形だけ。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import (Sheet, arrow, hdim, leader, load_template, fill_title, render,  # noqa: E402
                    text_width, tol_text)
from make_txst import notes  # noqa: E402

THICK, THIN = 6, 1
A = 7.0         # 頭部の径
E = 3.0         # 頭部の高さ
B = 2.5         # 六角穴の二面幅
C = 1.6         # 六角穴の深さ
DS = 4.5        # 段部の径
DS_TOL = ("-0.02", "-0.05")
L = 10.0        # 段部の長さ (±0.05)
F = 5.0         # ねじ部の長さ
D = 3.0         # ねじの呼び径
P_ = 0.5        # ピッチ
T = 5.0         # 首下の逃げの最大径 (カタログの T)
W = 2.5         # 首下の逃げの最大幅
# 寸法の無い形 (図の線用)
CH = 0.3        # 頭部上面の面取り
DN, LN = 2.3, 0.5   # ねじの逃げの径と長さ
CE = 0.3        # ねじ先の面取り
D1 = 2.46       # ねじの谷の径
S = 5.0         # 尺度 5/1
M = 20.0        # 詳細 A の尺度 20/1
TITLE = {"品番": "NTS-001", "図番": "", "得意先": "", "品名": "ストリッパボルトM3×5-Φ4.5×10",
         "尺度": "5/1", "材質": "SUS303"}
FILE = "NTS-001.pdf"


def fmt(v):
    return f"{v:g}"


def clip(cx, cy, rc, x1, y1, x2, y2):
    """線分を円 (中心 cx, cy、半径 rc) の内側だけに切る。円の外なら None。"""
    dx, dy = x2 - x1, y2 - y1
    fx, fy = x1 - cx, y1 - cy
    a = dx * dx + dy * dy
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - rc * rc
    disc = b * b - 4 * a * c
    if disc <= 0:
        return None
    s = math.sqrt(disc)
    t0, t1 = max(0.0, (-b - s) / (2 * a)), min(1.0, (-b + s) / (2 * a))
    if t0 >= t1:
        return None
    return x1 + dx * t0, y1 + dy * t0, x1 + dx * t1, y1 + dy * t1


def draw(sh):
    rA, rs, rd, r1, rn = A / 2, DS / 2, D / 2, D1 / 2, DN / 2
    xs, xt = E, E + L                     # 段部の始まり、段部の端面
    xn = xt + LN                          # ねじの始まり (面取りの始まり)
    xc = xn + (rd - rn)                   # ねじの始まりの面取り (45°) の終わり
    xe = xt + F                           # ねじ先
    e = B / math.cos(math.radians(30))    # 六角穴の対角距離
    tp = C + (e / 2) / math.tan(math.radians(59))   # 六角穴の底 (ドリル先 118°)
    Y0 = 44.0
    gap = 30.0
    left = -(S * A + gap + S * xe) / 2 - 8.0
    HX = left + S * rA
    X0 = HX + S * rA + gap

    def P(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (頭部を左)
    prof = [(0, rA - CH), (CH, rA), (E, rA), (E, rs), (xt, rs), (xt, rn), (xn, rn), (xc, rd),
            (xe - CE, rd), (xe, rd - CE)]
    for sg in (1, -1):
        for (xa, ya), (xb, yb) in zip(prof, prof[1:]):
            sh.line(*P(xa, sg * ya), *P(xb, sg * yb), THICK)
        sh.line(*P(xc, sg * r1), *P(xe - CE, sg * r1), THIN)        # ねじの谷の径 (細線)
    sh.line(*P(xs, -rA), *P(xs, rA), THICK)                         # 頭部の座面 (φ7 と φ4.5 の段)
    sh.line(*P(xt, -rs), *P(xt, rs), THICK)                         # 段部の端面 (φ4.5 とねじの逃げの段)
    sh.line(*P(xn, -rn), *P(xn, rn), THICK)                         # ねじの逃げと面取りの境
    sh.line(*P(xc, -rd), *P(xc, rd), THICK)                         # 面取りとねじ山の境
    sh.line(*P(0, -(rA - CH)), *P(0, rA - CH), THICK)               # 頭部上面
    sh.line(*P(CH, -rA), *P(CH, rA), THICK)                         # 面取りの境
    sh.line(*P(xe, -(rd - CE)), *P(xe, rd - CE), THICK)             # ねじ先
    sh.line(*P(xe - CE, -rd), *P(xe - CE, rd), THICK)
    for yy in (e / 2, e / 4, -e / 4, -e / 2):                       # 六角穴 (かくれ線)
        sh.line(*P(0, yy), *P(C, yy), THIN, 2)
        sh.line(*P(C, yy), *P(tp, 0), THIN, 2)
    sh.line(*P(-0.6, 0), *P(xe + 0.6, 0), THIN, 6)                  # 中心線
    # 詳細 A の範囲
    ax, ay = P(E, -rs)
    sh.circle(ax, ay, 4.0, THIN)
    leader(sh, ax + 2.8, ay - 2.8, ax + 7.0, ay - 8.5, "A", size=4.0, side="R")

    # ---- 頭部側から見た図 (第三角法: 左側面図を左に置く)
    sh.circle(HX, Y0, S * rA, THICK)
    sh.circle(HX, Y0, S * (rA - CH), THICK)
    R6 = S * e / 2
    pts = [(HX + R6 * math.cos(math.radians(90 + 60 * i)), Y0 + R6 * math.sin(math.radians(90 + 60 * i)))
           for i in range(7)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, THICK)
    sh.line(HX - S * rA - 3, Y0, HX + S * rA + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - S * rA - 3, HX, Y0 + S * rA + 3, THIN, 6)

    # ---- 寸法 (正面図)
    top = Y0 + S * rA + 8.0
    hdim(sh, P(0, 0)[0], P(E, 0)[0], top, P(0, rA - CH)[1], P(E, rA)[1], fmt(E))
    hdim(sh, P(xs, 0)[0], P(xt, 0)[0], top, P(xs, rA)[1], P(xt, rs)[1], f"{fmt(L)}±0.05")
    hdim(sh, P(xt, 0)[0], P(xe, 0)[0], top, P(xt, rs)[1], P(xe, rd - CE)[1], fmt(F))
    bot = Y0 - S * rA - 8.0
    hdim(sh, P(0, 0)[0], P(xe, 0)[0], bot, P(0, -(rA - CH))[1], P(xe, -(rd - CE))[1], f"({fmt(xe)})")
    xv = P(xe, 0)[0] + 12.0                                         # 段部の径 (ねじ先の右に出す)
    for sg in (1, -1):
        sh.line(P(xt, 0)[0] + 1.0, P(0, sg * rs)[1], xv + 1.5, P(0, sg * rs)[1], THIN)
    sh.line(xv, P(0, -rs)[1], xv, P(0, rs)[1], THIN)
    arrow(sh, xv, P(0, -rs)[1], 0, -1)
    arrow(sh, xv, P(0, rs)[1], 0, 1)
    main = f"φ{fmt(DS)}"                        # 数値と許容差は寸法補助線の間に収め、線と重ねない
    wt = text_width(main, 4.5, 0.5) + 0.8 + max(text_width(t, 3.0, 0.5) for t in DS_TOL)
    assert wt < S * DS - 0.5, wt
    tol_text(sh, xv - 1.0, Y0 - wt / 2, main, *DS_TOL)
    leader(sh, *P(xn + 2.5, rd), P(xn, 0)[0] + 2.0, Y0 + S * rA - 3.0, f"M{fmt(D)}×{fmt(P_)}")

    # ---- 寸法 (頭部側から見た図)
    xs6 = S * B / 2
    hdim(sh, HX - xs6, HX + xs6, Y0 + S * rA + 8.0, Y0 + R6 / 2, Y0 + R6 / 2, fmt(B))
    a = math.radians(150)
    leader(sh, HX + R6 * math.cos(a) * 0.9, Y0 + R6 * math.sin(a) * 0.9, HX - S * rA + 1.0,
           Y0 + S * rA + 4.0, "六角穴", sub=f"深さ{fmt(C)}", size=3.5, side="L")
    hdim(sh, HX - S * rA, HX + S * rA, Y0 - S * rA - 8.0, Y0, Y0, f"φ{fmt(A)}")

    # ---- 詳細 A (首下の逃げ。カタログの詳細図の形。段部の下側を描く)
    cx, cy, rc = 2.0, -17.0, 22.0
    u0, v0 = 0.5, -2.75

    def Q(u, v):
        return cx + M * (u - u0), cy + M * (v - v0)

    def cl(u1, v1, u2, v2, pen=THICK, style=1):
        seg = clip(cx, cy, rc, *Q(u1, v1), *Q(u2, v2))
        if seg:
            sh.line(*seg, pen, style)

    sh.circle(cx, cy, rc, THIN)
    vb = -rs - 0.04                                                 # 座面と溝の境 (形だけ)
    vg = -rs + 0.15                                                 # 溝の底 (形だけ)
    ug1, ug2 = 0.5, 1.0                                             # 溝の底、溝の終わり (形だけ)
    cl(-2.0, -rA, 0, -rA)                                           # 頭部の外周 (φ7)
    cl(0, -rA, 0, 0.0)                                              # 頭部の座面 (端面全体を 1 本で引く)
    groove = [(ug1 - ug1 * math.cos(math.radians(90 * i / 10)),
               vb + (vg - vb) * math.sin(math.radians(90 * i / 10))) for i in range(11)]
    groove += [(ug2, -rs)]
    for (ua, va), (ub, vb2) in zip(groove, groove[1:]):
        cl(ua, va, ub, vb2)
    cl(ug2, -rs, 3.0, -rs)                                          # 段部の外周
    cl(ug1, vg, ug1, 0.0)                                           # 溝の境 (外から見た線)
    cl(ug2, -rs, ug2, 0.0)
    # T: 首下の逃げの最大径 (円の外まで線を出し、上から矢印を当てる)
    yT = Q(0, -T / 2)[1]
    x0T = Q(0.35, 0)[0]
    xT = cx + rc + 6.0
    sh.line(x0T, yT, xT + 2.0, yT, THIN)
    sh.line(xT, yT, xT, yT + 22.0, THIN)
    arrow(sh, xT, yT, 0, -1)
    sh.text(xT - 1.0, yT + 12.0, f"φ{fmt(T)}以下", 4.0, ang=90, align="C")
    # 幅 2.5 以下
    yb = cy - rc - 5.0
    x1, x2 = Q(0, 0)[0], Q(ug2, 0)[0]
    sh.line(x1, cy - math.sqrt(rc ** 2 - (x1 - cx) ** 2), x1, yb - 1.5, THIN)
    sh.line(x2, cy - math.sqrt(rc ** 2 - (x2 - cx) ** 2), x2, yb - 1.5, THIN)
    sh.line(x1 - 16.0, yb, x2 + 6.0, yb, THIN)
    arrow(sh, x1, yb, 1, 0)
    arrow(sh, x2, yb, -1, 0)
    sh.text(x1 - 1.5, yb + 1.0, f"{fmt(W)}以下", 4.0, align="R")
    sh.text(cx, cy + rc + 3.0, f"詳細 A ({fmt(M)}/1)", 4.0, align="C")

    # ---- 注記
    notes(sh, [
        "1. 普通公差は JIS B 0405-m とする。",
        "2. 首下の逃げの形は詳細 A の範囲内で任意。",
    ], y0=-8.0)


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
