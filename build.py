"""학습 자료 조립기.

  vocab.json (+ lab_results.json) + template.html  ->  index.html, notes.md, cheatsheet.md, labs.md

vocab.json 이 원본이다. 어휘 설명이나 묶음을 고치려면 vocab.json 을 고치고 다시 돌린다.
사용법: python build.py      (폴더는 만들지 않는다)
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    data = json.loads((HERE / "vocab.json").read_text(encoding="utf-8"))
    labs_p = HERE / "lab_results.json"
    labs = json.loads(labs_p.read_text(encoding="utf-8")) if labs_p.exists() else {}
    CH = data["chapters"]
    ALL = [i for c in CH for i in c["items"]]
    BY = {i["id"]: i for i in ALL}
    extn = sum(len(i["ext"]) for i in ALL)
    labdate = max((l["date"] for l in labs.values()), default="미실행")

    # ---------- index.html
    html = (HERE / "template.html").read_text(encoding="utf-8")
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (html.replace("/*__DATA__*/null", js(data)).replace("/*__LABS__*/{}", js(labs))
            .replace("__EXTN__", str(extn)).replace("__LABN__", str(len(labs))).replace("__LABDATE__", labdate))
    (HERE / "index.html").write_text(html, encoding="utf-8")

    # ---------- cheatsheet.md
    o = ["# 프롬프트 어휘 100 한눈표", "",
         "> 《AI 프롬프트 어휘 사전》(류한석, 출판사 클)을 읽고 내 말로 줄인 표다. 자세한 카드는 [notes.md](notes.md), 실험은 [labs.md](labs.md).", "",
         "## 공식", "",
         "```", "당신은 [관점]이다. [맥락]을 기억하고 [사고]의 경로를 거쳐 [실행]하라.", "결과는 [형식]에 담되, [제약]을 지키라.", "```", "",
         "| 칸 | 묻는 것 | 비면 생기는 일 | 채우는 곳 |", "|---|---|---|---|",
         "| 관점 | 누구의 눈으로 볼까 | 답이 얕아진다 | 2장 |",
         "| 맥락 | 어떤 재료와 배경 위에서 | 엉뚱한 곳을 짚는다 | 내 자료와 상황 |",
         "| 사고 | 어떤 경로로 생각할까 | 단계를 건너뛴다 | 3장 |",
         "| 실행 | 정확히 어떤 동작을 할까 | 결과가 뭉개진다 | 4장 |",
         "| 형식 | 어떤 그릇에 담을까 | 받아도 쓸 데가 없다 | 5장 |",
         "| 제약 | 무엇을 하면 안 되나 | 선을 넘고 지어낸다 | 6장 |", ""]
    for c in CH:
        o += [f"## {c['ch']}장 {c['slot']}: {c['ask']}", ""]
        for g in c["groups"]:
            o += [f"**{g['name']}** ({g['hint']})", "", "| # | 어휘 | 시키는 일 | 꺼낼 때 |", "|---|---|---|---|"]
            for i in (BY[x] for x in g["ids"]):
                o.append(f"| {i['no']:03d} | **{cell(i['term'])}** | {cell(i['core'])} | {cell(i['when'])} |")
            o.append("")
    (HERE / "cheatsheet.md").write_text("\n".join(o), encoding="utf-8")

    # ---------- notes.md
    o = ["# 어휘 카드 100", "",
         "> 《AI 프롬프트 어휘 사전》(류한석, 출판사 클)의 표제어 100개를 읽고 내 말로 다시 쓴 카드다. 책의 문장과 예시는 옮기지 않았다.",
         "> 빈칸 프롬프트와 실습 과제는 직접 만든 것이다. 서랍 안의 묶음도 외우기 쉽게 직접 나눴다.", ""]
    o += ["## 차례", ""]
    for c in CH:
        o.append(f"- [{c['ch']}장 {c['slot']}](#{c['ch']}장-{c['slot']}) " + " · ".join(i["term"] for i in c["items"]))
    o.append("")
    for c in CH:
        o += [f"## {c['ch']}장 {c['slot']}", "", f"{c['ask']}. 책의 장 제목은 「{c['title']}」.", ""]
        for g in c["groups"]:
            o += [f"### {g['name']}", "", f"{g['hint']}.", ""]
            for i in (BY[x] for x in g["ids"]):
                en = f" `{i['en']}`" if i["en"] else ""
                o += [f"#### {i['no']:03d}. {i['term']}{en}", "", f"*{i['sub']}*", "",
                      f"**{i['core']}**", "",
                      f"- 꺼낼 때: {i['when']}",
                      f"- 안 쓰면 → 쓰면: {i['before']} → {i['after']}",
                      f"- 왜 통하나: {i['mech']}",
                      f"- 유래: {i['origin']}",
                      f"- 쓸 곳: {', '.join(i['uses'])}"]
                if i["vs"]:
                    o.append(f"- 헷갈림: {i['vs']}")
                o += [f"- 확장 어휘: " + "; ".join(f"**{e['t']}** {e['d']}" for e in i["ext"]), "",
                      "```text", i["template"], "```", ""]
                l = labs.get(i["id"])
                if l:
                    o += [f"실습 [{i['id']}](labs.md#{i['id']}): 차이 {l['verdict']}. {l.get('diff', '')}", ""]
    (HERE / "notes.md").write_text("\n".join(o), encoding="utf-8")

    # ---------- labs.md
    if labs:
        any_ = next(iter(labs.values()))
        o = ["# 실습 기록: 어휘 하나의 효과 재 보기", "",
             f"어휘 {len(labs)}개에 대해 같은 과제를 두 번 보냈다. A는 평범한 요청, B는 그 어휘 하나를 넣은 요청이다.", "",
             "## 방법", "",
             f"- 답변 모델: `{any_['model']}`. 시스템 프롬프트는 \"너는 일반적인 AI 어시스턴트다. 한국어로 답한다.\" 한 줄.",
             f"- 판정 모델: `{any_.get('judge', '')}`. 두 답을 읽고 차이의 정도(뚜렷/약함/없음)와 한 줄 관찰, 근거 구절을 적었다.",
             "- 실행: `python lab_run.py` ([lab_run.py](lab_run.py)). 도구와 외부 연결 없이 프롬프트만 보냈다.",
             f"- 실행일: {labdate}. 프롬프트마다 한 번만 돌렸다. 다시 돌리면 답이 달라지므로 판정은 방향을 보는 참고값이다.",
             "- 과제는 책의 예시가 아니라 직접 만든 것이다.", "",
             "## 집계", "", "| 서랍 | 실험 | 뚜렷 | 약함 | 없음 | A 평균 | B 평균 |", "|---|---:|---:|---:|---:|---:|---:|"]

        def row(name, its):
            ls = [labs[i["id"]] for i in its if i["id"] in labs]
            if not ls:
                return None
            cnt = lambda v: sum(1 for l in ls if l["verdict"] == v)
            avg = lambda k: round(sum(l[k] for l in ls) / len(ls))
            return f"| {name} | {len(ls)} | {cnt('뚜렷')} | {cnt('약함')} | {cnt('없음')} | {avg('len_a')}자 | {avg('len_b')}자 |"
        o += [r for r in [row(c["slot"], c["items"]) for c in CH] + [row("**전체**", ALL)] if r]
        o.append("")
        for c in CH:
            o += [f"## {c['ch']}장 {c['slot']}", ""]
            for i in c["items"]:
                l = labs.get(i["id"])
                if not l:
                    continue
                o += [f'<a id="{i["id"]}"></a>', f"### {i['id']} {i['term']}: {l['topic']}", "",
                      f"- A: {l['plain']}", f"- B: {l['sharp']}",
                      f"- 판정: **{l['verdict']}** ({l['len_a']}자 → {l['len_b']}자)"]
                if l.get("diff"):
                    o.append(f"- 관찰: {l['diff']}")
                if l.get("quote"):
                    o.append(f"- 근거: \"{l['quote']}\"")
                o += ["", "<details><summary>답변 A (어휘 없이)</summary>", "", "```text", l["a"].replace("```", "'''"), "```", "", "</details>",
                      "<details><summary>답변 B (어휘 넣어서)</summary>", "", "```text", l["b"].replace("```", "'''"), "```", "", "</details>", ""]
        (HERE / "labs.md").write_text("\n".join(o), encoding="utf-8")

    print(f"어휘 {len(ALL)}, 확장 어휘 {extn}, 실험 {len(labs)}")
    for f in ["index.html", "notes.md", "cheatsheet.md", "labs.md"]:
        p = HERE / f
        if p.exists():
            print(f"  {f}: {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
