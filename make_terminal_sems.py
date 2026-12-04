# -*- coding: utf-8 -*-
"""端子ねじ (+-) ナベ SH形 M2.5×5 の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

SH形 = スパック (ばね座金) + 正方形角座 (対辺線押さえ) 組込み。

元の資料:
- ホームページからの問い合わせメール (管理番号 TEMP-5N4UM2): プラマイなべ小ねじ M2.5、ばね座金と端子用角座金
  (十字の溝があり四隅が垂れているもの、5.5 角以下) を組み込む。突き出し 3.0〜3.5 程度、
  頭 + ばね座金 + 角座金の合計高さ 4 程度以下。ニッケルめっき鋼 (銅下 1〜3μm、ニッケル 2〜5μm)。
- カネコの規格図「端子ねじ (+-) ナベ SH形」(見本。M3〜M6 の表。M2.5 の行はない): 図の形と寸法記号 (D, a, b, t, H,
  dk, k, m, n, t1, L, 4-0.5R) を使う。
M2.5 の値 (検索結果の要約から。規格票・ページは開いていない。要確認):
- JIS B 1111 附属書 なべ M2.5: P 0.45、十字穴 No.1、dk 4.5 (0/-0.4)、k 1.7 (±0.1)、m 2.6 (参考)。
- JIS B 1251 ばね座金 一般用 (2 号) 呼び 2.5: d 2.6、b 1.0、t 0.6、D 最大 5.2。
- 角座 H2.5-0 (端子ねじ用角座の規格表): D 4.8 (0/-0.2)、t 0.8、H 1.1 (+0.2/0)、a 1.4、b 1.2。
決めた値: すりわり n 0.6、t1 0.9 (JIS に (+-) のすりわりの値がないため、見本の M3 の比から決めた参考値)。
  首下 L 5 (ばね座金を密着させたとき、突き出し 5 - 0.6 - 1.1 = 3.3、全体の高さ 1.7 + 0.6 + 1.1 = 3.4)。
  ばね座金の外径は組込み用として 4.6 で描いた。線押さえの曲げ量と十字の溝の出っ張りは H - t = 0.3 とした。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import (Sheet, arrow, hdim, leader, load_template, fill_title, render,  # noqa: E402
                    text_width, tol_text, vdim)
from make_knurl_screw import fmt  # noqa: E402
from make_polepiece import notes  # noqa: E402

# ねじ・頭部 (JIS B 1111 附属書 なべ M2.5)
D = 2.5         # ねじの呼び径
P = 0.45        # ピッチ
D1 = 2.013      # おねじの谷の径 (図の線用)
DB = 2.2        # 転造前の軸の径 (図の線用)
DK = 4.5        # 頭部の径
K = 1.7         # 頭部の高さ
M = 2.6         # 十字穴の大きさ (参考)
CW = 0.45       # 十字穴の溝の幅の半分 (図の形だけ)
N = 0.6         # すりわりの幅 (参考)
T1 = 0.9        # すりわりの深さ (参考)
L = 5.0         # 首下
C = 0.2         # ねじ先の面取り
# ばね座金 (JIS B 1251 2 号 呼び 2.5 相当。密着させた状態で描く)
TS = 0.6        # 厚さ
DSW = 4.6       # 外径 (組込み用。図の線用)
# 角座 (正方形角座 対辺線押さえ)
SD = 4.8        # 一辺 D
ST = 0.8        # 板厚 t
SH = 1.1        # 高さ H
SA = 1.4        # 線押さえの幅 a
SB = 1.2        # 十字の溝の幅 b
SR = 0.5        # 四隅の R
SC = 0.8        # 四隅の斜めの線までの長さ (図の形だけ)
S = 10.0        # 尺度 10/1
TITLE = {"品番": "", "図番": "", "得意先": "", "品名": "端子ねじ (+-) ナベ SH形 M2.5×5",
         "尺度": "10/1", "材質": "鋼", "表面処理": "ニッケルめっき (銅下)"}
FILE = "端子ねじ_ナベSH形_M2.5x5.pdf"


def head_profile():
    """なべ頭の上側の外形 (x: 頭部上面から軸方向、y: 中心から)。すりわりの縁から外周まで。"""
    rD = DK / 2
    xs, yf = 0.5 * K, 0.45 * rD                     # 側面の始まりと上面の平らな範囲 (図の形だけ)
    pts = [(0.0, N / 2)]
    for i in range(61):
        f = math.pi / 2 * i / 60
        pts.append((xs - xs * math.cos(f), yf + (rD - yf) * math.sin(f)))
    pts.append((K, rD))
    return pts


def outside(sh, x1, y1, x2, y2, cx, cy, r, pen=6):
    """線分のうち、中心 (cx, cy) 半径 r の円の外にある部分だけを引く (頭部やねじで隠れる所を消す)。"""
    dx, dy = x2 - x1, y2 - y1
    fx, fy = x1 - cx, y1 - cy
    a = dx * dx + dy * dy
    b = 2 * (fx * dx + fy * dy)
    c = fx * fx + fy * fy - r * r
    disc = b * b - 4 * a * c
    if disc <= 0:
        sh.line(x1, y1, x2, y2, pen)
        return
    t1 = (-b - math.sqrt(disc)) / (2 * a)
    t2 = (-b + math.sqrt(disc)) / (2 * a)
    for u, v in ((0.0, min(max(t1, 0.0), 1.0)), (max(min(t2, 1.0), 0.0), 1.0)):
        if v - u > 1e-6:
            sh.line(x1 + dx * u, y1 + dy * u, x1 + dx * v, y1 + dy * v, pen)


def draw_square(sh, cx, cy, hide_r):
    """角座の平面 (外形と線)。hide_r の円の内側は頭部・ねじで隠れるので引かない。"""
    h, r = S * SD / 2, S * SR
    ya, gb, c = S * (SD / 2 - SA), S * SB / 2, S * SC
    for sg in (1, -1):
        sh.line(cx - (h - r), cy + sg * h, cx + (h - r), cy + sg * h, 6)
        sh.line(cx + sg * h, cy - (h - r), cx + sg * h, cy + (h - r), 6)
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        sh.arc(cx + qx * (h - r), cy + qy * (h - r), r, a0, a0 + 90, 6)
    for sg in (1, -1):
        for sx in (1, -1):
            # 四隅の斜めの線
            sh.line(cx + sx * (h - c), cy + sg * h, cx + sx * h, cy + sg * (h - c), 6)
            # 線押さえの境 (上下の辺から a)。十字の溝から外形まで
            outside(sh, cx + sx * gb, cy + sg * ya, cx + sx * h, cy + sg * ya, cx, cy, hide_r)
            # 十字の溝 (横の溝は左右の辺まで、縦の溝は上下の辺まで)
            outside(sh, cx, cy + sx * gb, cx + sg * h, cy + sx * gb, cx, cy, hide_r)
            outside(sh, cx + sx * gb, cy, cx + sx * gb, cy + sg * h, cx, cy, hide_r)


def hdim_out(sh, x1, x2, y, f1, f2, main, up=None, low=None, size=4.0, side="R"):
    """数値を寸法線の外 (side 側) に書く横の寸法。up/low があれば許容差を右肩・右下に添える。"""
    hdim(sh, x1, x2, y, f1, f2, "", size)
    w = text_width(main, size, 0.5) + (text_width(up, 2.8, 0.5) + 1.0 if up else 0.0)
    if side == "R":
        sh.line(x2, y, x2 + w + 2.0, y)
        x0 = x2 + 1.0
    else:
        sh.line(x1 - w - 2.0, y, x1, y)
        x0 = x1 - w - 1.0
    sh.text(x0, y + 1.0, main, size)
    if up:
        xt = x0 + text_width(main, size, 0.5) + 0.8
        sh.text(xt, y + 1.0 + size * 0.55, up, 2.8)
        sh.text(xt, y + 0.6, low, 2.8)


def tol_h(sh, xc, y, main, up, low, size=4.5):
    """横書きの寸法数値に上下の許容差を添える。(xc, y) は全体の中央下。"""
    w = text_width(main, size, 0.5)
    wt = max(text_width(up, 3.0, 0.5), text_width(low, 3.0, 0.5))
    x0 = xc - (w + 0.8 + wt) / 2
    sh.text(x0, y, main, size)
    sh.text(x0 + w + 0.8, y + size * 0.55, up, 3.0)
    sh.text(x0 + w + 0.8, y - 0.2, low, 3.0)


def draw(sh):
    rD, rd, r1, rb, rs, hs = DK / 2, D / 2, D1 / 2, DB / 2, DSW / 2, SD / 2
    xa = K + TS                     # 角座の頭部側の面
    xb = xa + SH                    # 角座の先端側の端 (H)
    xe = K + L                      # ねじ先
    xt = xb + 0.3                   # ねじの始まり
    ya, gb, bend = hs - SA, SB / 2, SH - ST
    Y0 = 36.0
    HX = -92.0
    hsS = S * hs
    X0 = HX + hsS + 30.0
    TX = X0 + S * xe + 30.0 + hsS

    def Pt(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (頭部を左。すりわりは紙面に垂直)
    prof = head_profile()
    for sg in (1, -1):
        for (x1, y1), (x2, y2) in zip(prof, prof[1:]):
            sh.line(*Pt(x1, sg * y1), *Pt(x2, sg * y2), 6)          # 頭部の外形
        sh.line(*Pt(K, sg * rD), *Pt(K, sg * rs), 6)                 # 座面 (ばね座金の外周まで)
        sh.line(*Pt(0, sg * N / 2), *Pt(T1, sg * N / 2), 6)          # すりわりの側面
        pts = [(0.12, M / 2), (0.55, 1.05), (0.95, 0.65), (1.15, 0.0)]   # 十字穴 (かくれ線。略図)
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            sh.line(*Pt(x1, sg * y1), *Pt(x2, sg * y2), 1, 2)
        sh.line(*Pt(K, sg * rs), *Pt(xa, sg * rs), 6)                # ばね座金 (密着した状態)
        # 角座: 中央は平ら、上下の線押さえ (幅 a) は先端側へ曲げる。十字の溝は先端側へ出る
        sh.line(*Pt(xa, sg * rs), *Pt(xa, sg * ya), 6)
        sh.line(*Pt(xa, sg * ya), *Pt(xa + bend, sg * (ya + 0.5)), 6)
        sh.line(*Pt(xa + bend, sg * (ya + 0.5)), *Pt(xa + bend, sg * hs), 6)
        sh.line(*Pt(xa + bend, sg * hs), *Pt(xb, sg * hs), 6)
        sh.line(*Pt(xb, sg * hs), *Pt(xb, sg * (ya + 0.5)), 6)
        sh.line(*Pt(xb, sg * (ya + 0.5)), *Pt(xa + ST, sg * ya), 6)
        sh.line(*Pt(xa + ST, sg * ya), *Pt(xa + ST, sg * gb), 6)
        sh.line(*Pt(xa + ST, sg * gb), *Pt(xb, sg * gb), 6)          # 十字の溝の出っ張り
        # 軸とねじ部
        sh.line(*Pt(xb, sg * rb), *Pt(xt, sg * rb), 6)               # 転造前の径の部分
        sh.line(*Pt(xt, sg * rb), *Pt(xt + 0.15, sg * rd), 6)        # ねじの始まり
        sh.line(*Pt(xt + 0.15, sg * rd), *Pt(xe - C, sg * rd), 6)
        sh.line(*Pt(xe - C, sg * rd), *Pt(xe, sg * (rd - C)), 6)
        sh.line(*Pt(xt + 0.15, sg * r1), *Pt(xe, sg * r1), 1)        # ねじの谷の径 (細線)
    sh.line(*Pt(T1, -N / 2), *Pt(T1, N / 2), 6)                      # すりわりの底
    sh.line(*Pt(K, -rs), *Pt(K, rs), 6)                              # ばね座金の頭部側
    sh.line(*Pt(xa, -rs), *Pt(xa, rs), 6)                            # ばね座金の角座側
    sh.line(*Pt(K + 0.15, -rs), *Pt(xa - 0.15, rs), 1)               # ばね座金の切り口 (略図)
    sh.line(*Pt(xb, -gb), *Pt(xb, gb), 6)                            # 十字の溝の出っ張りの先
    sh.line(*Pt(xe, -(rd - C)), *Pt(xe, rd - C), 6)                  # 先端面
    sh.line(*Pt(-0.3, 0), *Pt(xe + 0.3, 0), 1, 6)                    # 中心線

    # ---- 頭部側から見た図 (第三角法: 左側面図を左に置く)
    nn = S * N / 2
    a = math.degrees(math.asin(nn / (S * rD)))
    sh.arc(HX, Y0, S * rD, a, 180 - a, 6)                            # 頭部の外周 (すりわりの所で切る)
    sh.arc(HX, Y0, S * rD, 180 + a, 360 - a, 6)
    xr = math.sqrt((S * rD) ** 2 - nn ** 2)
    cw, cm = S * CW, S * M / 2
    for sg in (1, -1):
        sh.line(HX - xr, Y0 + sg * nn, HX - cm, Y0 + sg * nn, 6)     # すりわりの縁
        sh.line(HX + cm, Y0 + sg * nn, HX + xr, Y0 + sg * nn, 6)
        for sx in (1, -1):
            sh.line(HX + sx * cm, Y0 + sg * nn, HX + sx * cm, Y0 + sg * cw, 6)   # 十字穴の横の溝の端
            sh.line(HX + sx * cm, Y0 + sg * cw, HX + sx * cw, Y0 + sg * cw, 6)
            sh.line(HX + sx * cw, Y0 + sg * cw, HX + sx * cw, Y0 + sg * cm, 6)   # 十字穴の縦の溝
        sh.line(HX - cw, Y0 + sg * cm, HX + cw, Y0 + sg * cm, 6)
    sh.circle(HX, Y0, S * rs, 6)                                     # ばね座金の外周 (頭部の外にわずかに見える)
    draw_square(sh, HX, Y0, hide_r=S * rs)
    sh.line(HX - hsS - 3, Y0, HX + hsS + 3, Y0, 1, 6)
    sh.line(HX, Y0 - hsS - 3, HX, Y0 + hsS + 3, 1, 6)

    # ---- ねじ先側から見た図 (右側面図を右に置く。角座の先端側の面)
    draw_square(sh, TX, Y0, hide_r=S * rd)
    sh.circle(TX, Y0, S * rd, 6)                                     # ねじの山の径
    sh.circle(TX, Y0, S * (rd - C), 6)                               # 先端面
    sh.arc(TX, Y0, S * r1, 0, 270, 1)                                # ねじの谷の径 (3/4 の細線)
    sh.line(TX - hsS - 3, Y0, TX + hsS + 3, Y0, 1, 6)
    sh.line(TX, Y0 - hsS - 3, TX, Y0 + hsS + 3, 1, 6)

    # ---- 寸法 (正面図)
    top = Y0 + hsS + 8.0
    hdim_out(sh, Pt(0, 0)[0], Pt(T1, 0)[0], top, Pt(0, N / 2)[1], Pt(T1, N / 2)[1], f"({fmt(T1)})",
             size=3.5, side="L")
    hdim(sh, Pt(xa, 0)[0], Pt(xa + ST, 0)[0], top, Pt(xa, hs)[1] + 1.0, Pt(xa + ST, ya)[1], fmt(ST), size=3.2)
    hdim(sh, Pt(0, 0)[0], Pt(K, 0)[0], top + 9.0, top + 1.5, Pt(K, rD)[1], f"{fmt(K)}±0.1", size=3.2)
    hdim_out(sh, Pt(xa, 0)[0], Pt(xb, 0)[0], top + 9.0, top + 1.5, Pt(xb, hs)[1], fmt(SH), "+0.2", "0",
             side="R")
    hdim(sh, Pt(0, 0)[0], Pt(xb, 0)[0], top + 18.0, top + 10.5, top + 10.5, f"4以下 ({fmt(xb)})", size=4.0)
    bot = Y0 - hsS - 7.0
    hdim(sh, Pt(xb, 0)[0], Pt(xe, 0)[0], bot, Pt(xb, -hs)[1], Pt(xe, -(rd - C))[1],
         f"3.0〜3.5 ({fmt(xe - xb)})", size=3.2)
    sh.text(Pt(xe, 0)[0] + 1.5, bot + 1.0, "突き出し", 3.5)
    hdim(sh, Pt(K, 0)[0], Pt(xe, 0)[0], bot - 9.0, Pt(K, -rs)[1], bot - 1.0, fmt(L))
    vdim(sh, Pt(0, -rD)[1], Pt(0, rD)[1], X0 - 15.0, Pt(K * 0.5, -rD)[0], Pt(K * 0.5, rD)[0], "")
    tol_text(sh, X0 - 16.0, Y0 - 6.0, f"φ{fmt(DK)}", "0", "-0.4")
    xn = X0 - 6.0                                                    # すりわりの幅 (矢印を外側から当てる)
    for sg in (1, -1):
        sh.line(X0 - 1.0, Y0 + sg * nn, xn - 1.5, Y0 + sg * nn)
    sh.line(xn, Y0 - nn - 5.0, xn, Y0 + nn + 11.0)
    arrow(sh, xn, Y0 - nn, 0, 1)
    arrow(sh, xn, Y0 + nn, 0, -1)
    sh.text(xn - 1.0, Y0 + nn + 6.0, f"({fmt(N)})", 3.5, ang=90, align="C")
    leader(sh, *Pt(xe - 1.2, -rd), Pt(xe, 0)[0] + 3.0, Y0 - hsS + 3.0, f"M{fmt(D)}×{fmt(P)}")

    # ---- 寸法 (頭部側から見た図)
    ym = Y0 - hsS - 8.0
    for sx in (1, -1):
        sh.line(HX + sx * cm, Y0 - nn - 1.0, HX + sx * cm, ym - 1.5)
    sh.line(HX - cm, ym, HX + cm, ym)
    arrow(sh, HX - cm, ym, -1, 0)
    arrow(sh, HX + cm, ym, 1, 0)
    sh.text(HX, ym + 1.0, f"({fmt(M)})", 3.5, align="C")
    leader(sh, HX - cw, Y0 + cm * 0.7, HX - 20.0, Y0 + hsS + 22.0, "プラスマイナス穴 No.1", size=3.5)
    ang = math.radians(60)
    leader(sh, HX + S * rs * math.cos(ang), Y0 + S * rs * math.sin(ang), HX + 4.0, Y0 + hsS + 12.0,
           "ばね座金 (スパック)", size=3.5)
    sh.text(HX, Y0 - hsS - 15.0, "頭部側から見た図", 3.5, align="C")

    # ---- 寸法 (ねじ先側から見た図)
    hdim(sh, TX - hsS, TX + hsS, Y0 - hsS - 8.0, Y0 - hsS, Y0 - hsS, "")
    tol_h(sh, TX, Y0 - hsS - 7.0, f"□{fmt(SD)}", "0", "-0.2")
    xv = TX + hsS + 8.0
    vdim(sh, Y0 + S * ya, Y0 + hsS, xv, TX + hsS, TX + hsS, fmt(SA), size=3.5)
    vdim(sh, Y0 - S * gb, Y0 + S * gb, xv, TX + hsS, TX + hsS, fmt(SB), size=3.5)
    leader(sh, TX + S * (hs - SR * 0.3), Y0 + S * (hs - SR * 0.3), TX + hsS + 4.0, Y0 + hsS + 10.0,
           f"4-R{fmt(SR)}", size=3.5)
    leader(sh, TX - S * gb, Y0 + S * 1.8, TX - 12.0, Y0 + hsS + 12.0, "十字の溝", size=3.5, side="L",
           sub=f"出っ張り({fmt(bend)})")
    leader(sh, TX - S * (hs - 0.3), Y0 + S * (ya + 0.5), TX - hsS - 4.0, Y0 + S * 0.9, "線押さえ", size=3.5,
           side="L")
    sh.text(TX, Y0 - hsS - 20.0, "ねじ先側から見た図", 3.5, align="C")

    # ---- 注記
    notes(sh, [
        "1. 頭部は JIS B 1111 附属書のなべ (十字穴 No.1)。すりわりの ( ) の寸法は参考。",
        "2. ばね座金は JIS B 1251 一般用 (2号) 呼び2.5 相当。内径は組込み用のメーカー標準。",
        "3. 角座は正方形角座 対辺線押さえ (角座番号 H2.5-0 相当)。四隅の形はメーカー標準。",
        "4. 突き出しと全体の高さは、ばね座金を密着させたときの値。",
        "5. めっき厚は 銅下 1〜3μm、ニッケル 2〜5μm。",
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
