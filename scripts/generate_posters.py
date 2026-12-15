#!/usr/bin/env python3
"""生成陕西联合数据海报（打印级）。

尺寸：A4（210×297mm）+ 四边 3mm 出血，300 DPI。
输出：PNG（出血版，含裁切线）、PDF（同尺寸，300 DPI）、缩略图与 index.json。
落点：默认 data/posters/（不入 git），由 union-api 只读挂载 /api/posters 提供下载。

用法：
  python3 scripts/generate_posters.py            # 生成到 data/posters
  python3 scripts/generate_posters.py --out DIR  # 指定输出目录
"""

import argparse
import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "data" / "posters"
CREST = ROOT / "frontend" / "public" / "media" / "identity" / "crest-current.webp"
FONT_PATH = "/usr/share/fonts/google-droid/DroidSansFallback.ttf"

CST = timezone(timedelta(hours=8))
DPI = 300
MM = DPI / 25.4
BLEED_MM = 3
TRIM_W_MM, TRIM_H_MM = 210, 297

BLEED = int(round(BLEED_MM * MM))
PAGE_W = int(round((TRIM_W_MM + 2 * BLEED_MM) * MM))
PAGE_H = int(round((TRIM_H_MM + 2 * BLEED_MM) * MM))
SAFE = int(round(13 * MM))
LEFT, RIGHT = BLEED + SAFE, PAGE_W - BLEED - SAFE
TOP, BOTTOM = BLEED + SAFE, PAGE_H - BLEED - SAFE

BASE = (11, 11, 15)
INK = (244, 241, 234)
MUTED = (168, 165, 157)
DIM = (122, 119, 112)
RED = (225, 29, 46)
GOLD = (232, 193, 111)
ORANGE = (238, 121, 81)
CARD = (22, 22, 30)
LINE = (58, 55, 60)

ACCENTS = {"gold": GOLD, "red": RED, "accent": ORANGE}

# 每条海报的内容均为站内已核实数据或公开报道，注明来源与核验状态。
POSTERS = [
    {
        "id": "transfer-duanyunzi",
        "kicker": "TRANSFER · 转会动态",
        "title": "段云子已跟训\n有望加盟陕西联合",
        "date": "2026-12-15",
        "category": "transfer",
        "category_label": "转会",
        "accent": "gold",
        "summary": "据懂球帝报道，1995 年出生的进攻型中场段云子已随队跟训，媒体消息称其「基本谈妥」加盟陕西联合，但截至发稿尚未见俱乐部正式官宣。",
        "facts": [
            "位置：中前卫 / 进攻型中场",
            "履历：随武汉三镇连夺中乙·中甲·中超冠军",
            "现状：跟训中，等待官宣",
        ],
        "source_name": "懂球帝",
        "source_url": "https://www.dongqiudi.com/articles/6758824.html",
        "source_note": "转会传闻，未官宣，请以俱乐部公告为准",
    },
    {
        "id": "event-football-expo",
        "kicker": "CLUB · 俱乐部活动",
        "title": "陕西联合成为西部首届\n足球产业博览会主办单位",
        "date": "2026-09-22",
        "category": "club",
        "category_label": "俱乐部",
        "accent": "red",
        "summary": "2026 中国西部首届足球产业博览会将于 12 月 18 日至 20 日在西安浐灞国际会展中心 3 号馆举行，陕西联合足球俱乐部为主办单位。规划展览面积约 1 万平方米，预计接待专业观众 1.5 万人次、大众观众 3 万人次以上。",
        "facts": [
            "时间：2026-12-18 至 12-20",
            "地点：西安浐灞国际会展中心 3 号馆",
            "主题：燃动赛事经济，筑梦足球振兴",
        ],
        "source_name": "新浪陕西",
        "source_url": "https://sx.sina.cn/city/2026-09-22/detail-inisspzm2157873.d.html",
        "source_note": "组委会正式官宣",
    },
    {
        "id": "season-2026-third",
        "kicker": "SEASON · 2026 赛季",
        "title": "2026 中甲季军\n西北狼站稳中甲",
        "date": "2026-11-08",
        "category": "honor",
        "category_label": "荣誉",
        "accent": "gold",
        "summary": "2026 赛季中甲联赛收官，陕西联合以 15 胜 6 平 9 负积 51 分位列第三。收官战主场 4:0 击败广西恒宸，38,798 名观众现场见证。",
        "facts": [
            "战绩：15 胜 6 平 9 负 · 积 51 分",
            "排名：2026 中甲第三名",
            "收官战：主场 4:0 广西恒宸",
            "现场观众：38,798 人",
        ],
        "source_name": "搜狐 · 阳光网",
        "source_url": "https://www.sohu.com/a/1098848029_119877",
        "source_note": "2026-11-08 报道",
    },
    {
        "id": "winter-training-2027",
        "kicker": "CLUB · 备战",
        "title": "一线队开启\n2027 赛季冬训",
        "date": "2026-12-11",
        "category": "club",
        "category_label": "俱乐部",
        "accent": "red",
        "summary": "12 月 11 日，陕西联合一线队在西安完成集结，开启 2027 赛季冬训。第一阶段以恢复调整为主，随后转赴广东进行下一阶段拉练，目标直指 2027 赛季冲超。",
        "facts": [
            "集结：2026-12-11 · 西安",
            "目标：2027 赛季冲超",
            "路线：西安恢复调整 → 广东拉练",
        ],
        "source_name": "懂球帝",
        "source_url": "https://www.dongqiudi.com/articles/6749034.html",
        "source_note": "2026-12-11 报道",
    },
    {
        "id": "membership-2026",
        "kicker": "FANS · 会员制",
        "title": "会员制第四年\n15,903 名会员同行",
        "date": "2026-11-04",
        "category": "fans",
        "category_label": "球迷",
        "accent": "accent",
        "summary": "陕西联合把会员制写进俱乐部章程。2026 年度会员通道于 2025 年 12 月 27 日开启、2026 年 11 月 4 日关闭，注册会员达 15,903 人，较 2025 年的 11,388 人净增 4,515 人。",
        "facts": [
            "2026 会员：15,903 人",
            "净增：+4,515 人",
            "球迷机构持股：约 35%",
        ],
        "source_name": "陕西联合数据站 · 球迷大会",
        "source_url": "https://union.mountainscene.top/fans",
        "source_note": "2026 年度会员通道关闭时数据",
    },
    {
        "id": "overseas-training",
        "kicker": "PLAYER · 球员动态",
        "title": "双线赴欧跟训\n年轻球员留洋淬炼",
        "date": "2026-12-03",
        "category": "player",
        "category_label": "球员",
        "accent": "red",
        "summary": "冬歇期，陕西联合多名年轻球员分赴欧洲跟训：栾毅、金文旭、郭五岳抵达荷兰邓伯什，钟文、魏志伟前往瑞士草蜢。俱乐部希望以高水平环境为年轻球员积累经验。",
        "facts": [
            "荷兰邓伯什：栾毅 · 金文旭 · 郭五岳",
            "瑞士草蜢：钟文 · 魏志伟",
            "目的：高水平环境历练",
        ],
        "source_name": "直播吧",
        "source_url": "https://news.zhibo8.com/zuqiu/2026-12-03/6b11812787ce9native.htm",
        "source_note": "跟训动态，持续跟进",
    },
]

_font_cache = {}


def font(size):
    key = int(size)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(FONT_PATH, key)
    return _font_cache[key]


def text_w(draw, text, f):
    return draw.textlength(text, font=f)


def wrap(draw, text, f, max_w):
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            if text_w(draw, cur + ch, f) <= max_w:
                cur += ch
            else:
                if cur:
                    lines.append(cur)
                cur = ch
        lines.append(cur)
    return lines


def radial_glow(size, center, radius, color, alpha):
    w, h = size
    sw, sh = max(1, w // 5), max(1, h // 5)
    layer = Image.new("L", (sw, sh), 0)
    d = ImageDraw.Draw(layer)
    cx, cy, r = center[0] // 5, center[1] // 5, max(1, radius // 5)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=alpha)
    layer = layer.filter(ImageFilter.GaussianBlur(max(1, r // 2)))
    layer = layer.resize((w, h), Image.BILINEAR)
    glow = Image.new("RGBA", (w, h), color + (0,))
    glow.putalpha(layer)
    return glow


def make_background(accent):
    page = Image.new("RGBA", (PAGE_W, PAGE_H), BASE + (255,))
    glows = [
        radial_glow((PAGE_W, PAGE_H), (int(PAGE_W * 0.86), int(PAGE_H * 0.04)), int(PAGE_W * 0.55), RED, 150),
        radial_glow((PAGE_W, PAGE_H), (int(PAGE_W * 0.05), int(PAGE_H * 0.62)), int(PAGE_W * 0.5), accent, 60),
        radial_glow((PAGE_W, PAGE_H), (int(PAGE_W * 0.7), int(PAGE_H * 0.98)), int(PAGE_W * 0.6), (30, 20, 60), 90),
    ]
    for g in glows:
        page = Image.alpha_composite(page, g)
    # 细网格纹理
    grid = Image.new("RGBA", (PAGE_W, PAGE_H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grid)
    step = int(22 * MM)
    for x in range(0, PAGE_W, step):
        gd.line([(x, 0), (x, PAGE_H)], fill=(255, 255, 255, 5), width=1)
    for y in range(0, PAGE_H, step):
        gd.line([(0, y), (PAGE_W, y)], fill=(255, 255, 255, 5), width=1)
    page = Image.alpha_composite(page, grid)
    return page.convert("RGB")


def draw_crop_marks(draw):
    c = (150, 148, 142)
    ln, gap = 30, 6
    corners = [
        (BLEED, BLEED, -1, -1),
        (PAGE_W - BLEED, BLEED, 1, -1),
        (BLEED, PAGE_H - BLEED, -1, 1),
        (PAGE_W - BLEED, PAGE_H - BLEED, 1, 1),
    ]
    for x, y, dx, dy in corners:
        ax = x - dx * gap
        ay = y - dy * gap
        draw.line([(ax, y), (ax - dx * ln, y)], fill=c, width=2)
        draw.line([(x, ay), (x, ay - dy * ln)], fill=c, width=2)


def draw_logo(draw, x, y, h, color):
    """YUJINGAI 山形标识 + 字标（viewBox 32 坐标）。"""
    s = h / 32.0
    pts = [(5, 24), (12, 11), (17, 18), (23, 7), (28, 24)]
    poly = [(x + px * s, y + py * s) for px, py in pts]
    draw.line(poly, fill=color, width=max(2, int(2.0 * s)), joint="curve")
    draw.line(
        [(x + 12 * s, y + 11 * s), (x + 15 * s, y + 24 * s), (x + 23 * s, y + 7 * s)],
        fill=color,
        width=max(1, int(1.0 * s)),
    )
    r = 2.5 * s
    cx, cy = x + 23 * s, y + 7 * s
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    # 字标，与标识垂直居中对齐
    f = font(int(h * 0.66))
    tx = x + 36 * s
    draw.text((tx, y + h * 0.52), "YUJINGAI", font=f, fill=color, anchor="lm")
    w = text_w(draw, "YUJINGAI", f)
    f2 = font(int(h * 0.5))
    draw.text((tx + w + 12, y + h * 0.54), "· 屿景", font=f2, fill=color, anchor="lm")


def truncate(draw, text, f, max_w):
    if text_w(draw, text, f) <= max_w:
        return text
    while text and text_w(draw, text + "…", f) > max_w:
        text = text[:-1]
    return text + "…"


def render(item):
    accent = ACCENTS.get(item.get("accent", "red"), RED)
    page = make_background(accent)
    draw = ImageDraw.Draw(page)

    # 页眉：队徽 + 俱乐部名
    head_h = int(50 * MM)
    text_x = LEFT
    if CREST.exists():
        try:
            crest = Image.open(CREST).convert("RGBA")
            ch = int(head_h * 0.9)
            cw = int(crest.width * ch / crest.height)
            crest = crest.resize((cw, ch), Image.LANCZOS)
            page.paste(crest, (LEFT, TOP - int(3 * MM)), crest)
            text_x = LEFT + cw + int(8 * MM)
        except Exception:
            pass

    draw.text((text_x, TOP), item["kicker"], font=font(int(7.6 * MM)), fill=accent, anchor="lm")
    draw.text(
        (text_x, TOP + int(16 * MM)),
        "陕西联合",
        font=font(int(21 * MM)),
        fill=INK,
        anchor="lm",
        stroke_width=2,
        stroke_fill=INK,
    )
    draw.text(
        (text_x, TOP + int(32 * MM)),
        "SHAANXI UNION FOOTBALL CLUB",
        font=font(int(5.4 * MM)),
        fill=MUTED,
        anchor="lm",
    )

    # 右上：分类胶囊 + 日期
    cat_text = item["category_label"]
    cf = font(int(7.6 * MM))
    pill_w = text_w(draw, cat_text, cf) + int(13 * MM)
    pill_h = int(12 * MM)
    px = RIGHT - pill_w
    py = TOP
    draw.rounded_rectangle(
        [px, py, px + pill_w, py + pill_h], radius=pill_h // 2, outline=accent, width=3
    )
    draw.text((px + pill_w / 2, py + pill_h / 2), cat_text, font=cf, fill=accent, anchor="mm")
    draw.text(
        (RIGHT, py + pill_h + int(5 * MM)),
        item["date"],
        font=font(int(10 * MM)),
        fill=MUTED,
        anchor="rm",
    )

    # 标题（字号自适应，避免强制行被拆成孤字）
    ty = TOP + int(44 * MM)
    max_w = RIGHT - LEFT
    raw_lines = item["title"].split("\n")
    t_size = 17.0
    while t_size > 13.0:
        tf = font(int(t_size * MM))
        if max(text_w(draw, ln, tf) for ln in raw_lines) <= max_w:
            break
        t_size -= 0.5
    tfont = font(int(t_size * MM))
    title_lines = wrap(draw, item["title"], tfont, max_w)
    lh = int(t_size * MM * 1.24)
    for i, line in enumerate(title_lines):
        draw.text(
            (LEFT, ty + i * lh), line, font=tfont, fill=INK, anchor="la",
            stroke_width=2, stroke_fill=INK,
        )
    ty += len(title_lines) * lh

    # 分隔线（金色段 + 细线）
    dy = ty + int(7 * MM)
    draw.rectangle([LEFT, dy, LEFT + int(28 * MM), dy + 6], fill=GOLD)
    draw.rectangle([LEFT + int(28 * MM), dy, RIGHT, dy + 6], fill=LINE)

    cy = dy + int(17 * MM)

    # 要点
    if item.get("facts"):
        ff = font(int(9.4 * MM))
        for fact in item["facts"]:
            draw.rectangle(
                [LEFT, cy + int(1.0 * MM), LEFT + int(3.4 * MM), cy + int(4.4 * MM)], fill=accent
            )
            draw.text((LEFT + int(7 * MM), cy), fact, font=ff, fill=INK, anchor="la")
            cy += int(11.5 * MM)
        cy += int(4 * MM)

    # 摘要（自适应字号并保证不越过页脚）
    footer_top = BOTTOM - int(40 * MM)
    bottom_limit = footer_top - int(8 * MM)
    max_w = RIGHT - LEFT
    sf, s_lines, line_gap = font(int(9.2 * MM)), [], int(9.2 * MM * 1.5)
    for size_mm in (9.2, 8.7, 8.2, 7.7, 7.2, 6.8):
        sf = font(int(size_mm * MM))
        s_lines = wrap(draw, item["summary"], sf, max_w)
        line_gap = int(size_mm * MM * 1.5)
        if cy + len(s_lines) * line_gap <= bottom_limit:
            break
    max_lines = max(0, (bottom_limit - cy) // max(1, line_gap))
    if len(s_lines) > max_lines:
        s_lines = s_lines[:max_lines]
        if s_lines:
            s_lines[-1] = truncate(draw, s_lines[-1], sf, max_w)
    for i, line in enumerate(s_lines):
        draw.text((LEFT, cy + i * line_gap), line, font=sf, fill=(212, 208, 200), anchor="la")

    # 页脚：来源 + YUJINGAI 标识
    draw.rectangle([LEFT, footer_top, RIGHT, footer_top + 2], fill=LINE)
    draw.text(
        (LEFT, footer_top + int(8 * MM)),
        "核对来源 · " + item["source_name"],
        font=font(int(7.0 * MM)),
        fill=accent,
        anchor="la",
    )
    meta_w = (RIGHT - LEFT) - int(64 * MM)
    meta = truncate(draw, item["source_note"] + "  ·  " + item["source_url"], font(int(5.2 * MM)), meta_w)
    draw.text((LEFT, footer_top + int(16 * MM)), meta, font=font(int(5.2 * MM)), fill=DIM, anchor="la")

    logo_h = int(12.5 * MM)
    draw_logo(draw, RIGHT - int(60 * MM), footer_top + int(7 * MM), logo_h, INK)
    draw.text(
        (RIGHT, footer_top + int(24 * MM)),
        "300 DPI · 出血 3mm · 裁切后 A4",
        font=font(int(5.2 * MM)),
        fill=MUTED,
        anchor="ra",
    )

    draw_crop_marks(draw)
    return page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    index = {
        "generated_at": datetime.now(CST).isoformat(timespec="seconds"),
        "dpi": DPI,
        "page_mm": [round(PAGE_W / MM * 100) / 100, round(PAGE_H / MM * 100) / 100],
        "trim_mm": [TRIM_W_MM, TRIM_H_MM],
        "bleed_mm": BLEED_MM,
        "print_note": "按 A4（210×297mm）实际尺寸打印，沿四角裁切线裁切即可去掉 3mm 出血。",
        "items": [],
    }

    for item in POSTERS:
        page = render(item)
        png = out / (item["id"] + ".png")
        pdf = out / (item["id"] + ".pdf")
        thumb = out / (item["id"] + "_thumb.png")
        page.save(png, "PNG", dpi=(DPI, DPI))
        page.save(pdf, "PDF", resolution=float(DPI))
        t = page.copy()
        t.thumbnail((760, 760), Image.LANCZOS)
        t.save(thumb, "PNG")
        index["items"].append(
            {
                "id": item["id"],
                "title": item["title"].replace("\n", " "),
                "kicker": item["kicker"],
                "category": item["category"],
                "category_label": item["category_label"],
                "date": item["date"],
                "summary": item["summary"],
                "source_name": item["source_name"],
                "source_url": item["source_url"],
                "source_note": item["source_note"],
                "png": png.name,
                "pdf": pdf.name,
                "thumb": thumb.name,
                "width": PAGE_W,
                "height": PAGE_H,
                "dpi": DPI,
            }
        )
        print("生成", item["id"], png.name, pdf.name, thumb.name)

    (out / "index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("索引：", out / "index.json", "共", len(POSTERS), "张")


if __name__ == "__main__":
    main()
