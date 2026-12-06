"""블로그와 README 에 넣을 도면 3장을 PNG 로 그린다 (Pillow).

  fig1_formula.png    여섯 칸 작업 명세서
  fig2_diagnosis.png  고장 진단표
  fig3_map.png        어휘 100개 지도
사용법: python make_figures.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
PAPER, GRID, INK, INK2, PANEL, HEAD = "#f3f1ea", "#d9dde6", "#16284a", "#4a5a78", "#fbfaf6", "#e9edf5"
NG, OK, HL = "#a8401c", "#1d6b45", "#fff3b8"
COL = {0: "#4a5a78", 2: "#7a3b8f", 3: "#1f6f8b", 4: "#a8401c", 5: "#8a6d12", 6: "#3d5a2a"}
W = 1600
FONTS = "C:/Windows/Fonts/"


def F(size, bold=False):
    return ImageFont.truetype(FONTS + ("malgunbd.ttf" if bold else "malgun.ttf"), size)


def M(size):
    return ImageFont.truetype(FONTS + "consolab.ttf", size)


def sheet(h):
    im = Image.new("RGB", (W, h), PAPER)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 24):
        d.line([(x, 0), (x, h)], fill=GRID)
    for y in range(0, h, 24):
        d.line([(0, y), (W, y)], fill=GRID)
    return im, d


def title(d, tag, text, sub):
    d.rectangle([40, 32, W - 40, 96], fill=HEAD, outline=INK, width=3)
    tw = d.textlength(tag, font=F(19, True))
    d.rectangle([56, 48, 56 + tw + 20, 80], fill="white", outline=INK, width=2)
    d.text((66, 51), tag, font=F(19, True), fill=INK)
    d.text((56 + tw + 36, 44), text, font=F(30, True), fill=INK)
    sw = d.textlength(sub, font=F(18))
    d.text((W - 56 - sw, 54), sub, font=F(18), fill=INK2)


def wrap(d, text, font, width):
    """낱말 단위로 줄을 나눈다."""
    lines, cur = [], ""
    for w in text.split(" "):
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + [cur]


def para(d, xy, text, font, width, fill=INK, gap=6):
    x, y = xy
    for ln in wrap(d, text, font, width):
        d.text((x, y), ln, font=font, fill=fill)
        y += font.size + gap
    return y


def footer(d, h):
    s = "《AI 프롬프트 어휘 사전》(류한석, 출판사 클)을 읽고 정리한 학습 노트"
    d.text((W - 40 - d.textlength(s, font=F(15)), h - 30), s, font=F(15), fill=INK2)


def arrow(d, x1, y, x2, fill=INK):
    d.line([(x1, y), (x2 - 8, y)], fill=fill, width=3)
    d.polygon([(x2, y), (x2 - 12, y - 7), (x2 - 12, y + 7)], fill=fill)


def fig1():
    h = 640
    im, d = sheet(h)
    title(d, "도면 A", "프롬프트는 여섯 칸짜리 작업 명세서다", "어휘 100개는 이 칸을 채우는 부품")
    # 공식 한 줄
    d.rectangle([40, 120, W - 40, 200], fill="white", outline=INK, width=3)
    parts = [("당신은 ", None), ("관점", 2), ("이다. ", None), ("맥락", 0), ("을 기억하고 ", None), ("사고", 3), ("의 경로를 거쳐 ", None),
             ("실행", 4), ("하라. 결과는 ", None), ("형식", 5), ("에 담되, ", None), ("제약", 6), ("을 지키라.", None)]
    f = F(28, True)
    total = sum(d.textlength(t, font=f) + (24 if c is not None else 0) for t, c in parts)
    x = (W - total) / 2
    for t, c in parts:
        tw = d.textlength(t, font=f)
        if c is None:
            d.text((x, 141), t, font=f, fill=INK)
            x += tw
        else:
            d.rectangle([x, 136, x + tw + 20, 184], fill="white", outline=COL[c], width=3)
            d.text((x + 10, 141), t, font=f, fill=COL[c])
            x += tw + 24
    slots = [(2, "관점", "WHO", "누구의 눈으로 볼까", "답이 얕아진다", "2장 어휘 20개"),
             (0, "맥락", "WITH", "어떤 재료와 배경 위에서", "엉뚱한 곳을 짚는다", "내 자료와 상황으로 채움"),
             (3, "사고", "HOW", "어떤 경로로 생각할까", "단계를 건너뛴다", "3장 어휘 20개"),
             (4, "실행", "DO", "정확히 어떤 동작을 할까", "결과가 뭉개진다", "4장 어휘 20개"),
             (5, "형식", "SHAPE", "어떤 그릇에 담을까", "받아도 쓸 데가 없다", "5장 어휘 20개"),
             (6, "제약", "STOP", "무엇을 하면 안 되나", "선을 넘고 지어낸다", "6장 어휘 20개")]
    bw, gap, top, bot = 232, 25, 236, 580
    for n, (c, name, en, q, fail, src) in enumerate(slots):
        x = 40 + n * (bw + gap)
        d.rectangle([x, top, x + bw, bot], fill="white", outline=INK, width=3)
        d.rectangle([x, top, x + bw, top + 56], fill=COL[c], outline=INK, width=3)
        d.text((x + 16, top + 8), name, font=F(28, True), fill="white")
        d.text((x + bw - 16 - d.textlength(en, font=M(16)), top + 22), en, font=M(16), fill="white")
        y = para(d, (x + 16, top + 76), q, F(21, True), bw - 32)
        d.rectangle([x + 16, y + 14, x + bw - 16, y + 110], fill="#f8e9df")
        d.rectangle([x + 16, y + 14, x + 22, y + 110], fill=NG)
        d.text((x + 34, y + 22), "비면", font=F(15, True), fill=NG)
        para(d, (x + 34, y + 46), fail, F(19), bw - 64, fill=NG)
        d.text((x + 16, bot - 40), src, font=F(16), fill=INK2)
        if n < 5:
            arrow(d, x + bw + 2, top + 28, x + bw + gap - 2)
    footer(d, h)
    im.save(HERE / "fig1_formula.png")


def fig2(BY):
    rows = [("어디서 본 듯한 뻔한 소리만 한다", 2, "관점", ["2-01", "2-09", "2-18"]),
            ("질문과 상관없는 얘기를 한다", 0, "맥락", []),
            ("결론만 던지고 과정이 없다", 3, "사고", ["3-01", "3-02", "3-09"]),
            ("두루뭉술하고 손에 잡히는 게 없다", 4, "실행", ["4-07", "4-06", "4-01"]),
            ("내용은 맞는데 그대로 쓸 수가 없다", 5, "형식", ["5-20", "5-14", "5-15"]),
            ("지어내거나 장황하거나 선을 넘는다", 6, "제약", ["6-13", "6-07", "6-20"])]
    rh, top = 84, 170
    h = top + rh * len(rows) + 60
    im, d = sheet(h)
    title(d, "도면 B", "답이 실망스러울 때 보는 고장 진단표", "빈칸은 모델이 제 가정으로 채운 자리")
    for x, t in [(40, "받은 답의 증상"), (640, "비어 있던 칸"), (900, "먼저 꺼낼 어휘")]:
        d.text((x + 8, 124), t, font=F(18, True), fill=INK2)
    for n, (sym, c, slot, ids) in enumerate(rows):
        y = top + n * rh
        d.rectangle([40, y, 560, y + rh - 16], fill="#f8e9df", outline=INK, width=3)
        d.text((60, y + 18), sym, font=F(22, True), fill=INK)
        arrow(d, 566, y + 34, 636, fill=NG)
        d.rectangle([640, y, 820, y + rh - 16], fill=COL[c], outline=INK, width=3)
        d.text((640 + (180 - d.textlength(slot, font=F(26, True))) / 2, y + 14), slot, font=F(26, True), fill="white")
        arrow(d, 826, y + 34, 896)
        x = 900
        if not ids:
            d.rectangle([x, y, W - 40, y + rh - 16], fill="white", outline=INK, width=2)
            d.text((x + 16, y + 20), "어휘가 아니라 자료, 대상, 목적을 적어 준다", font=F(20), fill=INK2)
        for i in ids:
            t = BY[i]["term"]
            tw = d.textlength(t, font=F(21, True)) + 32
            d.rectangle([x, y, x + tw, y + rh - 16], fill="white", outline=INK, width=3)
            d.rectangle([x, y, x + 8, y + rh - 16], fill=COL[c])
            d.text((x + 20, y + 19), t, font=F(21, True), fill=INK)
            x += tw + 14
    footer(d, h)
    im.save(HERE / "fig2_diagnosis.png")


def fig3(CH, BY):
    f, fg = F(18, True), F(16, True)
    side, pad = 170, 14
    # 높이를 먼저 잰다
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    def layout(c):
        rows, y = [], 12
        for g in c["groups"]:
            x, line_y = side + 200, y
            chips = []
            for i in g["ids"]:
                tw = tmp.textlength(BY[i]["term"], font=f) + 22
                if x + tw > W - 40 - pad:
                    x, line_y = side + 200, line_y + 40
                chips.append((x, line_y, tw, BY[i]["term"]))
                x += tw + 8
            rows.append((y, g["name"], chips))
            y = line_y + 46
        return rows, y + 6

    lay = [layout(c) for c in CH]
    h = 120 + sum(hh + 16 for _, hh in lay) + 44
    im, d = sheet(h)
    title(d, "도면 D", "어휘 100개 지도", "묶음은 외우기 쉽게 직접 나눈 것")
    y0 = 120
    for c, (rows, hh) in zip(CH, lay):
        d.rectangle([40, y0, W - 40, y0 + hh], fill="white", outline=INK, width=3)
        d.rectangle([40, y0, 40 + side, y0 + hh], fill=COL[c["ch"]], outline=INK, width=3)
        d.text((56, y0 + 12), c["slot"], font=F(30, True), fill="white")
        para(d, (56, y0 + 58), c["ask"], F(15), side - 28, fill="white", gap=4)
        d.text((56, y0 + hh - 30), f"{c['ch']}장 · 20개", font=F(15, True), fill="white")
        for y, name, chips in rows:
            d.text((40 + side + 16, y0 + y + 4), name, font=fg, fill=COL[c["ch"]])
            for x, cy, tw, t in chips:
                d.rectangle([40 + x, y0 + cy, 40 + x + tw, y0 + cy + 32], fill="white", outline=INK, width=2)
                d.text((40 + x + 11, y0 + cy + 3), t, font=f, fill=INK)
            last = max(cy for _, cy, _, _ in chips) + 40
            if (y, name, chips) != rows[-1]:
                d.line([(40 + side + 12, y0 + last), (W - 52, y0 + last)], fill="#9aa6bd")
        y0 += hh + 16
    footer(d, h)
    im.save(HERE / "fig3_map.png")


if __name__ == "__main__":
    data = json.loads((HERE / "vocab.json").read_text(encoding="utf-8"))
    CH = data["chapters"]
    BY = {i["id"]: i for c in CH for i in c["items"]}
    fig1(); fig2(BY); fig3(CH, BY)
    print("fig1_formula.png, fig2_diagnosis.png, fig3_map.png")
