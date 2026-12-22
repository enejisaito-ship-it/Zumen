# -*- coding: utf-8 -*-
"""ポールピースねじ #5-40 UNC×4.9 (支給ねじの先端を切断する追加工) の図面を、
株式会社カネコの A4 図面書式で PDF に出力する。

元の資料: お問合せメール (TEMP-BEXSNU) と、支給ねじの投影画像。
- 発注の内容: 全長 8.0 (首下 4.9)、公差 ±0.3 以内。支給ねじの先端側を切断し、軽くバリ取りする。
  再めっきはしない。頭部に打痕・めっき剥がれがないこと。ナットがはまること。
- 投影画像の寸法: 頭部 3.102、首下 19.046 (切断前)。
- 材質は SWCH10R 相当 (支給品)、表面処理はニッケルめっき または 金めっき。
こちらで決めた値 (要確認):
- 公差 ±0.3 は首下 4.9 に付け、全長 8 は参考寸法にした。
- 頭部の外径 5.1 は投影画像を画素で測った値 (参考寸法)。
- 頭部の上面の丸み (R6.5)、角の丸み (R0.6)、座面側の面取り (C0.2) は画像に合わせた形だけの値。
- すりわりの幅 0.8 と深さ 1.0 は投影画像からは分からないので仮の形とし、寸法は入れない。
- 先端の面取りの大きさ (C0.3 で作図) は指定せず「軽く面取り」とする。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, hdim, leader, load_template, fill_title, render, vdim  # noqa: E402
from make_polepiece import D, D1, THICK, THIN, center_lines, fmt, notes, pl  # noqa: E402

DK = 5.1        # 頭部の外径 (投影画像の実測)
KH = 3.1        # 頭部の高さ (投影画像の寸法)
LN = 4.9        # 首下長さ (切断後)
TOL = 0.3
RC = 6.5        # 頭部上面の丸み
RR = 0.6        # 上面と外周の間の丸み
CH = 0.2        # 座面側の角
N, T = 0.8, 1.0  # すりわり (形だけ)
CT = 0.3        # 先端の面取り (形だけ)
S = 10.0        # 尺度 10/1

TITLE = {"品番": "", "図番": "", "得意先": "", "品名": f"ポールピースねじ #5-40 UNC×{fmt(LN)}",
         "尺度": "10/1", "材質": "SWCH10R相当(支給品)", "表面処理": "ニッケルめっき または 金めっき"}
FILE = f"ポールピースねじ_No5-40UNCx{fmt(LN)}.pdf"


def crown_x(y):
    """頭部上面の丸みの、軸方向の位置 (頂点が 0)。"""
    return RC - math.sqrt(RC * RC - y * y)


def head_outline():
    """頭部の上半分の外形。すりわりの縁から外周を通り座面の角まで。"""
    R, hn = DK / 2, N / 2
    cx = RC - math.sqrt((RC - RR) ** 2 - (R - RR) ** 2)      # 角の丸みの中心 (軸方向)
    ux, uy = (cx - RC) / (RC - RR), (R - RR) / (RC - RR)
    ty = RC * uy                                             # 上面の丸みとの接点の高さ
    pts = [(crown_x(hn + (ty - hn) * i / 30), hn + (ty - hn) * i / 30) for i in range(31)]
    a0 = math.atan2(uy, ux)
    for i in range(1, 16):
        a = a0 + (math.pi / 2 - a0) * i / 15
        pts.append((cx + RR * math.cos(a), R - RR + RR * math.sin(a)))
    pts += [(KH - CH, R), (KH, R - CH)]
    return pts


def draw(sh):
    R, r, r1, hn = DK / 2, D / 2, D1 / 2, N / 2
    L = KH + LN
    Y0 = 42.0
    gap = 34.0
    left = -(S * DK + gap + S * L) / 2 - 5.0
    HX = left + S * R
    X0 = HX + S * R + gap

    def P(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (すりわりは紙面に垂直)
    for sg in (1, -1):
        pl(sh, P, head_outline(), sg)
        pl(sh, P, [(crown_x(hn), hn), (T, hn)], sg)              # すりわりの側面
        pl(sh, P, [(KH, r), (L - CT, r), (L, r - CT)], sg)       # ねじの外径と先端の面取り
        pl(sh, P, [(KH, r1), (L, r1)], sg, THIN)                 # ねじの谷の径 (細線)
    pl(sh, P, [(T, -hn), (T, hn)])                               # すりわりの底
    pl(sh, P, [(KH - CH, -R), (KH - CH, R)])                     # 座面側の角の境
    pl(sh, P, [(KH, -(R - CH)), (KH, R - CH)])                   # 座面 (頭部とねじの段)
    pl(sh, P, [(L - CT, -r), (L - CT, r)])                       # 先端の面取りの境
    pl(sh, P, [(L, -(r - CT)), (L, r - CT)])                     # 切断面
    sh.line(*P(-0.3, 0), *P(L + 0.3, 0), THIN, 6)

    # ---- 頭部側から見た図 (すりわりは横向き)
    sh.circle(HX, Y0, S * R, THICK)
    xe = math.sqrt(R * R - hn * hn)
    for sg in (1, -1):
        sh.line(HX - S * xe, Y0 + sg * S * hn, HX + S * xe, Y0 + sg * S * hn, THICK)
    center_lines(sh, HX, Y0, S * R)

    # ---- 寸法
    top = Y0 + S * R + 8.0
    hdim(sh, P(0, 0)[0], P(KH, 0)[0], top, P(0, hn)[1], P(KH, R - CH)[1], f"({fmt(KH)})")
    bottom = Y0 - S * R - 8.0
    tip = P(L, -(r - CT))[1]
    hdim(sh, P(KH, 0)[0], P(L, 0)[0], bottom, P(KH, -(R - CH))[1], tip, f"{fmt(LN)}±{fmt(TOL)}")
    hdim(sh, P(0, 0)[0], P(L, 0)[0], bottom - 11.0, P(0, -hn)[1], tip, f"({fmt(L)})")
    vdim(sh, Y0 - S * R, Y0 + S * R, HX - S * R - 8.0, HX - 1.0, HX - 1.0, f"(φ{fmt(DK)})")
    leader(sh, *P(KH + 2.4, r), P(KH + 2.4, 0)[0] + 9.0, Y0 + S * r + 11.0, "#5-40 UNC")
    leader(sh, *P(L - CT / 2, -(r - CT / 2)), P(L, 0)[0] + 7.0, Y0 - S * r - 9.0,
           "切断面は軽く面取り", size=3.5)

    notes(sh, [
        f"1. 支給ねじ (#5-40 UNC) の先端側を切断し、首下 {fmt(LN)}±{fmt(TOL)} にする。",
        "2. 頭部は加工しない。( ) は参考寸法。",
        "3. 切断部は、ねじ山が潰れない程度に軽くバリ取りする。",
        "4. 切断面の再めっきはしない。",
        "5. 頭部 (すりわり・上面) に打痕、めっき剥がれがないこと。",
        "6. 加工後、#5-40 UNC のナットがはまること。",
        "7. ニッケルめっき品と金めっき品は混ぜないこと。",
    ], y0=-4.0)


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
