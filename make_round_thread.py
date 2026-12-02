# -*- coding: utf-8 -*-
"""丸ねじの六角ボルト φ16 × 首下 30 (ピッチ 4、5、6 の 3 種類) の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

ホームページからの問合せ (下水道マンホール内で使う、少ない回転数で脱着できるステンレスのボルト・ナット) から起こした。
希望仕様: ねじ外径 φ16、ピッチ 4・5・6、1 条ねじ、六角頭、首下 30 程度、全ねじ、SUS304 または SUS316。
ねじ山は DIN 405 (丸ねじ) の基本山形をメートルのピッチに当てはめた。
  フランク角 30°、ひっかかりの高さ h = 0.5P、山の頂と谷底の丸み R = 0.23851P (おねじは基本山形のまま)。
  外径 d = 16、有効径 d2 = d - 0.5P、谷の径 d3 = d - P。
  R = 0.23851P は、30° の山形で高さ 0.5P のとき頂と谷の円が両方のフランクに接する半径 (計算で一致を確かめた)。
六角頭は JIS B 1180 の M16 の値 (二面幅 24、頭部の高さ 10) を使った。
ねじ先の面取りは谷の径まで (C = 0.5P)。座面側の不完全ねじ部は 2P 以下と仮に決めた。
材質は SUS304 か SUS316 か決まっていないので、表題欄は空欄にした。
1 本のスクリプトで 3 枚を出す。正面図と側面図は 2/1、ねじ山の詳細図はピッチごとに尺度を変える。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import Sheet, arrow, hdim, leader, load_template, fill_title, render, text_width  # noqa: E402

THICK, THIN = 6, 1
S = 2.0            # 正面図・側面図の尺度 2/1
D = 16.0           # ねじの外径
LN = 30.0          # 首下の長さ
HEX_S = 24.0       # 二面幅 (JIS B 1180 M16)
HEX_K = 10.0       # 頭部の高さ (JIS B 1180 M16)
KR = 0.23851       # 丸みの半径 / ピッチ (DIN 405)
# (ピッチ, 詳細図の尺度)
PITCHES = [(4.0, 10.0), (5.0, 8.0), (6.0, 6.0)]
TITLE = {"品番": "", "図番": "", "得意先": "", "尺度": "2/1", "材質": "", "熱処理": "", "表面処理": ""}
B15 = math.radians(15.0)


def fmt(v, nd=2):
    s = f"{v:.{nd}f}".rstrip("0").rstrip(".")
    return s


def name(p):
    return f"丸ねじ六角ボルト Rd{fmt(D)}×{fmt(p)}×{fmt(LN)}"


def file_name(p):
    return f"丸ねじ六角ボルト_Rd{fmt(D)}x{fmt(p)}x{fmt(LN)}.pdf"


def poly(sh, pts, pen=THICK, style=1):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        sh.line(x1, y1, x2, y2, pen, style)


def curve3(sh, P, a, b, c, n=16):
    """3 点 a, b, c を通る x = f(y) の 2 次曲線 (六角頭の面取りの線の近似)。"""
    (xa, ya), (xb, yb), (xc, yc) = a, b, c
    pts = []
    for i in range(n + 1):
        y = ya + (yc - ya) * i / n
        la = (y - yb) * (y - yc) / ((ya - yb) * (ya - yc))
        lb = (y - ya) * (y - yc) / ((yb - ya) * (yb - yc))
        lc = (y - ya) * (y - yb) / ((yc - ya) * (yc - yb))
        pts.append(P(xa * la + xb * lb + xc * lc, y))
    poly(sh, pts)


# ---------------------------------------------------------------- 山形 (おねじの基本山形)
def profile_y(x, p):
    """谷底を 0 とした山の高さ。x = 0 が山の頂の中心。周期 p。"""
    h, r = 0.5 * p, KR * p
    u = (x + p / 2) % p - p / 2           # -p/2 .. p/2、0 が頂
    a = abs(u)
    xt1 = r * math.cos(B15)                # 頂の円とフランクの接点
    xt2 = p / 2 - r * math.cos(B15)        # 谷の円とフランクの接点
    if a <= xt1:
        return h - r + math.sqrt(max(r * r - a * a, 0.0))
    if a >= xt2:
        b = p / 2 - a
        return r - math.sqrt(max(r * r - b * b, 0.0))
    y1 = h - r + r * math.sin(B15)
    y2 = r - r * math.sin(B15)
    return y1 + (y2 - y1) * (a - xt1) / (xt2 - xt1)


def labels(p):
    """詳細図の右に書く径の名前 (外径、有効径、谷の径)。"""
    return [f"φ{fmt(D)} (外径)", f"φ{fmt(D - 0.5 * p)} (有効径)", f"φ{fmt(D - p)} (谷の径)"]


def draw_detail(sh, p, M, cx, cy):
    """ねじ山の詳細図。(cx, cy) は山の頂の中心の谷底の高さの位置 (用紙座標)。M は尺度。"""
    h, r = 0.5 * p, KR * p
    x0, x1 = -0.5 * p, 1.5 * p            # 描く範囲 (谷の中心から谷の中心まで。山を 2 つ)

    def Q(x, y):
        return cx + M * x, cy + M * y

    n = 400
    pts = [Q(x0 + (x1 - x0) * i / n, profile_y(x0 + (x1 - x0) * i / n, p)) for i in range(n + 1)]
    poly(sh, pts)
    # 外径・有効径・谷の径の線 (細線)。右端に名前を書く
    xr = x1 + 0.08 * p
    for y, style in ((h, 1), (h / 2, 6), (0, 1)):
        sh.line(*Q(x0 - 0.05 * p, y), *Q(xr, y), THIN, style)
    lab_x = Q(xr, 0)[0] + 1.5
    for y, t in zip((h, h / 2, 0), labels(p)):
        sh.text(lab_x, Q(0, y)[1] - 1.5, t, 3.5)
    # 軸心側 (おねじの中身) を示す細い斜線
    for i in range(-8, 30):
        xa = x0 + i * 0.1 * p
        seg = []
        for j in range(41):
            xx = xa + j * 0.01 * p
            yy = -0.3 * p + (xx - xa)
            if xx < x0 or xx > x1:
                continue
            if yy > profile_y(xx, p) - 0.02 * p or yy < -0.18 * p:
                if len(seg) > 1:
                    poly(sh, [Q(*q) for q in seg], THIN)
                seg = []
                continue
            seg.append((xx, yy))
        if len(seg) > 1:
            poly(sh, [Q(*q) for q in seg], THIN)
    # ピッチ (頂の中心から次の頂の中心まで)
    yt = Q(0, h)[1] + 11.0
    for x in (0, p):
        sh.line(*Q(x, h + 0.08 * p), Q(x, 0)[0], yt + 1.5, THIN, 6)
    hdim(sh, Q(0, 0)[0], Q(p, 0)[0], yt, yt, yt, f"P = {fmt(p)}")
    # ひっかかりの高さ
    xv = Q(x0, 0)[0] - 6.0
    for y in (0, h):
        sh.line(Q(x0, 0)[0] - 1.0, Q(0, y)[1], xv - 1.5, Q(0, y)[1])
    sh.line(xv, Q(0, 0)[1], xv, Q(0, h)[1])
    arrow(sh, xv, Q(0, 0)[1], 0, -1)
    arrow(sh, xv, Q(0, h)[1], 0, 1)
    sh.text(xv - 1.0, (Q(0, 0)[1] + Q(0, h)[1]) / 2, f"h = {fmt(h)}", 4.0, ang=90, align="C")
    # 有効径の線上の山の厚さ (P/2)。有効径の線とフランクの交点は頂の中心から ±p/4
    yp = Q(0, h / 2)[1]
    hdim(sh, Q(-p / 4, 0)[0], Q(p / 4, 0)[0], yp, yp, yp, fmt(p / 2), 3.5)
    # 丸み
    leader(sh, *Q(p + r * math.sin(math.radians(35)), h - r + r * math.cos(math.radians(35))),
           Q(0.55 * p, 0)[0], Q(0, h)[1] + 4.0, f"R{fmt(r)}", 4.0, side="L")
    xg = p / 2
    leader(sh, *Q(xg + r * math.sin(math.radians(30)), r - r * math.cos(math.radians(30))),
           Q(xg + 0.4 * p, 0)[0], Q(0, 0)[1] - 0.18 * p * M - 6.0, f"R{fmt(r)}", 4.0)
    # フランク角 30° (谷をはさむ 2 本のフランクを延ばした交点で示す)
    apex = (xg, r - r / math.sin(B15))     # 谷側の頂点 (谷底より下)
    ax, ay = Q(*apex)
    for sg in (-1, 1):
        tx = xg + sg * r * math.cos(B15)
        ty = r - r * math.sin(B15)
        sh.line(ax, ay, *Q(tx, ty), THIN)
    ra = 0.55 * (r / math.sin(B15) - r) * M
    sh.arc(ax, ay, ra, 75, 105, THIN)
    for a in (75, 105):
        arrow(sh, ax + ra * math.cos(math.radians(a)), ay + ra * math.sin(math.radians(a)),
              -math.sin(math.radians(a)) * (1 if a == 105 else -1), math.cos(math.radians(a)) * (1 if a == 105 else -1))
    sh.text(ax - ra * 0.3 - 1.5, ay + ra * 0.96 - 1.5, "30°", 4.0, align="R")
    return Q


def draw(sh, p, M):
    h = 0.5 * p
    rd, r3 = D / 2, (D - p) / 2
    s, k = HEX_S, HEX_K
    e = s / math.cos(math.radians(30))
    ch = (e / 2 - s / 2) * math.tan(math.radians(30))
    L = k + LN
    ce = h                                            # ねじ先の面取り (谷の径まで)
    Y0 = 50.0
    HX = -112.0
    X0 = HX + S * e / 2 + 10.0

    def P(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図
    for sg in (1, -1):
        sh.line(*P(0, sg * s / 2), *P(ch, sg * e / 2), THICK)
        sh.line(*P(ch, sg * e / 2), *P(k, sg * e / 2), THICK)
        sh.line(*P(ch, sg * e / 4), *P(k, sg * e / 4), THICK)
        curve3(sh, P, (ch, sg * e / 4), (0, sg * s / 2 * math.sin(math.radians(60))), (ch, sg * e / 2))
        sh.line(*P(k, sg * e / 2), *P(k, sg * rd), THICK)
        sh.line(*P(k, sg * rd), *P(L - ce, sg * rd), THICK)          # 外径
        sh.line(*P(L - ce, sg * rd), *P(L, sg * (rd - ce)), THICK)   # ねじ先の面取り
        sh.line(*P(k, sg * r3), *P(L, sg * r3), THIN)                # 谷の径 (細線)
    sh.line(*P(0, -s / 2), *P(0, s / 2), THICK)
    sh.line(*P(k, -rd), *P(k, rd), THICK)
    curve3(sh, P, (ch, -e / 4), (0, 0), (ch, e / 4))
    sh.line(*P(L - ce, -rd), *P(L - ce, rd), THICK)                  # 完全ねじ部の端
    sh.line(*P(L, -(rd - ce)), *P(L, rd - ce), THICK)
    sh.line(*P(-1, 0), *P(L + 1, 0), THIN, 6)
    # 詳細 A の範囲
    ax, ay = P(k + LN * 0.6, rd)
    sh.circle(ax, ay, 9.0, THIN)
    sh.text(ax + 7.0, ay + 8.0, "A", 5.0)

    # ---- 頭部側から見た図 (左)
    R = S * e / 2
    pts = [(HX + R * math.cos(math.radians(90 + 60 * i)), Y0 + R * math.sin(math.radians(90 + 60 * i)))
           for i in range(7)]
    poly(sh, pts)
    sh.circle(HX, Y0, S * s / 2, THICK)
    sh.line(HX - R - 3, Y0, HX + R + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - R - 3, HX, Y0 + R + 3, THIN, 6)
    hdim(sh, HX - S * s / 2, HX + S * s / 2, Y0 - R - 8.0, Y0 - S * e / 4, Y0 - S * e / 4, fmt(s))

    # ---- 寸法
    top = Y0 + R + 8.0
    hdim(sh, P(0, 0)[0], P(k, 0)[0], top, P(0, s / 2)[1], P(k, e / 2)[1], fmt(k))
    bot = Y0 - R - 15.0
    hdim(sh, P(k, 0)[0], P(L, 0)[0], bot, P(k, -e / 2)[1], P(L, -(rd - ce))[1], fmt(LN))
    leader(sh, *P(k + LN * 0.35, -rd), P(k, 0)[0] + 6.0, Y0 - R - 1.0, f"丸ねじ Rd{fmt(D)}×{fmt(p)}",
           sub="1条 右ねじ 全ねじ")
    leader(sh, *P(L - ce / 2, -(rd - ce / 2)), P(L, 0)[0] + 4.0, Y0 - S * rd - 7.0, f"C{fmt(ce)}")

    # ---- 詳細 A (ねじ山)
    cx = 136.0 - max(text_width(t, 3.5, 0.5) for t in labels(p)) - 1.5 - 1.58 * p * M
    cy = 80.0 - 18.0 - h * M
    sh.text(cx + 0.5 * p * M, cy + h * M + 18.0, f"詳細 A ({fmt(M)}/1)", 4.5, align="C")
    draw_detail(sh, p, M, cx, cy)

    # ---- 注記
    lines = [
        f"1. ねじ山は DIN 405 (丸ねじ) の基本山形をピッチ {fmt(p)} に当てはめた形とする。",
        f"   フランク角 30°、ひっかかりの高さ h = 0.5P、山の頂と谷底の丸み R = 0.23851P。",
        "2. ねじ部の寸法は基準寸法。公差は専用ナットと合わせて決める。",
        f"3. 座面側の不完全ねじ部の長さは {fmt(2 * p)} (2P) 以下とする。",
        "4. 普通公差は JIS B 0405-m とする。",
    ]
    sh.text(-130.0, -12.0, "注記", 4.0)
    y = -18.5
    for t in lines:
        sh.text(-126.0, y, t, 3.3)
        y -= 5.6


def main(out):
    for p, M in PITCHES:
        sh = Sheet()
        load_template(sh)
        fill_title(sh, dict(TITLE, 品名=name(p)))
        draw(sh, p, M)
        render(sh, os.path.join(out, file_name(p)), name(p))
        print("ok", file_name(p))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
