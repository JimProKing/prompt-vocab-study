"""어휘 A/B 실험 실행기.

vocab.json 의 어휘마다 프롬프트 두 개를 실제 모델에 보낸다.
  plain : 어휘 없이 던진 평범한 요청
  sharp : 같은 요청에 그 어휘 하나를 넣은 요청
두 답변을 그대로 저장하고, 세 번째 호출로 두 답의 차이를 한 줄로 기록한다.

사용법
  python lab_run.py            # 아직 안 돌린 실험만 실행 (이어 하기)
  python lab_run.py 2-01 6-20  # 지정한 실험만 다시 실행
결과는 lab_results.json 에 쌓인다. 폴더는 만들지 않는다.
"""
import json, re, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOCAB = HERE / "vocab.json"
OUT = HERE / "lab_results.json"

ANSWER_MODEL = "haiku"    # 실험 대상: 가장 가벼운 모델로 돌려 어휘의 효과만 본다
JUDGE_MODEL = "sonnet"    # 기록원: 두 답의 차이를 한 줄로 적는다
SYSTEM = "너는 일반적인 AI 어시스턴트다. 한국어로 답한다."
JUDGE_SYSTEM = "너는 프롬프트 실험 기록원이다. 본 대로만 적고 과장하지 않는다. JSON만 출력한다."
WORKERS = 3    # 다른 작업에 방해되지 않게 낮게 둔다

CLAUDE = shutil.which("claude")
lock = threading.Lock()


def ask(prompt, model, system):
    """claude CLI 를 도구·MCP·설정 없이 한 번 호출하고 답 텍스트를 돌려준다."""
    cmd = [CLAUDE, "-p", "--model", model, "--tools", "", "--strict-mcp-config",
           "--no-session-persistence", "--setting-sources", "",
           "--system-prompt", system, "--output-format", "json"]
    for attempt in range(3):
        r = subprocess.run(cmd, input=prompt.encode("utf-8"), capture_output=True, cwd=HERE,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            d = json.loads(r.stdout.decode("utf-8"))
            if not d.get("is_error") and d.get("result"):
                used = next(iter(d.get("modelUsage", {})), model)
                return d["result"].strip(), used
        except Exception:
            pass
        time.sleep(3 * (attempt + 1))
    raise RuntimeError("모델 호출 실패: " + r.stderr.decode("utf-8", "replace")[:300])


def judge(term, plain, sharp, a, b):
    q = f"""같은 과제에 프롬프트 두 개를 보냈다. B에는 「{term}」이라는 어휘가 들어갔다.

[프롬프트 A] {plain}
[답변 A]
{a}

[프롬프트 B] {sharp}
[답변 B]
{b}

두 답변을 비교해 아래 JSON 하나만 출력하라.
{{"verdict": "뚜렷" 또는 "약함" 또는 "없음",
  "diff": "A와 달리 B에서 무엇이 달라졌는지 관찰한 사실 한 문장, 70자 이내",
  "quote": "그 차이를 보여주는 답변 B 속 구절을 그대로 인용, 40자 이내"}}
verdict 기준: 내용·구조·어조가 확실히 다르면 뚜렷, 조금 다르면 약함, 사실상 같으면 없음."""
    text, used = ask(q, JUDGE_MODEL, JUDGE_SYSTEM)
    m = re.search(r"\{.*\}", text, re.S)
    j = json.loads(m.group(0))
    j["judge"] = used
    return j


def run_one(item, results):
    key = item["id"]
    lab = item["lab"]
    a, model = ask(lab["plain"], ANSWER_MODEL, SYSTEM)
    b, _ = ask(lab["sharp"], ANSWER_MODEL, SYSTEM)
    try:
        j = judge(item["term"], lab["plain"], lab["sharp"], a, b)
    except Exception as e:  # 기록 실패는 답변을 버릴 이유가 아니다
        j = {"verdict": "미기록", "diff": "", "quote": "", "judge": "", "error": str(e)[:120]}
    rec = {"term": item["term"], "topic": lab["topic"], "plain": lab["plain"], "sharp": lab["sharp"],
           "a": a, "b": b, "len_a": len(a), "len_b": len(b), "model": model,
           "date": time.strftime("%Y-%m-%d"), **j}
    with lock:
        results[key] = rec
        OUT.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{key} {item['term']}: {len(a)}자 -> {len(b)}자, {j['verdict']}", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.platform == "win32":  # 낮은 우선순위로 돈다. 자식 프로세스도 물려받는다
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    if not CLAUDE:
        sys.exit("claude CLI 를 찾지 못했다.")
    items = [it for ch in json.loads(VOCAB.read_text(encoding="utf-8"))["chapters"] for it in ch["items"]]
    results = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    only = set(sys.argv[1:])
    todo = [it for it in items if (it["id"] in only if only else it["id"] not in results)]
    print(f"실험 {len(todo)}건 실행 (전체 {len(items)}건, 완료 {len(results)}건)")
    with ThreadPoolExecutor(WORKERS) as ex:
        for f in [ex.submit(run_one, it, results) for it in todo]:
            try:
                f.result()
            except Exception as e:
                print("실패:", e, flush=True)
    print(f"완료 {len(results)}/{len(items)}")


if __name__ == "__main__":
    main()
