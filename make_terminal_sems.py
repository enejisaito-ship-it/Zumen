# -*- coding: utf-8 -*-
"""ばね座金・角座金組込み端子ねじ M2.5×5 の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

元の資料: ホームページからの問い合わせメール (管理番号 TEMP-5N4UM2)。
- スパックワッシャー (ばね座金)・角座金組み込みねじ。材質はニッケルめっき鋼、めっき厚は銅下 1〜3μm、ニッケル 2〜5μm。
- プラマイ (プラスマイナス穴) なべ小ねじ M2.5。組み込み後の突き出しねじ長さ 3.0〜3.5 程度。
  ねじ頭 + ばね座金 + 角座金の合計高さ 4 程度以下。
- 角座金は端子用 (十字の溝があり、四隅が垂れているもの)。5.5 角以下 (なるべく小さく)。
読み取りや解釈で決めた値 (規格票・カタログは開いていない。要確認):
- なべ頭は端子ねじで使われる小形のなべ (φ4.5、高さ 1.7)。十字穴 No.1、すりわり幅 0.6。
- ばね座金は M2.5 用 (断面 幅 1.0 × 厚さ 0.6、外径 約 4.7)。自由高さ (ばね座金の切り口が開いた状態の高さ) は 1.2 とした。
- 角座金は □5、厚さ 0.5、穴は組み込み用 (転造前の軸に通して、ねじ山で抜けなくする)。
  四隅は対角線方向に 0.85 (辺の方向に 1.2) の三角の部分を 0.4 下へ曲げる。十字の溝は下面に幅 0.6、深さ 0.15。
- 呼び長さ (首下) 5。ばね座金を自由状態にしたとき、突き出しは 5 - 1.2 - 0.5 = 3.3。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, hdim, leader, load_template, fill_title, render, tol_text, vdim  # noqa: E402
from make_knurl_screw import fmt  # noqa: E402
from make_polepiece import notes  # noqa: E402
from make_slotted import hdim_fit  # noqa: E402

DK = 4.5        # 頭部の径
K = 1.7         # 頭部の高さ
HN = 0.3        # すりわり・十字穴の溝の幅の半分
TS = 0.8        # すりわりの深さ (図の形だけ)
D = 2.5         # ねじの呼び径
P = 0.45        # ピッチ (並目)
D1 = 2.013      # おねじの谷の径 (図の線用)
C = 0.3         # ねじ先の面取り
L = 5.0         # 呼び長さ (首下)
DSW = 4.7       # ばね座金の外径 (約)
HSW = 1.2       # ばね座金の自由高さ
B = 5.0         # 角座金の一辺
T = 0.5         # 角座金の厚さ
CB = 1.2        # 四隅の曲げる三角の辺の長さ
DR = 0.4        # 四隅を下へ曲げる量
GW = 0.6        # 十字の溝の幅
S = 10.0        # 尺度 10/1
TITLE = {"品番": "", "図番": "", "得意先": "", "品名": "ばね座金・角座金組込み端子ねじ M2.5×5",
         "尺度": "10/1", "材質": "鋼", "表面処理": "ニッケルめっき (銅下)"}
FILE = "ばね座金角座金組込み端子ねじ_M2.5x5.pdf"


def head_profile():
    """なべ頭の上側の外形 (x: 頭部上面から軸方向、y: 中心から)。すりわりの縁から外周まで。"""
    rD = DK / 2
    xs, yf = 0.5 * K, 0.45 * rD                     # 側面の始まりと上面の平らな範囲 (図の形だけ)
    pts = [(0.0, HN)]
    for i in range(61):
        f = math.pi / 2 * i / 60
        pts.append((xs - xs * math.cos(f), yf + (rD - yf) * math.sin(f)))
    pts.append((K, rD))
    return pts


def draw(sh):
    rD, rd, r1, rs, hb = DK / 2, D / 2, D1 / 2, DSW / 2, B / 2
    a0 = K + HSW                    # 角座金の上面
    a1 = a0 + T                     # 角座金の下面 (平らな部分)
    xe = K + L                      # ねじ先
    Y0 = 34.0
    HX = -92.0                      # 頭部側から見た図の中心
    X0 = HX + S * hb + 30.0         # 正面図の頭部上面
    TX = X0 + S * xe + 30.0 + S * hb  # ねじ先側から見た図の中心

    def Pt(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (頭部を左。すりわりは紙面に垂直)
    prof = head_profile()
    for sg in (1, -1):
        for (x1, y1), (x2, y2) in zip(prof, prof[1:]):
            sh.line(*Pt(x1, sg * y1), *Pt(x2, sg * y2), 6)          # 頭部の外形
        sh.line(*Pt(K, sg * rD), *Pt(K, sg * rs), 6)                 # 座面 (ばね座金の外周まで)
        sh.line(*Pt(0, sg * HN), *Pt(TS, sg * HN), 6)                # すりわりの側面
        # ばね座金 (自由状態の略図)
        sh.line(*Pt(K, sg * rs), *Pt(a0, sg * rs), 6)
        # 角座金: 辺に垂直に見ると、上面の縁は全幅にわたり、四隅は曲げの境から先が下へ下がる
        sh.line(*Pt(a0, sg * rs), *Pt(a0, sg * hb), 6)                   # 上面の縁 (ばね座金の外)
        sh.line(*Pt(a0, sg * hb), *Pt(a1 + DR, sg * hb), 6)              # 隣の辺の端 (外形)
        sh.line(*Pt(a0, sg * (hb - CB)), *Pt(a0 + DR, sg * hb), 6)       # 手前の隅の上の縁
        sh.line(*Pt(a1, sg * rd), *Pt(a1, sg * (hb - CB)), 6)            # 下面 (平らな部分)
        sh.line(*Pt(a1, sg * (hb - CB)), *Pt(a1 + DR, sg * hb), 6)       # 手前の隅の下の縁
        sh.line(*Pt(a0, sg * (hb - CB)), *Pt(a1, sg * (hb - CB)), 6)     # 曲げの境
        # ねじ部
        sh.line(*Pt(a1, sg * rd), *Pt(xe - C, sg * rd), 6)
        sh.line(*Pt(xe - C, sg * rd), *Pt(xe, sg * (rd - C)), 6)
        sh.line(*Pt(a1, sg * r1), *Pt(xe, sg * r1), 1)               # ねじの谷の径 (細線)
    sh.line(*Pt(TS, -HN), *Pt(TS, HN), 6)                            # すりわりの底
    sh.line(*Pt(K, -rs), *Pt(K, rs), 6)                              # ばね座金の上面
    sh.line(*Pt(a0, -rs), *Pt(a0, rs), 6)                            # ばね座金の下面 = 角座金の上面
    sh.line(*Pt(K + 0.35 * HSW, -rs), *Pt(K + 0.65 * HSW, rs), 1)    # ばね座金の切り口 (略図)
    sh.line(*Pt(xe, -(rd - C)), *Pt(xe, rd - C), 6)                  # 先端面
    sh.line(*Pt(-0.3, 0), *Pt(xe + 0.3, 0), 1, 6)                    # 中心線

    # ---- 頭部側から見た図 (第三角法: 左側面図を左に置く)
    al = 1.35 * S                                                    # 十字穴の溝の長さの半分 (図の形だけ)
    aw = HN * S
    a = math.degrees(math.asin(aw / (S * rD)))
    sh.arc(HX, Y0, S * rD, a, 180 - a, 6)                            # 頭部の外周 (すりわりの所で切る)
    sh.arc(HX, Y0, S * rD, 180 + a, 360 - a, 6)
    sh.circle(HX, Y0, S * rs, 6)                                     # ばね座金の外周
    for (x1, y1), (x2, y2) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        sh.line(HX + S * hb * x1, Y0 + S * hb * y1, HX + S * hb * x2, Y0 + S * hb * y2, 6)  # 角座金
    xr = math.sqrt((S * rD) ** 2 - aw ** 2)
    for sg in (1, -1):
        sh.line(HX - xr, Y0 + sg * aw, HX - aw, Y0 + sg * aw, 6)     # すりわりの縁
        sh.line(HX + aw, Y0 + sg * aw, HX + xr, Y0 + sg * aw, 6)
        sh.line(HX - aw, Y0 + sg * aw, HX - aw, Y0 + sg * al, 6)     # 十字穴の縦の溝
        sh.line(HX + aw, Y0 + sg * aw, HX + aw, Y0 + sg * al, 6)
        sh.line(HX - aw, Y0 + sg * al, HX + aw, Y0 + sg * al, 6)
    sh.line(HX - S * hb - 3, Y0, HX + S * hb + 3, Y0, 1, 6)
    sh.line(HX, Y0 - S * hb - 3, HX, Y0 + S * hb + 3, 1, 6)

    # ---- ねじ先側から見た図 (右側面図を右に置く。角座金の下面の十字の溝と、曲げた四隅が見える)
    def Q(u, v):
        return TX + S * u, Y0 + S * v

    gw = GW / 2
    for sx in (1, -1):
        for sy in (1, -1):
            # 四隅の曲げの境
            sh.line(*Q(sx * hb, sy * (hb - CB)), *Q(sx * (hb - CB), sy * hb), 6)
    # 外形 (曲げの境から先は斜めに下がるが、この向きでは外形は正方形のまま)
    for sg in (1, -1):
        sh.line(*Q(-hb, sg * hb), *Q(-gw, sg * hb), 6)
        sh.line(*Q(gw, sg * hb), *Q(hb, sg * hb), 6)
        sh.line(*Q(sg * hb, -hb), *Q(sg * hb, -gw), 6)
        sh.line(*Q(sg * hb, gw), *Q(sg * hb, hb), 6)
    # 十字の溝 (ねじの外周から外形まで)
    for sg in (1, -1):
        for sw in (1, -1):
            x0 = math.sqrt(rd * rd - gw * gw)
            sh.line(*Q(sg * x0, sw * gw), *Q(sg * hb, sw * gw), 6)   # 横の溝
            sh.line(*Q(sw * gw, sg * x0), *Q(sw * gw, sg * hb), 6)   # 縦の溝
    sh.circle(TX, Y0, S * rd, 6)                                     # ねじの山の径
    sh.circle(TX, Y0, S * (rd - C), 6)                               # 先端面
    sh.arc(TX, Y0, S * r1, 0, 270, 1)                                # ねじの谷の径 (3/4 の細線)
    sh.line(TX - S * hb - 3, Y0, TX + S * hb + 3, Y0, 1, 6)
    sh.line(TX, Y0 - S * hb - 3, TX, Y0 + S * hb + 3, 1, 6)

    # ---- 寸法 (正面図)
    top = Y0 + S * hb + 8.0
    hdim_fit(sh, Pt(0, 0)[0], Pt(K, 0)[0], top + 9.0, Pt(0, HN)[1], Pt(K, rD)[1], f"{fmt(K)}±0.1")
    hdim(sh, Pt(K, 0)[0], Pt(a0, 0)[0], top, Pt(K, rs)[1], Pt(a0, rs)[1], f"({fmt(HSW)})", size=3.5)
    hdim(sh, Pt(0, 0)[0], Pt(a1 + DR, 0)[0], top + 18.0, top + 10.5, Pt(a1 + DR, hb)[1],
         f"4以下 ({fmt(a1 + DR)})", size=4.0)
    bot = Y0 - S * hb - 7.0
    hdim(sh, Pt(a1, 0)[0], Pt(xe, 0)[0], bot, Pt(a1, -rd)[1], Pt(xe, -(rd - C))[1], "3.0〜3.5", size=4.0)
    sh.text(Pt(xe, 0)[0] + 1.5, bot + 1.0, "突き出し", 3.5)
    hdim(sh, Pt(K, 0)[0], Pt(xe, 0)[0], bot - 9.0, Pt(K, -rs)[1], bot - 1.0, fmt(L))
    vdim(sh, Pt(0, -rD)[1], Pt(0, rD)[1], X0 - 7.0, Pt(K * 0.5, -rD)[0], Pt(K * 0.5, rD)[0], "")
    tol_text(sh, X0 - 8.0, Y0 - 5.0, f"φ{fmt(DK)}", "0", "-0.4")
    leader(sh, *Pt(xe - 1.2, -rd), Pt(xe, 0)[0] + 3.0, Y0 - S * hb + 3.0, f"M{fmt(D)}×{fmt(P)}")

    # ---- 寸法 (ねじ先側から見た図)
    hdim(sh, Q(-hb, 0)[0], Q(hb, 0)[0], Y0 - S * hb - 8.0, Q(-hb, -hb)[1], Q(hb, -hb)[1], f"□{fmt(B)}")
    vdim(sh, Q(0, -hb)[1], Q(0, hb)[1], TX + S * hb + 8.0, Q(hb, -hb)[0], Q(hb, hb)[0], fmt(B))
    hdim(sh, Q(hb - CB, 0)[0], Q(hb, 0)[0], Y0 + S * hb + 8.0, Q(hb - CB, hb)[1], Q(hb, hb - CB)[1],
         f"({fmt(CB)})", size=3.5)
    leader(sh, *Q(gw, 1.9), TX + 8.0, Y0 + S * hb + 18.0, "十字の溝 (下面)", size=3.5,
           sub=f"幅({fmt(GW)}) 深さ(0.15)")
    sh.text(TX, Y0 - S * hb - 22.0, "ねじ先側から見た図", 3.5, align="C")

    # ---- 頭部側から見た図の引出線
    leader(sh, HX - 3.0, Y0 - 10.0, HX - 10.0, Y0 - S * hb - 6.0, "プラスマイナス穴 No.1", size=3.5)
    ang = math.radians(60)
    leader(sh, HX + S * rs * math.cos(ang), Y0 + S * rs * math.sin(ang), HX + 4.0, Y0 + S * hb + 23.0,
           "ばね座金 M2.5用", size=3.5)
    leader(sh, HX + 20.0, Y0 + S * hb, HX + 21.0, Y0 + S * hb + 10.0, f"角座金 □{fmt(B)} t{fmt(T)}", size=3.5)
    sh.text(HX, Y0 - S * hb - 12.0, "頭部側から見た図", 3.5, align="C")

    # ---- 注記
    notes(sh, [
        "1. ねじはプラスマイナス穴付きなべ小ねじ M2.5×0.45 (並目)、十字穴 No.1。",
        "2. 組込み順は頭部側から ばね座金、角座金。どちらも抜け落ちないよう組み込む。",
        "3. ばね座金は M2.5 用 (断面 1.0×0.6)。図は自由状態の略図。",
        f"4. 角座金は端子用 (下面に十字の溝、四隅を {fmt(DR)} 下へ曲げる)。( ) の寸法は参考。",
        "   メーカー標準の端子用角座金 (□5.5 以下) を使ってよい。",
        "5. 突き出しは、ばね座金が自由状態のときの角座金の平らな下面からねじ先まで。",
        "6. めっき厚は 銅下 1〜3μm、ニッケル 2〜5μm。",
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
