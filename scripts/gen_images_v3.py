#!/usr/bin/env python3
"""X 长文章《你随手做的 AI 小工具，现在能被人一键抄走了》封面与配图，中英文各一套，v3 体系。

复用 llm-ui-smells 篇 gen_images.py 的排版骨架与校验函数；配色、底图、文案全部换成本期。

- 照片满幅铺满整张，文字直接坐照片上，无实色面板、无对切、无接缝。
- 可读性：重裁（文字区落照片空处）＋方向性暗罩（满强度覆盖文字块再渐隐，
  渐隐区无文字）＋近黑双色调（底 #131316）＋ 3-5% 颗粒。
- 同一期一套配色：底 #131316（近黑墨色）、字 #F5F2EA（纸白）、强调色珊瑚
  #D97757（Claude 品牌珊瑚，单一 deliberate accent，全期唯一彩色）。
- 不写期数、日期；配图不标序号。
- 尺寸：封面 1276x544、543x544，配图 1080x608；照片页面一律 JPG。
- 底图：Wikimedia Commons 实拍（CC0／CC BY／CC BY-SA），中英文共用同一套；
  授权与作者见 素材/底图原图/图片来源.md；署名不压进图里。
- 图注文案一字不差取自 素材/配图清单.md；引文逐项对过成稿 发布稿.md 与
  素材/核实事实简报.md：Kudos Garden、7,000+、Make your own、
  "We haven't verified everything these artifacts do"、Install as app、
  300 万+、12 月 11 日、三档权限、免费版／Team／Enterprise。
- 英文标题为成稿最终推荐标题：Your One-Sentence Tool Now Has an App Store — and Anyone Can Copy It
  （发布稿_EN.md）；英文配图标题行与成稿各节标题逐一对过。
- §09 反对的判断不配图（与 llm-ui-smells 篇 §09 相同做法）；9 张配图对应导语＋§01–§08。
- 暗罩 amax 245（与上篇同值；珊瑚 #D97757 比朱红亮，245 下最差珊瑚对比度预计 ≥5.5:1）。
- f1 底图有一位背对镜头的女士（无正脸），文字压在其深色背部区域；f4 印刷机背景有
  "DC Books" 小招牌、f6 香港霓虹有中文店招与 ATM 字样，双色调后弱化为纹理，见配图清单披露。
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = os.path.expanduser("~/workspace/goals/x-long-article-claude-explore/files")
SRC = os.path.join(BASE, "素材/底图原图")
LOG = os.path.join(BASE, "素材/work/contrast_log.txt")
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
FONT_R = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"

def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_B if bold else FONT_R, size)
    except Exception:
        return ImageFont.load_default()

ACCENT = (217, 119, 87)    # #D97757 Claude 珊瑚（单一 deliberate accent）
WHITE = (245, 242, 234)    # #F5F2EA 纸白
DARK = (19, 19, 22)        # #131316 近黑墨色
GRAD = (19, 19, 22)

def cover_crop(im, tw, th, fx=0.5, fy=0.5, zoom=1.0, flip=False):
    if flip:
        im = ImageOps.mirror(im)
    w, h = im.size
    if zoom < 1.0:
        cw0 = int(w * zoom)
        cx = min(max(int(fx * w), cw0 // 2), w - cw0 // 2)
        im = im.crop((cx - cw0 // 2, 0, cx + cw0 // 2, h))
        w, h = im.size
    target = tw / th
    if w / h > target:
        cw, ch = int(h * target), h
    else:
        cw, ch = w, int(w / target)
    cx = min(max(int(fx * w), cw // 2), w - cw // 2)
    cy = min(max(int(fy * h), ch // 2), h - ch // 2)
    return im.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2)).resize((tw, th), Image.LANCZOS)

def duotone(im):
    g = ImageOps.autocontrast(im.convert("L"), cutoff=1)
    return ImageOps.colorize(g, black=DARK, white=WHITE,
                             mid=(128, 122, 116)).convert("RGB")

def prep(src, tw, th, fx=0.5, fy=0.5, zoom=1.0, flip=False, crop_box=None):
    im = Image.open(src)
    if crop_box is not None:
        w, h = im.size
        im = im.crop((int(w * crop_box[0]), int(h * crop_box[1]),
                      int(w * crop_box[2]), int(h * crop_box[3])))
    return duotone(cover_crop(im, tw, th, fx, fy, zoom, flip))

def side_gradient(img, amax=225, hold=0.46, end=0.60, direction="left"):
    w, h = img.size
    alpha = Image.new("L", (w, h), 0)
    if direction == "left":
        n = int(w * end)
        t = np.linspace(0, 1, n)
        a = np.where(t <= hold / end, amax,
                     amax * (1 - (t - hold / end) / (1 - hold / end)) ** 1.5)
        grad = np.tile(a.astype(np.uint8)[None, :], (h, 1))
        alpha.paste(Image.fromarray(grad), (0, 0))
    elif direction == "right":
        n = int(w * end)
        t = np.linspace(0, 1, n)
        a = np.where(t >= 1 - hold / end, amax,
                     amax * (1 - ((1 - hold / end) - t) / (1 - hold / end)) ** 1.5)
        grad = np.tile(a.astype(np.uint8)[None, :], (h, 1))
        alpha.paste(Image.fromarray(grad), (w - n, 0))
    else:  # bottom
        n = int(h * end)
        a = np.zeros(n, dtype=np.uint8)
        hold_n = int(n * hold / end)
        a[-hold_n:] = amax
        fade = np.linspace(0, 1, n - hold_n)
        a[:n - hold_n] = (amax * fade ** 1.5).astype(np.uint8)
        grad = np.tile(a[:, None], (1, w))
        alpha.paste(Image.fromarray(grad), (0, h - n))
    solid = Image.new("RGBA", (w, h), GRAD + (255,))
    img.paste(Image.composite(solid, img.convert("RGBA"), alpha), (0, 0))
    return img

def grain(img, sigma=9):
    arr = np.asarray(img).astype(np.int16)
    arr += np.random.normal(0, sigma, arr.shape).astype(np.int16)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def tracked(d, x, y, text, fnt, fill, tracking=0):
    cx = x
    for ch in text:
        d.text((cx, y), ch, font=fnt, fill=fill)
        cx += fnt.getlength(ch) + tracking
    return cx

def wrap(text, fnt, max_w):
    ascii_ratio = sum(1 for c in text if ord(c) < 128) / max(len(text), 1)
    if ascii_ratio > 0.6 and " " in text:
        lines, cur = [], ""
        for w in text.split(" "):
            cand = (cur + " " + w).strip()
            if fnt.getlength(cand) <= max_w:
                cur = cand
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines
    lines, cur = [], ""
    for ch in text:
        if fnt.getlength(cur + ch) <= max_w:
            cur += ch
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines

def wrap_widths(text, fnt, widths):
    ascii_ratio = sum(1 for c in text if ord(c) < 128) / max(len(text), 1)
    if ascii_ratio > 0.6 and " " in text:
        units = text.split(" ")
        joiner = " "
    else:
        units = list(text)
        joiner = ""
    lines, cur, li = [], "", 0
    for u in units:
        cand = (cur + joiner + u).strip() if cur else u
        limit = widths[min(li, len(widths) - 1)]
        if fnt.getlength(cand) <= limit:
            cur = cand
        else:
            if cur:
                lines.append(cur)
                li += 1
            cur = u
    if cur:
        lines.append(cur)
    return lines

def fit_size(text, base, min_size, max_w, bold=True):
    size = base
    while size > min_size and font(size, bold).getlength(text) > max_w:
        size -= 1
    return size

def contrast(fg, bg):
    def lum(c):
        def f(v):
            v /= 255
            return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, b = (f(v) for v in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b
    l1, l2 = sorted((lum(fg), lum(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)

def check(img, name, box):
    px = img.load()
    x0, x1, y0, y1 = box
    worst_w = worst_m = 99.0
    means = []
    for cy in range(y0, y1, 60):
        for cx in range(x0, x1, 120):
            rs = gs = bs = n = 0
            for x in range(cx, min(cx + 120, x1), 17):
                for y in range(cy, min(cy + 60, y1), 15):
                    r, g, b = px[x, y][:3]
                    rs, gs, bs, n = rs + r, gs + g, bs + b, n + 1
            bg = (rs // n, gs // n, bs // n)
            means.append(bg)
            worst_w = min(worst_w, contrast(WHITE, bg))
            worst_m = min(worst_m, contrast(ACCENT, bg))
    m = tuple(sum(c[i] for c in means) // len(means) for i in range(3))
    line = (f"  [check] {name}: zone mean {m} | worst white {worst_w:.1f}:1 "
            f"worst accent {worst_m:.1f}:1")
    print(line)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")
    return worst_w, worst_m

X0 = 64

def table_figure(path, src, line1, line2, rows, fx=0.5, fy=0.5, amax=245,
                 hold=0.60, end=0.74, crop_box=None, side="left", flip=False):
    """Title (<=2 lines) + accent rule + rows (label accent bold, value white).
    side='right': text block on the right (fig 08, clipboard sits on the left)."""
    W, H = 1080, 608
    MAXW = 560
    img = prep(src, W, H, fx, fy, crop_box=crop_box, flip=flip)
    side_gradient(img, amax=amax, hold=hold, end=end,
                  direction="left" if side == "left" else "right")
    lines = [line1] + ([line2] if line2 else [])
    tsize = min(fit_size(t, 44, 30, MAXW) for t in lines)
    tf = font(tsize)
    tw = max(tf.getlength(t) for t in lines)
    rf = font(20, bold=True)
    vf = font(20, bold=False)
    laid = []
    maxw = tw
    for label, val in rows:
        if label is None:
            ls = wrap(val, vf, MAXW)
            laid.append((None, ls))
            maxw = max(maxw, max(vf.getlength(t) for t in ls))
        else:
            pref = label + "  "
            pw = rf.getlength(pref)
            segs = wrap_widths(val, vf, [MAXW - pw, MAXW])
            laid.append((label, segs))
            w0 = pw + (vf.getlength(segs[0]) if segs else 0)
            w_rest = max((vf.getlength(s) for s in segs[1:]), default=0)
            maxw = max(maxw, w0, w_rest)
    top = 52
    n_title = len(lines)
    rule_y = top + n_title * 56 + 14
    row_y = rule_y + 20
    n_lines = sum(len(v) for _, v in laid)
    bottom = row_y + n_lines * 29 + (len(laid) - 1) * 8
    TX = X0 if side == "left" else int(W - X0 - maxw)
    x1 = int(TX + maxw) + 8
    check(img, os.path.basename(path), (TX, min(x1, W - 8), 44, min(bottom + 8, H - 8)))
    d = ImageDraw.Draw(img, "RGBA")
    y = top
    d.text((TX, y), line1, font=tf, fill=WHITE + (255,))
    if line2:
        d.text((TX, y + 56), line2, font=tf, fill=ACCENT + (255,))
    d.line([(TX, rule_y), (TX + 72, rule_y)], fill=ACCENT + (255,), width=1)
    ly = row_y
    for label, segs in laid:
        if label is None:
            for s in segs:
                d.text((TX, ly), s, font=vf, fill=WHITE + (205,))
                ly += 29
        else:
            d.text((TX, ly), label, font=rf, fill=ACCENT + (255,))
            lx = TX + rf.getlength(label + "  ")
            for i, s in enumerate(segs):
                d.text((lx if i == 0 else TX, ly), s, font=vf, fill=WHITE + (215,))
                ly += 29
        ly += 8
    img = grain(img)
    img.save(path, "JPEG", quality=88)
    print(f"  [render] {os.path.basename(path)}: title {tsize}px, "
          f"{n_lines} row line(s), bottom {bottom}, side {side}")

def cover_wide(path, src, lines, sub, fx=0.5, fy=0.5, amax=245,
               hold=0.54, end=0.68, sub_size=28):
    """lines: 2-3 title lines; last line accent, the rest white."""
    W, H = 1276, 544
    MAXW = 700
    img = prep(src, W, H, fx, fy)
    side_gradient(img, amax=amax, hold=hold, end=end, direction="left")
    base = 60 if len(lines) == 2 else 46
    tsize = min(fit_size(t, base, 32, MAXW) for t in lines)
    tf = font(tsize)
    sf = font(sub_size, bold=False)
    ws = sf.getlength(sub)
    x1 = int(64 + max([tf.getlength(t) for t in lines] + [ws])) + 8
    lh = 72 if len(lines) == 2 else 54
    top = 100 if len(lines) == 2 else 84
    check(img, os.path.basename(path), (60, min(x1, W - 8), 50, 340))
    d = ImageDraw.Draw(img, "RGBA")
    for i, t in enumerate(lines):
        fill = ACCENT + (255,) if i == len(lines) - 1 else WHITE + (255,)
        d.text((60, top + i * lh), t, font=tf, fill=fill)
    rule_y = top + len(lines) * lh + 8
    d.line([(64, rule_y), (136, rule_y)], fill=ACCENT + (255,), width=1)
    d.text((64, rule_y + 18), sub, font=sf, fill=WHITE + (200,))
    img = grain(img)
    img.save(path, "JPEG", quality=88)
    print(f"  [render] {os.path.basename(path)}: title {tsize}px x{len(lines)}")

def cover_square(path, src, lines, tag, fx=0.5, fy=0.5, amax=245,
                 hold=0.58, end=0.66):
    """lines: 2-3 title lines, bottom gradient; last line accent."""
    W, H = 543, 544
    MAXW = 430
    img = prep(src, W, H, fx, fy)
    side_gradient(img, amax=amax, hold=hold, end=end, direction="bottom")
    base = 40 if len(lines) == 2 else 32
    tsize = min(fit_size(t, base, 26, MAXW) for t in lines)
    tf = font(tsize)
    w1 = max(tf.getlength(t) for t in lines)
    x1 = int(40 + w1) + 8
    lh = 50 if len(lines) == 2 else 46
    rule_y = 296 if len(lines) == 2 else 252
    top = rule_y + 14
    check(img, os.path.basename(path), (40, min(x1, W - 8), rule_y - 6, 520))
    d = ImageDraw.Draw(img, "RGBA")
    d.line([(40, rule_y), (112, rule_y)], fill=ACCENT + (255,), width=1)
    for i, t in enumerate(lines):
        fill = ACCENT + (255,) if i == len(lines) - 1 else WHITE + (255,)
        d.text((40, top + i * lh), t, font=tf, fill=fill)
    tracked(d, 40, top + len(lines) * lh + 12, tag, font(19, bold=False),
            WHITE + (190,), tracking=2)
    img = grain(img)
    img.save(path, "JPEG", quality=88)
    print(f"  [render] {os.path.basename(path)}: title {tsize}px x{len(lines)}")

# ---------------- 底图（来源与授权见 素材/底图原图/图片来源.md） ----------------
P = {
    "coverW": f"{SRC}/commons-coverW-spice_bazaar.jpg",
    "coverS": f"{SRC}/commons-coverS-tools_pliers.jpg",
    "f1": f"{SRC}/commons-f1-bookery_storefront.jpg",
    "f2": f"{SRC}/commons-f2-cafelia_storefront.jpg",
    "f3": f"{SRC}/commons-f3-spice_bazaar.jpg",
    "f4": f"{SRC}/commons-f4-printing_press.jpg",
    "f5": f"{SRC}/commons-f5-woodwork_hands.jpg",
    "f6": f"{SRC}/commons-f6-hk_neon.jpg",
    "f7": f"{SRC}/commons-f7-library_shelves.jpg",
    "f8": f"{SRC}/commons-f8-tools_drill.jpg",
    "f9": f"{SRC}/commons-f9-chess.jpg",
}

ZH = f"{BASE}/封面"
ZH_F = f"{BASE}/配图"
EN = f"{BASE}/封面_EN"
EN_F = f"{BASE}/配图_EN"
for d in (ZH, ZH_F, EN, EN_F):
    os.makedirs(d, exist_ok=True)
open(LOG, "w", encoding="utf-8").write(
    "对比度实测（渲染后实际像素采样，白字／强调色 vs 文字区底色；阈值 4.5:1）\n")

# ---------------- 中文封面 ----------------
cover_wide(f"{ZH}/封面_1276x544.jpg", P["coverW"],
           ["你随手做的 AI 小工具，", "现在能被人一键抄走了"],
           "一句话做的工具，现在有了应用商店",
           fx=0.5, fy=0.4, amax=245, hold=0.64, end=0.80)
cover_square(f"{ZH}/封面_543x544.jpg", P["coverS"],
             ["你随手做的", "AI 小工具，", "能被人一键抄走"],
             "一句话做的工具，有了应用商店", fx=0.45, fy=0.5)

# ---------------- 英文封面（成稿最终推荐标题：Your One-Sentence Tool Now Has an App Store — and Anyone Can Copy It） ----------------
cover_wide(f"{EN}/封面_1276x544.jpg", P["coverW"],
           ["Your One-Sentence Tool", "Now Has an App Store."],
           "CLAUDE EXPLORE · COPY IT WITH ONE CLICK",
           fx=0.5, fy=0.4, sub_size=24, amax=245, hold=0.64, end=0.80)
cover_square(f"{EN}/封面_543x544.jpg", P["coverS"],
             ["Your One-Sentence", "Tool Now Has", "an App Store."],
             "CLAUDE EXPLORE · ONE CLICK TO COPY", fx=0.45, fy=0.5)

# ---------------- 中文配图 ----------------
# 标题行与说明行一字不差取自 素材/配图清单.md；引文逐项对过成稿。
FIG_ZH = [
    ("01.jpg", "f1", "就是这家店", None,
     [("12 月 9 日", "Claude Explore 上线，beta"),
      (None, "一句话做的工具，现在能被人一键抄走")], dict(fx=0.5, fy=0.5,
       crop_box=(0.0, 0.30, 1.0, 0.72))),
    ("02.jpg", "f2", "这家店，昨天才开张", None,
     [("Explore page", "官方叫它 Explore page，不是应用商店"),
      (None, "公开画廊免登录就能逛，复制要一个 Claude 账号")], dict(fx=0.5, fy=0.5)),
    ("03.jpg", "f3", "逛一圈：店里现在有什么", None,
     [("Kudos Garden", "同事被表扬，Claude 就种一朵花"),
      ("7,000+", "Klaviyo 团队今年做的 artifacts")], dict(fx=0.5, fy=0.5)),
    ("04.jpg", "f4", "一键抄走，抄走的到底是什么", None,
     [("Make your own", "点一下，拿到私人副本再改"),
      ("Anthropic 原话", "没验证过这些东西都会干什么")], dict(fx=0.5, fy=0.45)),
    ("05.jpg", "f5", "真正关键的一步，其实在 11 月 24 日", None,
     [("Install as app", "artifact 装成 Mac／Windows 独立应用"),
      ("三档权限", "默认／应用权限／完全电脑访问")], dict(fx=0.5, fy=0.5)),
    ("06.jpg", "f6", "对照：OpenAI 的店，同一周正在关门", None,
     [("300 万+", "2024 年 1 月开张时已有的 GPTs"),
      ("12 月 11 日", "大部分 GPTs 停用，迁到 plugins")], dict(fx=0.5, fy=0.4)),
    ("07.jpg", "f7", "谁能逛，谁不能逛", None,
     [("免费版", "能逛公开画廊，能复制改"),
      ("Team／Enterprise", "公司内页；Enterprise 要管理员开")], dict(fx=0.5, fy=0.5)),
    ("08.jpg", "f8", "三步，今晚就抄一个回来", None,
     [("1 逛", "打开 claude.ai/explore，先找一个"),
      ("2 抄", "点 Make your own，先看它要什么权限"),
      ("3 改", "改成你的，再装成桌面应用")], dict(fx=0.5, fy=0.5)),
    ("09.jpg", "f9", "反对的判断", None,
     [("不是商店", "人工挑的展览，更像编辑推荐"),
      ("抄不等于会用", "坏了你修不了，因为你没写过它"),
      ("分发不是质量", "好工具还是少的")], dict(fx=0.5, fy=0.5)),
]
for name, key, l1, l2, rows, kw in FIG_ZH:
    table_figure(f"{ZH_F}/{name}", P[key], l1, l2, rows, **kw)

# ---------------- 英文配图 ----------------
FIG_EN = [
    ("01.jpg", "f1", "This is the store", None,
     [("December 9", "Claude Explore launches, in beta"),
      (None, "a tool built in one sentence, copied in one click")], dict(fx=0.5, fy=0.5,
       crop_box=(0.0, 0.30, 1.0, 0.72))),
    ("02.jpg", "f2", "The store opened yesterday", None,
     [("Explore page", "the official name, not “app store”"),
      (None, "browse free, no login; copying takes a Claude account")], dict(fx=0.5, fy=0.5)),
    ("03.jpg", "f3", "A walk through the shelves", None,
     [("Kudos Garden", "a shout-out in Slack plants a flower"),
      ("7,000+", "artifacts Klaviyo's teams made this year")], dict(fx=0.5, fy=0.5)),
    ("04.jpg", "f4", "One click to copy — but what", "are you copying?",
     [("Make your own", "one click, a private copy to adapt"),
      ("Anthropic's own words", "we haven't verified everything these artifacts do")], dict(fx=0.5, fy=0.45)),
    ("05.jpg", "f5", "The step that actually mattered", "came on November 24",
     [("Install as app", "artifacts become Mac / Windows apps"),
      ("Three permission tiers", "default / app permissions / full computer access")], dict(fx=0.5, fy=0.5)),
    ("06.jpg", "f6", "Meanwhile, OpenAI's store", "is closing this week",
     [("3 million+", "GPTs already built by January 2024"),
      ("December 11", "most GPTs stop working, moving to plugins")], dict(fx=0.5, fy=0.4)),
    ("07.jpg", "f7", "Who can browse, and who can't", None,
     [("Free plan", "browse the gallery, copy and adapt"),
      ("Team / Enterprise", "company pages; Enterprise needs an owner to switch it on")], dict(fx=0.5, fy=0.5)),
    ("08.jpg", "f8", "Three steps: copy one home tonight", None,
     [("1 Browse", "open claude.ai/explore, pick one"),
      ("2 Copy", "click Make your own, check what it wants first"),
      ("3 Adapt", "make it yours, then install it")], dict(fx=0.5, fy=0.5)),
    ("09.jpg", "f9", "The objections", None,
     [("Not a store", "a hand-picked exhibition, editors' picks"),
      ("Copying isn't knowing", "when it breaks, you can't fix it"),
      ("Distribution isn't quality", "good tools are still rare")], dict(fx=0.5, fy=0.5)),
]
for name, key, l1, l2, rows, kw in FIG_EN:
    table_figure(f"{EN_F}/{name}", P[key], l1, l2, rows, **kw)

print("done")
for root, _, files in os.walk(BASE):
    if "work" in root or "素材" in root:
        continue
    for f in sorted(files):
        if f.endswith(".jpg"):
            p = os.path.join(root, f)
            print(os.path.relpath(p, BASE), os.path.getsize(p))
