# -*- coding: utf-8 -*-
"""ボールスタッドボルト B1099-00 の変更案 4 つを、株式会社カネコの A4 図面書式の PDF (2 ページ) に出力する。
1 ページ目が案1・案2、2 ページ目が案3・案4。

元の資料: 得意先図面 B1099-00 BALL_STUD_BOLT (SUS304 JIS 引抜丸棒コールド材、脱脂、尺度 2/1)。
依頼の変更:
- φ11 部分の小判カット (二面幅 10 0/-0.1) をなくす。
- 案1: 球体部分を円筒に変え、先端側にマイナス溝を設ける。
- 案2: 球体部分の先端側だけを円筒に変え、先端側にマイナス溝を設ける。
形の寸法は元図の線の座標から読んだ (座面を x=0、先端側を負とする)。
こちらで決めた値 (要確認):
- 円筒の径は元の球と同じ φ10 0/-0.1。全長 22.6 (座面から先端) は変えない。
- 案1の円筒の長さは 8。首の R2 は円筒の端面とテーパに接する形にした。
- 案2の円筒は球の中心から先端まで (長さ 4.5)。首側の半球と首の形は元図のまま。
- マイナス溝は幅 1.6 × 深さ 2 (元図に指定がないので決めた値)。
- 案3・案4: 案1・案2 からマイナス溝をなくし、φ11 と φ10 のつばを二面幅 10 の六角形にした
  さらに後の指示で、先端の円筒も二面幅 10 の六角形にした (案4 の半球 Sφ10 は丸のまま)。
  六角は対角 11.5 の角を残し、両端を 30° 面取り。二面幅の公差は元の小判の 0/-0.1 を引き継いだ。
  丸棒 φ11 からは作れないので、材料は二面幅 10 の六角引抜棒とした。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import (Sheet, arrow, hdim, leader, load_template, fill_title,  # noqa: E402
                    render, text_width, tol_text, vdim)

THICK, THIN = 6, 1
S = 3.0                       # 尺度 3/1
TIP = -22.6                   # 先端面
C = -18.1                     # 元の球の中心
RS = 5.0                      # 球の半径 = 円筒の半径
N, T = 1.6, 2.0               # マイナス溝の幅と深さ
XC1 = TIP + 8.0               # 案1の円筒の首側の端面
HS = 10.0                     # 六角の二面幅
RE = HS / math.sqrt(3)        # 六角の対角の半径
T30 = math.tan(math.radians(30))
TAN5 = math.tan(math.radians(5))
S5, C5 = math.sin(math.radians(5)), math.cos(math.radians(5))
X0 = 0.0                      # 座面の用紙上の位置
HX = -112.0                   # 頭部側から見た図の中心
FS = 3.5                      # 寸法の文字の大きさ

TITLE = {"品番": "B1099-00", "図番": "", "得意先": "", "品名": "BALL_STUD_BOLT",
         "尺度": "3/1", "材質": "SUS304", "表面処理": "脱脂"}


def taper_r(x):
    """首のテーパ (5°) の半径。"""
    return 2.42 + (x + 12.49) * TAN5


def fillet(cx):
    """首のテーパに上から接する R2 の中心と接点 (中心の x から)。"""
    cy = taper_r(cx) + 2.0 / C5
    return (cx, cy), (cx + 2.0 * S5, cy - 2.0 * C5)


def arc_pts(cx, cy, r, a0, a1, n=18):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def chamfer(r):
    """六角の 30° 面取りが、軸から r の位置で端面から引っ込む量。"""
    return (r - HS / 2) * T30


def hex_part(sh, P, x1, x2):
    """x1 から x2 の六角部 (対角を上下に向けて、3 面が見える向き)。"""
    a, h = chamfer(RE), HS / 2
    for sg in (1, -1):
        for p, q in (((x1, h), (x1 + a, RE)), ((x1 + a, RE), (x2 - a, RE)), ((x2 - a, RE), (x2, h)),
                     ((x1 + a, RE / 2), (x2 - a, RE / 2))):
            sh.line(*P(p[0], sg * p[1]), *P(q[0], sg * q[1]), THICK)
    us = [-RE / 2 + RE * i / 24 for i in range(25)]
    faces = [[(u, chamfer(math.hypot(h, u))) for u in us]]                 # 正面の面
    side = [(h * math.sin(math.radians(60)) + u / 2, chamfer(math.hypot(h, u))) for u in us]
    faces += [side, [(-y, c) for y, c in side]]                             # 両側の面
    for pts in faces:
        for (y1, c1), (y2, c2) in zip(pts, pts[1:]):
            sh.line(*P(x1 + c1, y1), *P(x1 + c2, y2), THICK)
            sh.line(*P(x2 - c1, y1), *P(x2 - c2, y2), THICK)


def draw_front(sh, Y0, plan):
    base, hexed = (plan - 1) % 2 + 1, plan >= 3
    def P(x, y):
        return X0 + S * x, Y0 + S * y

    def both(pts, pen=THICK):
        for sg in (1, -1):
            for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
                sh.line(*P(x1, sg * y1), *P(x2, sg * y2), pen)

    def face(x, r):
        sh.line(*P(x, -r), *P(x, r), THICK)

    # ---- 先端側 (案ごとに違う) と首
    hn = N / 2
    if hexed:
        face(TIP, RS)                                     # 先端面
    else:
        both([(TIP, hn), (TIP, RS)])                      # 先端面
        both([(TIP, hn), (TIP + T, hn)])                  # 溝の側面
        face(TIP + T, hn)                                 # 溝の底
    (fx, fy), (ftx, fty) = fillet(-9.0)               # 座面側の R2
    if base == 1:
        (bx, by), (btx, bty) = fillet(XC1 + 2.0)
        if hexed:
            hex_part(sh, P, TIP, XC1)                 # 先端の六角
        else:
            both([(TIP, RS), (XC1, RS), (XC1, by)])
        face(XC1, RS)
        both(arc_pts(bx, by, 2.0, 180, 275))
    else:
        (bx, by), (btx, bty) = (-12.664, 4.412), (-12.49, 2.42)     # 元図の R2
        jx, jy = C + RS * (bx - C) / 7.0, RS * by / 7.0             # 球と R2 の接点
        a_j = math.degrees(math.atan2(jy, jx - C))
        if hexed:
            hex_part(sh, P, TIP, C)                   # 先端の六角
        else:
            both([(TIP, RS), (C, RS)])
        both(arc_pts(C, 0.0, RS, 90, a_j))
        face(C, RS)                                   # 円筒と半球の境
        face(jx, jy)
        a0 = math.degrees(math.atan2(jy - by, jx - bx)) % 360
        both(arc_pts(bx, by, 2.0, a0, 275))
    face(btx, bty)
    both([(btx, bty), (ftx, fty)])                    # テーパ
    face(ftx, fty)
    both(arc_pts(fx, fy, 2.0, 275, 360))
    both([(-7.0, fy), (-7.0, 5.0)])

    # ---- つば (案1・2 は φ11 と φ10、案3・4 は六角)、溝、ねじ
    if hexed:
        hex_part(sh, P, -7.0, -4.5)
        hex_part(sh, P, -2.0, 0.0)
        both([(-4.5, 5.0), (-4.5, 4.0)])
        both(arc_pts(-3.5, 4.0, 1.0, 180, 270))
        both([(-3.5, 3.0), (-3.0, 3.0)])
        both(arc_pts(-3.0, 4.0, 1.0, 270, 360))
        both([(-2.0, 4.0), (-2.0, 5.0)])
        both([(0.0, 5.0), (0.0, 2.4), (1.0, 2.4), (1.0, 3.0), (6.0, 3.0), (6.5, 2.5)])
        both([(1.0, 2.46), (6.5, 2.46)], THIN)
        for x, r in ((-7.0, 5.0), (-4.5, 5.0), (-3.5, 3.0), (-3.0, 3.0), (-2.0, 5.0), (0.0, 5.0),
                     (1.0, 3.0), (6.0, 3.0), (6.5, 2.5)):
            face(x, r)
        sh.line(*P(TIP - 1.0, 0), *P(7.5, 0), THIN, 6)
        return P
    both(arc_pts(-6.5, 5.0, 0.5, 180, 90))
    both([(-6.5, 5.5), (-5.0, 5.5)])
    both(arc_pts(-5.0, 5.0, 0.5, 90, 0))
    both([(-4.5, 5.0), (-4.5, 4.0)])
    both(arc_pts(-3.5, 4.0, 1.0, 180, 270))
    both([(-3.5, 3.0), (-3.0, 3.0)])
    both(arc_pts(-3.0, 4.0, 1.0, 270, 360))
    both([(-2.0, 4.0), (-2.0, 4.5)])
    both(arc_pts(-1.5, 4.5, 0.5, 180, 90))
    both([(-1.5, 5.0), (0.0, 5.0), (0.0, 2.4), (1.0, 2.4), (1.0, 3.0), (6.0, 3.0), (6.5, 2.5)])
    both([(1.0, 2.46), (6.5, 2.46)], THIN)            # ねじの谷の径
    for x, r in ((-7.0, 5.0), (-6.5, 5.5), (-5.0, 5.5), (-4.5, 5.0), (-3.5, 3.0), (-3.0, 3.0),
                 (-2.0, 4.5), (-1.5, 5.0), (0.0, 5.0), (1.0, 3.0), (6.0, 3.0), (6.5, 2.5)):
        face(x, r)
    sh.line(*P(TIP - 1.0, 0), *P(7.5, 0), THIN, 6)
    return P


def draw_end(sh, Y0):
    """先端側から見た図 (溝は横向き)。外側が φ11 のつば、内側が φ10。"""
    hn = N / 2
    sh.circle(HX, Y0, S * 5.5, THICK)
    sh.circle(HX, Y0, S * RS, THICK)
    xe = math.sqrt(RS * RS - hn * hn)
    for sg in (1, -1):
        sh.line(HX - S * xe, Y0 + sg * S * hn, HX + S * xe, Y0 + sg * S * hn, THICK)
    sh.line(HX - S * 5.5 - 2, Y0, HX + S * 5.5 + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - S * 5.5 - 3, HX, Y0 + S * 5.5 + 3, THIN, 6)
    # 溝の幅 (左側に寸法。矢印は外側から)
    x = HX - S * 5.5 - 4.0
    for sg in (1, -1):
        sh.line(HX - S * xe - 1.0, Y0 + sg * S * hn, x - 1.5, Y0 + sg * S * hn)
    sh.line(x, Y0 - S * hn - 4.0, x, Y0 + S * hn + 10.0)
    arrow(sh, x, Y0 - S * hn, 0, 1)
    arrow(sh, x, Y0 + S * hn, 0, -1)
    sh.text(x - 1.0, Y0 + S * hn + 3.5, f"{N:g}", FS, ang=90)


def draw_end_hex(sh, Y0):
    """先端側から見た図 (案3・4)。六角と、内側の φ10 (面取りの円)。"""
    r, h = S * RE, S * HS / 2
    pts = [(HX + r * math.cos(math.radians(a)), Y0 + r * math.sin(math.radians(a)))
           for a in range(30, 391, 60)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, THICK)
    sh.circle(HX, Y0, S * RS, THICK)
    sh.line(HX - h - 3, Y0, HX + h + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - r - 2, HX, Y0 + r + 2, THIN, 6)
    # 対角 (左側。参考寸法)
    vdim(sh, Y0 - r, Y0 + r, HX - h - 5.0, HX - 1.0, HX - 1.0, f"({2 * RE:.1f})", FS)
    # 二面幅 (下側)
    y = Y0 - 26.0
    hdim(sh, HX - h, HX + h, y, Y0 - r / 2, Y0 - r / 2, "", FS)
    label = f"二面幅{HS:g}"
    w = text_width(label, FS, 0.5)
    x = HX - (w + 1.0 + text_width("-0.1", 2.5, 0.5)) / 2
    sh.text(x, y + 1.0, label, FS)
    sh.text(x + w + 1.0, y + 3.4, "0", 2.5)
    sh.text(x + w + 1.0, y + 0.6, "-0.1", 2.5)


def dims(sh, P, Y0, plan):
    base, hexed = (plan - 1) % 2 + 1, plan >= 3
    def h(x1, x2, row, r1, r2, label, outside=False):
        y = Y0 + 20.0 + 5.5 * row
        hdim(sh, P(x1, 0)[0], P(x2, 0)[0], y, P(x1, r1)[1], P(x2, r2)[1], label, FS, outside)

    # 上側の長さ寸法
    if not hexed:
        h(TIP, TIP + T, 0, RS, N / 2, f"{T:g}")
    h(-2.0, 0.0, 0, 4.5, 5.0, "2")
    h(0.0, 1.0, 0, 5.0, 3.0, "", outside=True)
    sh.text(P(1.0, 0)[0] + 7.0, Y0 + 20.8, "1", FS)
    h(-4.5, 0.0, 1, 5.0, 5.0, "4.5")
    h(-7.0, 0.0, 2, 5.5, 5.0, "7")
    if base == 1:
        h(TIP, XC1, 2, RS, RS, "8")
        top = 3
    else:
        h(TIP, C, 3, RS, RS, "(4.5)")
        h(C, 0.0, 3, RS, 5.0, "18.1")
        top = 4
    h(TIP, 0.0, top, RS, 5.0, "22.6")
    h(0.0, 6.5, top, 5.0, 2.5, "6.5")

    # 左側: 首の径 φ5.8 (内側) と円筒の径 (外側)。φ5.8 はテーパを x=-7 まで延ばした位置の径
    xl = P(TIP, 0)[0]
    r58 = 2.9
    for sg in (1, -1):
        sh.line(*P(-8.826, sg * 2.741), *P(-7.0, sg * r58))     # テーパの延長
    vdim(sh, Y0 - S * r58, Y0 + S * r58, xl - 6.0, P(-7.0, 0)[0], P(-7.0, 0)[0], "φ5.8", FS)
    if not hexed:                                                 # 六角は二面幅で指示する
        x = xl - 16.0
        for sg in (1, -1):
            sh.line(xl - 1.0, Y0 + sg * S * RS, x - 1.5, Y0 + sg * S * RS)
        sh.line(x, Y0 - S * RS, x, Y0 + S * RS)
        arrow(sh, x, Y0 - S * RS, 0, -1)
        arrow(sh, x, Y0 + S * RS, 0, 1)
        main = f"φ{2 * RS:g}"
        w = text_width(main, FS, 0.5) + 0.8 + text_width("-0.1", 2.5, 0.5)
        tol_text(sh, x - 1.0, Y0 - w / 2, main, "0", "-0.1", FS, 2.5)
    leader(sh, *P(-10.5, taper_r(-10.5)), P(-13.2, 0)[0], Y0 + 13.5, "片側5°", size=FS)

    # 右側: ねじと径
    def v(r, x, fx, label):
        vdim(sh, Y0 - S * r, Y0 + S * r, x, P(fx, 0)[0], P(fx, 0)[0], label, FS)

    xr = P(6.5, 0)[0]
    v(3.0, xr + 9.0, 6.0, "M6")
    if not hexed:
        v(5.0, xr + 18.0, 0.0, "φ10")
        v(5.5, xr + 27.0, -5.0, "φ11")
    leader(sh, *P(0.5, 2.4), P(2.5, 0)[0], Y0 + 10.0, "逃げφ4.8", size=3.0)

    # 下側の引出線
    yb = Y0 - 22.0
    leader(sh, *P(-8.0, -3.0), P(-9.5 if hexed else -12.0, 0)[0], yb + 2.0, "2×R2", size=FS, side="L")
    edge = "6×30°面取り" if hexed else "3×R0.5"
    tx, ty = P(-7.0 + chamfer(5.4), -5.4) if hexed else P(-6.85, -5.35)
    leader(sh, tx, ty, P(-7.5, 0)[0], yb - (3.2 if hexed else 2.0), edge, size=FS, side="L")
    leader(sh, *P(-3.25, -3.0), P(-1.0, 0)[0], yb, "φ6 (隅 2×R任意)", size=FS, side="R")
    if base == 2:
        a = math.radians(298)
        tx, ty = P(C + RS * math.cos(a), RS * math.sin(a))
        ex, ey = P(-19.5, 0)[0], yb - (2.0 if hexed else 0.0)
        label = "Sφ10"
        w = text_width(label, FS, 0.5)
        wt = text_width("-0.1", 2.5, 0.5)
        x0 = ex - w - wt - 3.0
        sh.line(tx, ty, ex, ey)
        sh.line(x0, ey, ex, ey)
        arrow(sh, tx, ty, tx - ex, ty - ey)
        sh.text(x0 + 0.5, ey + 1.0, label, FS)
        sh.text(x0 + w + 1.5, ey + 3.4, "0", 2.5)
        sh.text(x0 + w + 1.5, ey + 0.6, "-0.1", 2.5)


def draw(sh, plans):
    for plan, Y0 in zip(plans, (47.0, -25.0)):
        P = draw_front(sh, Y0, plan)
        (draw_end_hex if plan >= 3 else draw_end)(sh, Y0)
        dims(sh, P, Y0, plan)
        sh.text(-137.0, Y0 + 34.0, f"案{plan}", 6.0)

    material = ("6. 材料は二面幅10の六角引抜棒。" if plans[0] >= 3
                else "6. 材料は JIS 引抜丸棒コールド材。")
    x, y = 62.0, 58.0
    sh.text(x, y, "注記", 3.5)
    for i, s in enumerate(["1. 指示なき寸法は元図 B1099-00 の", "   3D データによる。",
                           "2. 指示なき内角は R0.2 以内とする。", "3. 指示なき稜線は糸面取りとする。",
                           "4. 指示なき公差は JIS B 0405-m", "   (普通公差中級) による。",
                           "5. 表面粗さは Ra3.2 とする。", material]):
        sh.text(x + 1.0, y - 6.0 - 4.8 * i, s, 3.0)
    if plans[0] >= 3:
        sh.text(x + 1.0, y - 6.0 - 4.8 * 8, "7. 六角部3か所は同じ二面幅とする。", 3.0)


def main(out):
    sheets = []
    for plans in ((1, 2), (3, 4)):
        sh = Sheet()
        load_template(sh)
        fill_title(sh, TITLE)
        draw(sh, plans)
        sheets.append(sh)
    path = os.path.join(out, f"{TITLE['品番']}.pdf")
    render(sheets, path, TITLE["品番"])
    print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
