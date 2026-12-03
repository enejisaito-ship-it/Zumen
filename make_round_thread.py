# -*- coding: utf-8 -*-
"""丸ねじの六角ボルト φ16 × 首下 30 と専用の六角ナット (ピッチ 4、5、6 の各 3 種類) の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

ホームページからの問合せ (下水道マンホール内で使う、少ない回転数で脱着できるステンレスのボルト・ナット) から起こした。
希望仕様: ねじ外径 φ16、ピッチ 4・5・6、1 条ねじ、六角頭、首下 30 程度、全ねじ、SUS304 または SUS316。
ねじ山は DIN 405 (丸ねじ) の基本山形をメートルのピッチに当てはめた。
  フランク角 30°、ひっかかりの高さ h = 0.5P、山の頂と谷底の丸み R = 0.23851P (おねじは基本山形のまま)。
  外径 d = 16、有効径 d2 = d - 0.5P、谷の径 d3 = d - P。
  R = 0.23851P は、30° の山形で高さ 0.5P のとき頂と谷の円が両方のフランクに接する半径 (計算で一致を確かめた)。
六角頭は JIS B 1180 の M16 の値 (二面幅 24、頭部の高さ 10) を使った。
ねじ先の面取りは谷の径まで (C = 0.5P)。座面側の不完全ねじ部は 2P 以下と仮に決めた。
材質は SUS304 か SUS316 か決まっていないので、表題欄は空欄にした。
ナットは六角ナット 1 種 (M16: 二面幅 24、高さ 13、片面取り) を元にした。正面図の上半分を断面にする。
  めねじは DIN 405 と同じく山の頂と谷底にすきま 0.05P を取る (ボルトは基準山形のまま)。
  谷の径 D4 = d + 0.1P、内径 D1 = d - P + 0.1P、谷底の丸み 0.22105P、山の頂の丸み 0.25597P。
  この 2 つの半径は、フランクをボルトと同じ線のまま頂と谷を 0.05P ずらしたときに両方のフランクに接する半径 (計算で一致)。
  両端の皿もみ φ17×120° は仮に決めた。
1 本のスクリプトで 6 枚 (ボルト 3 枚、ナット 3 枚) を出す。正面図と側面図は 2/1、ねじ山の詳細図はピッチごとに尺度を変える。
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
    bot = Y0 - R - 18.0
    hdim(sh, P(k, 0)[0], P(L, 0)[0], bot, P(k, -e / 2)[1], P(L, -(rd - ce))[1], fmt(LN))
    # 引出線は棚の左端から左上へ出す (棚の上の文字に線がかからないように)
    leader(sh, *P(k + LN * 0.2, -rd), P(k + LN * 0.2, 0)[0] + 6.0, Y0 - R - 2.0, f"丸ねじ Rd{fmt(D)}×{fmt(p)}",
           sub="1条 右ねじ 全ねじ")
    leader(sh, *P(L - ce / 2, -(rd - ce / 2)), P(L, 0)[0] + 4.0, Y0 - S * rd - 7.0, f"C{fmt(ce)}")

    # ---- 詳細 A (ねじ山)
    cx = 136.0 - max(text_width(t, 3.5, 0.5) for t in labels(p)) - 1.5 - 1.58 * p * M
    cy = 80.0 - 18.0 - h * M
    sh.text(cx + 0.5 * p * M, cy + h * M + 18.0, f"詳細 A ({fmt(M)}/1)", 4.5, align="C")
    draw_detail(sh, p, M, cx, cy)

    # ---- 注記
    notes(sh, [
        f"1. 座面側の不完全ねじ部の長さは {fmt(2 * p)} (2P) 以下とする。",
        "2. 普通公差は JIS B 0405-m とする。",
    ])


def notes(sh, lines):
    sh.text(-130.0, -12.0, "注記", 4.0)
    y = -18.5
    for t in lines:
        sh.text(-126.0, y, t, 3.3)
        y -= 5.6


# ---------------------------------------------------------------- 専用ナット (六角ナット 1 種を元にする)
NUT_S = 24.0       # 二面幅 (1 種 M16)
NUT_M = 13.0       # 高さ (1 種 M16)
AC = 0.05          # 山の頂のすきま / ピッチ (DIN 405)。ナット側だけに取る
R_CREST = 0.25597  # ナットの山の頂 (内径側) の丸み / ピッチ
R_ROOT = 0.22105   # ナットの谷底 (谷の径側) の丸み / ピッチ
CS_D = 17.0        # 両端の皿もみの径
CS_A = 120.0       # 皿もみの角度


def nut_name(p):
    return f"丸ねじ六角ナット1種 Rd{fmt(D)}×{fmt(p)}"


def nut_file(p):
    return f"丸ねじ六角ナット1種_Rd{fmt(D)}x{fmt(p)}.pdf"


def nut_labels(p):
    return [f"φ{fmt(D + 2 * AC * p)} (谷の径)", f"φ{fmt(D - 0.5 * p)} (有効径)", f"φ{fmt(D - p + 2 * AC * p)} (内径)"]


def nut_profile_y(x, p):
    """ナットのねじ山の輪郭 (ナットの材料の下側の境目)。高さはボルトの谷底を 0 とする。
    x = 0 がナットの谷底 (ボルトの山の頂と向き合う位置) の中心。フランクはボルトと同じ線。"""
    h, ac = 0.5 * p, AC * p
    r3, r2 = R_ROOT * p, R_CREST * p
    u = (x + p / 2) % p - p / 2
    a = abs(u)
    yc3 = h + ac - r3                      # 谷底の円の中心
    yc2 = ac + r2                          # 山の頂の円の中心 (x = p/2)
    xt1 = r3 * math.cos(B15)
    xt2 = p / 2 - r2 * math.cos(B15)
    if a <= xt1:
        return yc3 + math.sqrt(max(r3 * r3 - a * a, 0.0))
    if a >= xt2:
        b = p / 2 - a
        return yc2 - math.sqrt(max(r2 * r2 - b * b, 0.0))
    y1 = yc3 + r3 * math.sin(B15)
    y2 = yc2 - r2 * math.sin(B15)
    return y1 + (y2 - y1) * (a - xt1) / (xt2 - xt1)


def hatch(sh, inside, xmin, xmax, ymin, ymax, step=2.0):
    """inside(x, y) が真の範囲に 45° の細線の斜線を引く (用紙座標)。"""
    c = xmin - (ymax - ymin)
    while c < xmax:
        seg = []
        t = 0.0
        while True:
            x, y = c + t, ymin + t
            if x > xmax or y > ymax:
                break
            if x >= xmin and inside(x, y):
                seg.append((x, y))
            else:
                if len(seg) > 1:
                    sh.line(*seg[0], *seg[-1], THIN)
                seg = []
            t += 0.05
        if len(seg) > 1:
            sh.line(*seg[0], *seg[-1], THIN)
        c += step


def in_poly(x, y, pts):
    n, ins = len(pts), False
    for i in range(n):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            ins = not ins
    return ins


def draw_nut_detail(sh, p, M, cx, cy):
    """ナットのねじ山の詳細図。(cx, cy) は x = 0 (ナットの谷底の中心) でボルトの谷底の高さの位置。"""
    h, ac = 0.5 * p, AC * p
    r3, r2 = R_ROOT * p, R_CREST * p
    x0, x1 = 0.0, 2.0 * p

    def Q(x, y):
        return cx + M * x, cy + M * y

    n = 400
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    poly(sh, [Q(x, nut_profile_y(x, p)) for x in xs])
    ytop = h + ac + 0.18 * p
    for x in (x0, x1):
        sh.line(*Q(x, nut_profile_y(x, p)), *Q(x, ytop), THIN, 2)
    hatch(sh, lambda X, Y: (cx + M * x0 < X < cx + M * x1
                            and (Y - cy) / M > nut_profile_y((X - cx) / M, p) + 0.02 * p
                            and (Y - cy) / M < ytop),
          Q(x0, 0)[0], Q(x1, 0)[0], Q(0, ac)[1], Q(0, ytop)[1])
    # 谷の径・有効径・内径の線
    xr = x1 + 0.08 * p
    for y, style in ((h + ac, 1), (h / 2, 6), (ac, 1)):
        sh.line(*Q(x0 - 0.05 * p, y), *Q(xr, y), THIN, style)
    lab_x = Q(xr, 0)[0] + 1.5
    for y, t in zip((h + ac, h / 2, ac), nut_labels(p)):
        sh.text(lab_x, Q(0, y)[1] - 1.5, t, 3.5)
    # ひっかかりの高さ (内径から谷の径まで)
    xv = Q(x0, 0)[0] - 6.0
    for y in (ac, h + ac):
        sh.line(Q(x0, 0)[0] - 1.0, Q(0, y)[1], xv - 1.5, Q(0, y)[1])
    sh.line(xv, Q(0, ac)[1], xv, Q(0, h + ac)[1])
    arrow(sh, xv, Q(0, ac)[1], 0, -1)
    arrow(sh, xv, Q(0, h + ac)[1], 0, 1)
    sh.text(xv - 1.0, Q(0, ac + h / 2)[1], f"h = {fmt(h)}", 4.0, ang=90, align="C")
    # ピッチ (山の頂の中心から次の山の頂の中心まで。下に書く)
    yb = Q(0, ac)[1] - 16.0
    for x in (0.5 * p, 1.5 * p):
        sh.line(*Q(x, ac - 0.08 * p), Q(x, 0)[0], yb - 1.5, THIN, 6)
    hdim(sh, Q(0.5 * p, 0)[0], Q(1.5 * p, 0)[0], yb, yb, yb, f"P = {fmt(p)}")
    # 丸み
    yl = Q(0, ac)[1] - 7.0
    a = math.radians(30)
    leader(sh, *Q(0.5 * p - r2 * math.sin(a), ac + r2 - r2 * math.cos(a)),
           Q(0.25 * p, 0)[0], yl, f"R{fmt(r2)}", 4.0, side="L")
    a = math.radians(20)
    leader(sh, *Q(p + r3 * math.sin(a), h + ac - r3 + r3 * math.cos(a)),
           Q(1.05 * p, 0)[0], yl, f"R{fmt(r3)}", 4.0)
    # フランク角 30° (ナットの谷をはさむ 2 本のフランクを延ばした交点で示す。交点は谷底より上)
    yc3 = h + ac - r3
    ax, ay = Q(p, yc3 + r3 / math.sin(B15))
    for sg in (-1, 1):
        sh.line(ax, ay, *Q(p + sg * r3 * math.cos(B15), yc3 + r3 * math.sin(B15)), THIN)
    ra = 0.5 * (r3 / math.sin(B15) - r3) * M
    sh.arc(ax, ay, ra, 255, 285, THIN)
    for ang, sgn in ((255, -1), (285, 1)):
        t = math.radians(ang)
        arrow(sh, ax + ra * math.cos(t), ay + ra * math.sin(t), -math.sin(t) * sgn, math.cos(t) * sgn)
    sh.text(ax + ra * 0.3 + 2.0, ay - ra * 0.96 + 0.5, "30°", 4.0)
    return Q


def draw_nut(sh, p, M):
    h, ac = 0.5 * p, AC * p
    s, m = NUT_S, NUT_M
    e = s / math.cos(math.radians(30))
    ch = (e / 2 - s / 2) * math.tan(math.radians(30))
    r1 = (D - p + 2 * ac) / 2               # 内径
    r4 = (D + 2 * ac) / 2                   # 谷の径
    rc = CS_D / 2
    ta = math.tan(math.radians(CS_A / 2))
    dc = (rc - r1) / ta                     # 皿もみの深さ
    d4 = (rc - r4) / ta                     # 皿もみが谷の径と交わる深さ
    Y0 = 50.0
    HX = -112.0
    X0 = HX + S * e / 2 + 18.0

    def P(x, y):
        return X0 + S * x, Y0 + S * y

    # ---- 正面図 (上半分を断面、下半分を外形。面取りは左 (側面図の側) だけ)
    sec = [P(0, rc), P(0, s / 2), P(ch, e / 2), P(m, e / 2), P(m, rc), P(m - dc, r1), P(dc, r1)]
    hatch(sh, lambda X, Y: in_poly(X, Y, sec), P(0, 0)[0], P(m, 0)[0], P(0, r1)[1], P(0, e / 2)[1])
    poly(sh, sec + [sec[0]])
    sh.line(*P(d4, r4), *P(m - d4, r4), THIN)                       # 谷の径 (細線)
    sh.line(*P(0, -s / 2), *P(ch, -e / 2), THICK)
    sh.line(*P(ch, -e / 2), *P(m, -e / 2), THICK)
    sh.line(*P(ch, -e / 4), *P(m, -e / 4), THICK)
    curve3(sh, P, (ch, -e / 4), (0, -s / 2 * math.sin(math.radians(60))), (ch, -e / 2))
    # 中央の面の面取りの線 (x = ch (y / (e/4))^2 の下半分)
    poly(sh, [P(ch * (y / (e / 4)) ** 2, y) for y in [-e / 4 * i / 16 for i in range(16, -1, -1)]])
    sh.line(*P(0, -s / 2), *P(0, 0), THICK)
    sh.line(*P(m, -e / 2), *P(m, 0), THICK)
    sh.line(*P(-1, 0), *P(m + 1, 0), THIN, 6)
    # 詳細 B の範囲
    bx, by = P(m * 0.5, (r1 + r4) / 2)
    sh.circle(bx, by, 7.0, THIN)
    sh.text(bx, Y0 + 1.5, "B", 5.0, align="C")

    # ---- 面取りの側から見た図 (左)
    R = S * e / 2
    pts = [(HX + R * math.cos(math.radians(90 + 60 * i)), Y0 + R * math.sin(math.radians(90 + 60 * i)))
           for i in range(7)]
    poly(sh, pts)
    sh.circle(HX, Y0, S * s / 2, THICK)                             # 面取りの円
    sh.circle(HX, Y0, S * rc, THICK)                                # 皿もみ
    sh.circle(HX, Y0, S * r1, THICK)                                # 内径
    sh.arc(HX, Y0, S * r4, 0, 270, THIN)                            # 谷の径 (3/4 の円)
    sh.line(HX - R - 3, Y0, HX + R + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - R - 3, HX, Y0 + R + 3, THIN, 6)
    hdim(sh, HX - S * s / 2, HX + S * s / 2, Y0 - R - 8.0, Y0 - S * e / 4, Y0 - S * e / 4, fmt(s))

    # ---- 寸法
    top = Y0 + R + 8.0
    hdim(sh, P(0, 0)[0], P(m, 0)[0], top, P(0, s / 2)[1], P(m, e / 2)[1], fmt(m))
    leader(sh, *P(m * 0.75, r1), P(m, 0)[0] + 10.0, Y0 + R - 4.0, f"丸ねじ Rd{fmt(D)}×{fmt(p)}",
           sub="1条 右ねじ")
    leader(sh, *P(m - dc / 2, (rc + r1) / 2), P(m, 0)[0] + 10.0, Y0 - 6.0, f"φ{fmt(CS_D)}×{fmt(CS_A)}°",
           sub="両面")

    # ---- 詳細 B (ねじ山)
    cx = 136.0 - max(text_width(t, 3.5, 0.5) for t in nut_labels(p)) - 1.5 - 2.08 * p * M
    cy = 80.0 - 1.183 * p * M
    sh.text(cx + p * M, cy + (h + ac + 0.633 * p) * M + 6.0, f"詳細 B ({fmt(M)}/1)", 4.5, align="C")
    draw_nut_detail(sh, p, M, cx, cy)

    notes(sh, ["1. 普通公差は JIS B 0405-m とする。"])


def main(out):
    for p, M in PITCHES:
        for nm, fn, func in ((name(p), file_name(p), draw), (nut_name(p), nut_file(p), draw_nut)):
            sh = Sheet()
            load_template(sh)
            fill_title(sh, dict(TITLE, 品名=nm))
            func(sh, p, M)
            render(sh, os.path.join(out, fn), nm)
            print("ok", fn)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
