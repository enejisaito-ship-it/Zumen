# -*- coding: utf-8 -*-
"""カムフォロワ XGT500-3-7-X692K の追加工図を、株式会社カネコの A4 図面書式で PDF に出力する。

元の資料:
- 得意先図面 XGT500-3-7-X692K (日本トムソン(株)製カムフォロア CF10-VB への追加工図。尺度 2:1)。
  キー溝 幅 4 (+0.05/0)・長さ 10 (+0.05/0)・深さ 2 (+0.2/0)・2×(R)、(φ26)、(φ10)、M10×1.25、C1、Max.25.2。
- 三基錬工 原田様のメール (管理番号 TEMP-6RA6CE): センタ穴は φ2 センタドリル 60° で径が φ2.8〜3 になるまで、
  ニゲ溝はねじ切りのチップで φ8.4 まで。
完成寸法は依頼のとおり 首下 12・ニゲ溝 幅 2・ねじ部 7 に変えた (元図は 首下 12 のうち 4 が円筒部、8 がねじ部)。
並びはスタッドの付け根の面から 円筒部 φ10 × 3、ニゲ溝 φ8.4 × 2、ねじ部 M10×1.25 × 7 (先端 C1 を含む) と解釈した。
センタ穴は、元図の頭部側から見た図の六角穴の中の円と、メールの「径 φ2.8〜3」から、頭部側の六角穴の底と解釈した。
外輪・頭部のつば・側板の形と六角穴の深さ 3 は元図から読み取った参考の形 (寸法は記入しない)。
13.2 (頭部の端面からスタッドの付け根の面まで) は Max.25.2 - 12 から決めた。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import (Sheet, arrow, hdim, leader, load_template, fill_title, render,  # noqa: E402
                    text_width, tol_text)
from make_knurl_screw import fmt  # noqa: E402
from make_polepiece import notes  # noqa: E402

# 支給品 CF10-VB (元図から。参考)
RD = 26.0       # 外輪の外径
RW = 12.0       # 外輪の幅
RC = 0.6        # 外輪の角の面取り (図の線用)
FD = 17.0       # 頭部のつばと側板の外径 (図の線用)
FT = 0.6        # 頭部のつばと側板の厚さ (図の線用)
BH = 13.2       # 頭部の端面からスタッドの付け根の面まで
HEX = 4.0       # 六角穴の二面幅 (参考)
HEXD = 3.0      # 六角穴の深さ (図の線用)
# 追加工 (完成寸法)
L = 12.0        # 首下
LS = 3.0        # 円筒部の長さ
LG = 2.0        # ニゲ溝の幅
LT = 7.0        # ねじ部の長さ (先端の面取りを含む)
DS = 10.0       # 円筒部の径
DG = 8.4        # ニゲ溝の径
D = 10.0        # ねじの呼び径
D1 = 8.647      # おねじの谷の径 (図の線用)
CE = 1.0        # ねじ先の面取り
KW, KL, KD = 4.0, 10.0, 2.0     # キー溝の幅・長さ・深さ
CD1, CD2 = 3.0, 2.0             # センタ穴の入口径 (2.8〜3 の大きい方で描く)・センタドリルの径
CP = 2.5                        # センタドリルの先の穴の長さ (図の線用)

TITLE = {"品番": "XGT500-3-7-X692K", "図番": "", "得意先": "", "品名": "カムフォロワ",
         "尺度": "3/1", "材質": ""}
FILE = "XGT500-3-7-X692K.pdf"
S = 3.0


def htol(sh, xc, y, main, upper, lower, size=4.5, tsize=3.0):
    """横書きの寸法数値に上下の許容差を添える。(xc, y) は数値と許容差を合わせた幅の中央下。"""
    wm = text_width(main, size, 0.5)
    wt = max(text_width(upper, tsize, 0.5), text_width(lower, tsize, 0.5))
    x0 = xc - (wm + 0.6 + wt) / 2
    sh.text(x0, y, main, size)
    sh.text(x0 + wm + 0.6, y + tsize + 0.6, upper, tsize)
    sh.text(x0 + wm + 0.6, y, lower, tsize)


def hdim_out(sh, x1, x2, y, f1, f2, label, upper=None, lower=None, size=4.5):
    """狭い寸法: 矢印を外側から当て、数値を左の外側に書く。"""
    hdim(sh, x1, x2, y, f1, f2, "", size, outside=True)
    if upper is None:
        w = text_width(label, size, 0.5)
        sh.text(x1 - 7.0 - w, y + 1.0, label, size)
    else:
        w = text_width(label, size, 0.5) + 0.6 + text_width(upper, 3.0, 0.5)
        htol(sh, x1 - 7.0 - w / 2, y + 1.0, label, upper, lower, size)


def front_view(sh, X0, Y0):
    def P(x, y):
        return X0 + S * x, Y0 + S * y

    rr, rf, rs, rg, rd, r1 = RD / 2, FD / 2, DS / 2, DG / 2, D / 2, D1 / 2
    x_ring0, x_ring1 = FT, FT + RW                  # 外輪の左右の面
    x_g0 = BH + LS                                  # ニゲ溝の始まり
    x_t0 = x_g0 + LG                                # ねじ部の始まり
    x_e = BH + L                                    # 先端
    for sg in (1, -1):
        # 頭部のつば
        sh.line(*P(0, sg * rf), *P(FT, sg * rf), 6)
        # 外輪 (角は面取りで略す)
        sh.line(*P(x_ring0, sg * rf), *P(x_ring0, sg * (rr - RC)), 6)
        sh.line(*P(x_ring0, sg * (rr - RC)), *P(x_ring0 + RC, sg * rr), 6)
        sh.line(*P(x_ring0 + RC, sg * rr), *P(x_ring1 - RC, sg * rr), 6)
        sh.line(*P(x_ring1 - RC, sg * rr), *P(x_ring1, sg * (rr - RC)), 6)
        sh.line(*P(x_ring1, sg * (rr - RC)), *P(x_ring1, sg * rf), 6)
        # 側板
        sh.line(*P(x_ring1, sg * rf), *P(BH, sg * rf), 6)
        sh.line(*P(BH, sg * rf), *P(BH, sg * rs), 6)
        # スタッド: 円筒部、ニゲ溝、ねじ部
        sh.line(*P(BH, sg * rs), *P(x_g0, sg * rs), 6)
        sh.line(*P(x_g0, sg * rg), *P(x_t0, sg * rg), 6)
        sh.line(*P(x_t0, sg * rd), *P(x_e - CE, sg * rd), 6)
        sh.line(*P(x_e - CE, sg * rd), *P(x_e, sg * (rd - CE)), 6)
        sh.line(*P(x_t0, sg * r1), *P(x_e - (r1 - (rd - CE)), sg * r1), 1)   # ねじの谷の径 (細線)
    sh.line(*P(0, -rf), *P(0, rf), 6)                                       # 頭部の端面
    sh.line(*P(x_ring0 + RC, -rr), *P(x_ring0 + RC, rr), 6)                 # 外輪の面取りの境
    sh.line(*P(x_ring1 - RC, -rr), *P(x_ring1 - RC, rr), 6)
    for x in (x_g0, x_t0, x_e - CE):
        sh.line(*P(x, -rd), *P(x, rd), 6)
    sh.line(*P(x_e, -(rd - CE)), *P(x_e, rd - CE), 6)                       # 先端面

    # 頭部側の加工 (かくれ線): キー溝、六角穴、センタ穴
    kh, hh = KL / 2, HEX / 2
    for sg in (1, -1):
        sh.line(*P(0, sg * kh), *P(KD, sg * kh), 1, 2)
        sh.line(*P(KD, sg * kh), *P(KD, sg * hh), 1, 2)
        sh.line(*P(KD, sg * hh), *P(HEXD, sg * hh), 1, 2)
        xc = HEXD + (CD1 - CD2) / 2 / math.tan(math.radians(30))           # 60° の円すいが φ2 になる位置
        sh.line(*P(HEXD, sg * CD1 / 2), *P(xc, sg * CD2 / 2), 1, 2)
        sh.line(*P(xc, sg * CD2 / 2), *P(xc + CP, sg * CD2 / 2), 1, 2)
        sh.line(*P(xc + CP, sg * CD2 / 2), *P(xc + CP + CD2 / 2 / math.tan(math.radians(59)), 0), 1, 2)
    sh.line(*P(HEXD, -hh), *P(HEXD, hh), 1, 2)
    sh.line(*P(-1.5, 0), *P(x_e + 1.5, 0), 1, 6)                             # 中心線

    # ---- 寸法 (下)
    yb = Y0 - S * rr
    y1, y2, y3 = yb - 6.0, yb - 13.0, yb - 20.0
    fy = Y0 - S * rs
    hdim(sh, P(BH, 0)[0], P(x_g0, 0)[0], y1, fy, fy, fmt(LS))
    hdim(sh, P(x_g0, 0)[0], P(x_t0, 0)[0], y1, Y0 - S * rg, fy, fmt(LG))
    hdim(sh, P(x_t0, 0)[0], P(x_e, 0)[0], y1, fy, Y0 - S * (rd - CE), fmt(LT))
    hdim(sh, P(BH, 0)[0], P(x_e, 0)[0], y2, fy, Y0 - S * (rd - CE), fmt(L))
    hdim(sh, P(0, 0)[0], P(x_e, 0)[0], y3, Y0 - S * rf, Y0 - S * (rd - CE), f"Max.{fmt(BH + L)}")
    # キー溝の深さ (かくれ線から)
    hdim_out(sh, P(0, 0)[0], P(KD, 0)[0], y1, Y0 - S * rf, Y0 - S * kh, fmt(KD), "+0.2", "0")

    # ---- 寸法・引出線 (上)
    yt = Y0 + S * rr
    # 円筒部の径 (元図と同じく円筒部の中に寸法線を置く)
    xv = P(BH + LS * 0.75, 0)[0]
    sh.line(xv, Y0 - S * rs, xv, Y0 + S * rs)
    arrow(sh, xv, Y0 - S * rs, 0, -1)
    arrow(sh, xv, Y0 + S * rs, 0, 1)
    sh.text(xv - 1.0, Y0, f"(φ{fmt(DS)})", 3.5, ang=90, align="C")
    leader(sh, *P((x_g0 + x_t0) / 2, rg), P(x_t0, 0)[0] + 9.0, Y0 + 30.0, f"ニゲ溝 φ{fmt(DG)}")
    leader(sh, *P(x_e - 3.0, rd), P(x_e, 0)[0] + 3.0, Y0 + S * rd + 5.0, f"M{fmt(D)}×1.25")
    leader(sh, *P(x_e - CE / 2, -(rd - CE / 2)), P(x_e, 0)[0] + 5.0, Y0 - S * rd - 5.0, f"C{fmt(CE)}")


def head_view(sh, HX, Y0):
    rr, rf = RD / 2, FD / 2
    sh.circle(HX, Y0, S * rr, 6)
    sh.circle(HX, Y0, S * (rr - RC), 6)
    sh.circle(HX, Y0, S * rf, 6)
    # キー溝 (幅 KW、長さ KL、両端は半円)
    hw, rc = S * KW / 2, S * (KL / 2 - KW / 2)
    sh.line(HX - hw, Y0 - rc, HX - hw, Y0 + rc, 6)
    sh.line(HX + hw, Y0 - rc, HX + hw, Y0 + rc, 6)
    sh.arc(HX, Y0 + rc, hw, 0, 180, 6)
    sh.arc(HX, Y0 - rc, hw, 180, 360, 6)
    # 六角穴 (二面幅 HEX。平らな辺を上下に置く) とセンタ穴
    R6 = S * HEX / 2 / math.cos(math.radians(30))
    pts = [(HX + R6 * math.cos(math.radians(60 * i)), Y0 + R6 * math.sin(math.radians(60 * i))) for i in range(7)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, 6)
    sh.circle(HX, Y0, S * CD1 / 2, 6)
    sh.circle(HX, Y0, S * CD2 / 2, 1)
    # 中心線
    sh.line(HX - S * rr - 3, Y0, HX + S * rr + 3, Y0, 1, 6)
    sh.line(HX, Y0 - S * rr - 3, HX, Y0 + S * rr + 3, 1, 6)
    for sg in (1, -1):
        sh.line(HX - hw - 3, Y0 + sg * rc, HX + hw + 3, Y0 + sg * rc, 1, 6)

    # キー溝の幅 (下)
    yb = Y0 - S * rr - 7.0
    hdim(sh, HX - hw, HX + hw, yb, Y0 - rc - hw, Y0 - rc - hw, "", outside=True)
    htol(sh, HX + hw + 9.0, yb + 1.0, fmt(KW), "+0.05", "0")
    # キー溝の長さ (右。キー溝と頭部のつばの間に寸法線を置く)
    xv = HX + S * (KW / 2 + 3.5)
    ky = S * KL / 2
    for sg in (1, -1):
        sh.line(HX + 1.0, Y0 + sg * ky, xv + 1.5, Y0 + sg * ky)
    sh.line(xv, Y0 - ky, xv, Y0 + ky)
    arrow(sh, xv, Y0 - ky, 0, -1)
    arrow(sh, xv, Y0 + ky, 0, 1)
    tol_text(sh, xv - 1.0, Y0 - 5.0, fmt(KL), "+0.05", "0")
    # 2×(R)
    a = math.radians(45)
    leader(sh, HX + hw * math.cos(a), Y0 + rc + hw * math.sin(a), HX + S * rr + 2.0, Y0 + 30.0, "2×(R)")
    # 外輪の外径 (参考)
    a = math.radians(225)
    leader(sh, HX + S * rr * math.cos(a), Y0 + S * rr * math.sin(a), HX - S * rr + 4.0, Y0 - S * rr - 6.0,
           f"(φ{fmt(RD)})", side="L")
    # センタ穴
    a = math.radians(135)
    leader(sh, HX + S * CD1 / 2 * math.cos(a), Y0 + S * CD1 / 2 * math.sin(a), HX - S * rr - 2.0,
           Y0 + 30.0, "センタ穴 60°", sub=f"φ2.8〜{fmt(CD1)}", side="L")


def main(out):
    sh = Sheet()
    load_template(sh)
    fill_title(sh, TITLE)
    Y0 = 48.0
    gap = 42.0
    left = -(S * RD + gap + S * (BH + L)) / 2 - 8.0
    HX = left + S * RD / 2
    X0 = HX + S * RD / 2 + gap
    head_view(sh, HX, Y0)
    front_view(sh, X0, Y0)
    notes(sh, [
        "1. 本図は日本トムソン(株)製カムフォロア CF10-VB (支給品) への追加工図である。",
        "   ( ) 内の寸法と、外輪・側板・六角穴の形は参考。",
        "2. センタ穴は六角穴の底に φ2 センタドリル (60°) で、入口の径が φ2.8〜3 になるまで加工する。",
        "3. ニゲ溝はねじ切りのチップで φ8.4 まで加工する。",
        "4. 無指示の加工寸法公差は JIS B 0405-m、無指示の角部は C0.1〜C0.3、隅部は R0.3 以下とする。",
        "5. 表面粗さはキー溝とねじ部の外径を Rz12.5、その他の加工面を Rz35 とする。",
    ], y0=-15.0, size=3.2)
    render(sh, os.path.join(out, FILE), TITLE["品名"])
    print("ok")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
