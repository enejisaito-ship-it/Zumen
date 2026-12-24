# -*- coding: utf-8 -*-
"""ホーローセット (棒先) M20×120 Z=15 (品番 TJ-003) の図面を、株式会社カネコの A4 図面書式で PDF に出力する。

元の資料: カネコの図面／規格【HS (棒先)】(A05030) の M20 の欄。
- P 2.5、dp 15.0〜14.57、df はほぼ谷の径、e 11.429 以上、s 10 (10.025〜10.175)、
  t は全長が 25 を超えるので (b) の 12 以上、ソケット側の面取りは 90°、棒先の斜面は約 45°、
  不完全ねじ部は 2P 以下、棒先の角はわずかな丸み。
依頼の指定: M20×120L、Z=15 (規格の長い棒先 10〜10.36 より長い)、材質 鉄材。
こちらで決めたこと (要確認): Z の公差は指定せず普通公差。ソケット底のきり先は 120°。
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kaneko import (Sheet, arrow, hdim, leader, load_template, fill_title,  # noqa: E402
                    render, text_width, tol_text, vdim)

THICK, THIN, HIDDEN = 6, 1, 2
D, P_ = 20.0, 2.5
D3 = D - 1.22687 * P_             # おねじの谷の径 (df)
L, Z, DP = 120.0, 15.0, 15.0
S_, T = 10.0, 12.0                # 六角穴の二面幅と深さ (最小)
E = S_ / math.sqrt(3) * 2         # 六角穴の対角
X0, Y0 = -40.0, 36.0              # ソケット側の端面の中心
HX = -88.0                        # ソケット側から見た図の中心
FS = 4.0

TITLE = {"品番": "TJ-003", "図番": "", "得意先": "", "品名": "ホーローセット(棒先)M20×120L Z=15",
         "尺度": "1/1", "材質": "鉄材"}


def P(x, y):
    return X0 + x, Y0 + y


def both(sh, pts, pen=THICK, style=1):
    for sg in (1, -1):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            sh.line(*P(x1, sg * y1), *P(x2, sg * y2), pen, style)


def face(sh, x, r, pen=THICK, style=1):
    sh.line(*P(x, -r), *P(x, r), pen, style)


def draw_front(sh):
    R, rf, rp, re = D / 2, D3 / 2, DP / 2, E / 2
    c1 = R - rf                        # ソケット側の面取り (90°) の長さ
    x2 = L - Z - (R - rp)              # 棒先の斜面 (45°) の始まり
    x3 = L - Z
    both(sh, [(0.0, rf), (c1, R), (x2, R), (x3, rp), (L, rp)])
    face(sh, 0.0, rf)
    face(sh, c1, R)
    face(sh, x2, R)
    face(sh, x3, rp)
    face(sh, L, rp)
    both(sh, [(0.0, rf), (x2 + (R - rf), rf)], THIN)          # ねじの谷の径
    both(sh, [(0.0, re), (T, re)], THIN, HIDDEN)              # 六角穴
    both(sh, [(0.0, re / 2), (T, re / 2)], THIN, HIDDEN)
    face(sh, T, re, THIN, HIDDEN)
    tip = T + (S_ / 2) / math.tan(math.radians(60))
    both(sh, [(T, S_ / 2), (tip, 0.0)], THIN, HIDDEN)
    sh.line(*P(-3.0, 0), *P(L + 3.0, 0), THIN, 6)


def draw_end(sh):
    sh.circle(HX, Y0, D / 2, THICK)
    sh.circle(HX, Y0, D3 / 2, THICK)
    pts = [(HX + E / 2 * math.cos(math.radians(a)), Y0 + E / 2 * math.sin(math.radians(a)))
           for a in range(30, 391, 60)]
    for p, q in zip(pts, pts[1:]):
        sh.line(*p, *q, THICK)
    sh.line(HX - D / 2 - 3, Y0, HX + D / 2 + 3, Y0, THIN, 6)
    sh.line(HX, Y0 - D / 2 - 3, HX, Y0 + D / 2 + 3, THIN, 6)


def dims(sh):
    R, rf, rp = D / 2, D3 / 2, DP / 2
    # ソケット側から見た図: 対角 (左) と二面幅 (下)
    vdim(sh, Y0 - E / 2, Y0 + E / 2, HX - R - 8.0, HX - 1.0, HX - 1.0, "", FS)
    sh.text(HX - R - 10.0, Y0, "11.43以上", FS, ang=90, align="C")
    y = Y0 - R - 11.0
    hdim(sh, HX - S_ / 2, HX + S_ / 2, y, Y0 - E / 4, Y0 - E / 4, "", FS)
    main = f"{S_:g}"
    w = text_width(main, FS, 0.5)
    x = HX - (w + 0.8 + text_width("+0.175", 2.5, 0.5)) / 2
    sh.text(x, y - FS - 1.0, main, FS)
    sh.text(x + w + 0.8, y - 3.2, "+0.175", 2.5)
    sh.text(x + w + 0.8, y - 6.4, "+0.025", 2.5)

    # 正面図
    y = Y0 + R + 9.0
    hdim(sh, P(0, 0)[0], P(T, 0)[0], y, P(0, rf)[1], P(T, E / 2)[1], "", FS)
    sh.line(P(T, 0)[0], y, P(T, 0)[0] + 2.0 + text_width(f"{T:g}以上", FS, 0.5), y)
    sh.text(P(T, 0)[0] + 2.0, y + 1.0, f"{T:g}以上", FS)
    y = Y0 - R - 9.0
    hdim(sh, P(L - Z, 0)[0], P(L, 0)[0], y, P(L - Z, -rp)[1], P(L, -rp)[1], f"{Z:g}", FS)
    hdim(sh, P(0, 0)[0], P(L, 0)[0], y - 10.0, P(0, -rf)[1], P(L, -rp)[1], f"{L:g}", FS)
    vdim(sh, Y0 - rf, Y0 + rf, P(0, 0)[0] - 9.0, P(0, 0)[0], P(0, 0)[0], "", FS)
    sh.text(P(0, 0)[0] - 11.0, Y0, f"(φ{D3:.1f})", FS, ang=90, align="C")

    x = P(L, 0)[0] + 11.0
    for sg in (1, -1):
        sh.line(P(L, 0)[0] + 1.0, Y0 + sg * rp, x + 1.5, Y0 + sg * rp)
    main = f"φ{DP:g}"
    w = text_width(main, FS, 0.5) + 0.8 + text_width("-0.43", 2.5, 0.5)
    sh.line(x, Y0 - rp, x, Y0 + rp + 2.5 + w)
    arrow(sh, x, Y0 - rp, 0, -1)
    arrow(sh, x, Y0 + rp, 0, 1)
    tol_text(sh, x - 1.0, Y0 + rp + 2.0, main, "0", "-0.43", FS, 2.5)

    c1 = R - rf
    leader(sh, *P(c1 / 2, rf + c1 / 2), P(-5.0, 0)[0], Y0 + R + 12.0, "90°面取り", size=FS, side="L")
    leader(sh, *P(55.0, R), P(62.0, 0)[0], Y0 + R + 9.0, f"M{D:g}×{P_:g}", size=4.5)
    x2 = L - Z - (R - rp)
    leader(sh, *P((x2 + L - Z) / 2, (R + rp) / 2), P(L - Z + 2.0, 0)[0], Y0 + R + 9.0,
           "約45°", size=FS)


def draw_notes(sh):
    sh.text(-130.0, -2.0, "注記", 4.0)
    for i, s in enumerate([f"1. ねじはメートル並目ねじ M{D:g}×{P_:g}。",
                           f"2. 不完全ねじ部は 2P ({2 * P_:g}) 以下。",
                           "3. 棒先の角 (2か所) にわずかな丸みを付ける。",
                           "4. 指示なき公差は JIS B 0405-m とする。",
                           "5. ( ) は参考寸法。"]):
        sh.text(-126.0, -9.0 - 5.5 * i, s, 3.5)


def main(out):
    sh = Sheet()
    load_template(sh)
    fill_title(sh, TITLE)
    draw_front(sh)
    draw_end(sh)
    dims(sh)
    draw_notes(sh)
    path = os.path.join(out, f"{TITLE['品番']}.pdf")
    render(sh, path, TITLE["品番"])
    print(path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
