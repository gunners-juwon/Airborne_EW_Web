#!/usr/bin/env python3
"""후속 연구 추적판(site/data/followup.json)을 1920×1080 판단 보고서 한 장으로 만든다(팀 협의 회의 자료용).
사용: python3 scripts/infographic/followup_card.py
결과: site/img/ig/followup-<갱신일>.jpg + t- 썸네일. nsp-infographic 문법(KPI·소제목·자료 표기)."""
import html, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
e = html.escape
G = {"gov": ("정부 원문", "gov"), "company": ("업체 발표", "co"), "media": ("보도 ⚠", "md")}

def build(d):
    p = d["position"]
    trail = "".join(f'<i class="dot" style="left:{t["value"]}%"></i>' for t in p["trail"])
    ms = "".join(f'<li class="{m["state"]}"><span class="w">{e(m["when"])}</span><b>{e(m["title"])}</b><span class="s">{e(m["stateLabel"])}</span><span class="l">{e(m["lean"])}</span></li>' for m in d["milestones"])
    def cnt(r, k): return sum(1 for s in r["support"] if s["grade"] == k)
    recs = "".join(
        f'<div class="rc"><div class="rh"><b>제언 {r["no"]}</b><span>{e(r["status"])}</span></div><p class="rt">{e(r["title"])}</p>'
        f'<p class="rm"><span class="tag gov">정부 원문 {cnt(r,"gov")}</span> <span class="tag co">업체 {cnt(r,"company")}</span> <span class="tag md">보도 {cnt(r,"media")}</span></p>'
        f'<p class="rg">빈 근거 · {e(r["gaps"][0])}</p></div>' for r in d["recs"])
    qs = "".join(f'<li><span class="tag imp">{e(q["tag"])}</span> {e(q["q"])}</li>' for q in d["questions"])
    lg = d["log"][0]
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8"><link rel="stylesheet" href="base.css"><link rel="stylesheet" href="site.css"><style>
.hd{{background:linear-gradient(160deg,var(--hero-from),var(--hero-to));color:#fff;padding:30px 48px 26px;display:grid;grid-template-columns:1fr 860px;gap:40px;align-items:center}}
.hd .k{{font-size:20px;font-weight:800;color:#9fe0d6}} .hd h1{{font-size:52px;font-weight:900;margin:6px 0 6px}} .hd p{{font-size:19px;line-height:1.5;margin:0;color:#dcefee}}
.gauge{{background:rgba(255,255,255,.92);color:var(--ink);border-radius:14px;padding:16px 22px 14px}}
.gauge .gt{{font-size:17px;font-weight:800;color:var(--sub)}}
.track{{position:relative;height:14px;border-radius:999px;background:linear-gradient(90deg,var(--soj),#E6E9ED 50%,var(--ej));margin:58px 6px 12px}}
.track .mid{{position:absolute;left:50%;top:-6px;bottom:-6px;border-left:2px dashed var(--muted)}}
.track .dot{{position:absolute;top:50%;width:12px;height:12px;border-radius:50%;background:#fff;border:2px solid var(--muted);transform:translate(-50%,-50%)}}
.track .pin{{position:absolute;top:50%;width:26px;height:26px;border-radius:50%;background:var(--c2);border:4px solid #fff;box-shadow:0 1px 6px rgba(0,0,0,.35);transform:translate(-50%,-50%)}}
.track .pin b{{position:absolute;bottom:28px;left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--c2);color:#fff;font-size:17px;padding:3px 12px;border-radius:999px}}
.ends{{display:flex;justify-content:space-between;font-size:16px;font-weight:800}} .ends span:first-child{{color:var(--soj)}} .ends span:last-child{{color:var(--ej)}}
.bd{{flex:1;display:grid;grid-template-columns:.9fr 1.25fr .95fr;gap:28px;padding:22px 48px 0}}
.sh{{font-size:24px;margin:0 0 12px}}
ul.ms{{list-style:none;margin:0;padding:0;display:grid;gap:14px}}
ul.ms li{{display:grid;grid-template-columns:150px 1fr;gap:2px 12px;border-left:6px solid var(--muted);background:#F6F8F9;border-radius:6px;padding:12px 14px;font-size:18px;line-height:1.45}}
ul.ms li.done{{border-color:var(--soj)}} ul.ms li.watch{{border-color:var(--ej)}}
ul.ms .w{{font-size:17px;font-weight:800;color:var(--sub);grid-row:span 2}} ul.ms b{{font-size:19px}} ul.ms .s{{display:none}}
ul.ms .l{{font-size:16px;color:var(--muted)}}
ul.ms li.done .w::after{{content:" ✓ 확인";color:var(--soj)}} ul.ms li.watch .w::after{{content:" ⚠ 보도";color:var(--ej)}} ul.ms li.wait .w::after{{content:" 대기";color:var(--muted);font-weight:700}}
.rcs{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}
.rc{{border:2px solid var(--line);border-radius:12px;padding:16px 18px;background:#fff}}
.rh{{display:flex;justify-content:space-between;gap:8px;align-items:center}} .rh b{{color:var(--ej);font-size:20px}} .rh span{{font-size:13.5px;font-weight:800;background:var(--c1-l);color:var(--c1-d);border-radius:999px;padding:2px 10px;white-space:nowrap}}
.rt{{font-size:20px;font-weight:800;line-height:1.4;margin:6px 0}} .rm{{margin:0 0 6px}} .rm .tag{{font-size:13px}}
.rg{{font-size:16.5px;color:var(--sub);line-height:1.45;margin:0}}
ol.qs{{margin:0;padding-left:0;list-style:none;display:grid;gap:16px;font-size:18px;line-height:1.55}}
ol.qs li{{border-bottom:1.5px solid var(--line);padding-bottom:8px}} .tag.imp{{color:#fff;background:var(--c1);border-color:var(--c1);font-size:13px}}
.lg{{background:var(--c1-l);border-left:6px solid var(--c1);border-radius:8px;padding:14px 16px;font-size:17px;line-height:1.5;margin-top:14px}} .lg b{{display:block;font-size:16.5px}}
.ft{{display:flex;justify-content:space-between;gap:24px;padding:12px 48px 16px;font-size:14.5px;color:var(--muted);border-top:2px solid var(--line);margin-top:12px}}
</style></head><body class="th-ew"><div class="sheet slide">
<header class="hd"><div><div class="k">공중 전자전 후속 연구 · 판단 보고서</div><h1>지금 결론은 어디에 있나</h1><p>{e(p["note"])}</p></div>
<div class="gauge"><div class="gt">시나리오 위치 · {e(d["basis"])} · 최근 판단 {e(d["updated"])}</div>
<div class="track"><span class="mid"></span>{trail}<span class="pin" style="left:{p["value"]}%"><b>{e(p["label"])}</b></span></div>
<div class="ends"><span>{e(p["a"]["name"])}</span><span>{e(p["b"]["name"])}</span></div></div></header>
<main class="bd">
<section><div class="sh"><span class="no">01</span><span>점검 일정 진행</span></div><ul class="ms">{ms}</ul></section>
<section><div class="sh"><span class="no">02</span><span>제언별 논리 상태</span></div><div class="rcs">{recs}</div></section>
<section><div class="sh"><span class="no">03</span><span>다음 협의 질문</span></div><ol class="qs">{qs}</ol>
<div class="lg"><b>최근 판단 기록 · {e(lg["date"])} {e(lg["kind"])}</b>{e(lg["title"])}</div></section>
</main>
<footer class="ft"><span>자료: 제출본(2026.12.6) 결론·제언·점검 일정, 정부 발표·국회 자료(정부 원문), 보도(⚠) — 정부 원문 확인 근거만 시나리오 위치를 움직임</span><span>공개자료 기반 · 팀 의견 미포함 · gunners-juwon.github.io/Airborne_EW_Web</span></footer>
</div></body></html>'''

def main():
    d = json.load(open(os.path.join(ROOT, "site/data/followup.json"), encoding="utf-8"))
    page = os.path.join(HERE, "_followup.html"); open(page, "w", encoding="utf-8").write(build(d))
    outdir = os.path.join(ROOT, "site/img/ig"); os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, "followup-" + d["updated"].replace(".", "") + ".jpg")
    subprocess.run([sys.executable, os.path.join(HERE, "render.py"), page, out, "--scale", "1.25", "--thumb", "480"], check=True)
    os.remove(page)

if __name__ == "__main__":
    main()
