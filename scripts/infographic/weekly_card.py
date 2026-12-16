#!/usr/bin/env python3
"""주간 분석(site/data/ew-feed/weekly.json)의 한 주를 1920×1080 한 장 요약 이미지로 만든다.
사용: python3 scripts/infographic/weekly_card.py [주 시작일 YYYY-MM-DD] 
결과: site/data/ew-feed/img/weekly-<주 끝일>.jpg (2400px) + t-… 썸네일(480px)
nsp-infographic 스킬의 base.css·render.py 문법을 따름(섹션 소제목·KPI·자료 표기)."""
import html, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
e = html.escape
SYS = {"soj": "원거리 지원", "ej": "근접 호위", "spj": "자체보호", "emso": "EMSO·기타"}
CHK = {"gov": ("정부 원문", "gov"), "company": ("업체 발표", "co"), "media": ("보도 ⚠", "md")}
ST = {"변화 없음": "", "강화": "up", "약화": "down", "새 신호": "new"}

def build(w, pos_label):
    hl = "".join(
        f'<li><div class="hn">{i}</div><div><div class="ht"><span class="tag {h["sys"]}">{SYS.get(h["sys"], "")}</span> '
        f'<span class="tag {CHK[h["check"]][1]}">{CHK[h["check"]][0]}</span>'
        + (f' <span class="tag imp">후속 연구: {" · ".join(h["impact"])}</span>' if h.get("impact") else "")
        + f'</div><b>{e(h["title"])}</b><div class="hm">보고서 연결 · {" · ".join(e(m[1]) for m in h["maps"])}</div></div></li>'
        for i, h in enumerate(w["highlights"], 1))
    sig = "".join(f'<tr><th>{e(s["name"])}</th><td><span class="st {ST.get(s["state"], "")}">{e(s["state"])}</span></td><td>{e(s["note"])}</td></tr>' for s in w["signals"])
    sy = "".join(f'<div class="sy {k}"><b>{SYS[k]}</b><span>{e(w["systems"][k])}</span></div>' for k in ("soj", "ej", "spj"))
    st = w["status"]
    todo = "".join(f"<li>{e(t)}</li>" for t in st.get("todo", []))
    cand = "없음" if not st.get("candidates") else f'{len(st["candidates"])}건'
    a, b = w["week"].split("~")
    title = f'{a[:4]}.{int(a[5:7])}.{int(a[8:10])} ~ {int(b[5:7])}.{int(b[8:10])}'
    return f'''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<link rel="stylesheet" href="base.css"><link rel="stylesheet" href="site.css"><style>
.hd{{background:linear-gradient(160deg,var(--hero-from),var(--hero-to));color:#fff;padding:34px 48px 30px;display:grid;grid-template-columns:1fr 1010px;gap:36px;align-items:center}}
.hd .k{{font-size:20px;font-weight:800;color:#9fe0d6;letter-spacing:.5px}}
.hd h1{{font-size:60px;font-weight:900;margin:6px 0 8px;letter-spacing:-1px}}
.hd p{{font-size:20px;line-height:1.55;margin:0;color:#dcefee}}
.hd .kpis{{margin:0;gap:16px}} .hd .kpi{{padding:14px 10px 14px}} .hd .kpi .big{{font-size:34px;margin:6px 0;padding:4px 0}} .hd .kpi .cap{{font-size:17px}}
.bd{{flex:1;display:grid;grid-template-columns:1.18fr 1fr .92fr;gap:30px;padding:26px 48px 0}}
.sh{{font-size:25px;margin:0 0 14px}}
ol.hls{{list-style:none;margin:0;padding:0;display:grid;gap:11px}}
ol.hls li{{display:grid;grid-template-columns:34px 1fr;gap:10px;border-bottom:1.5px solid var(--line);padding:0 0 10px}}
.hn{{width:34px;height:34px;border-radius:50%;background:var(--c2);color:#fff;font-weight:900;display:flex;align-items:center;justify-content:center;font-size:18px}}
.ht{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:4px}} .tag.imp{{color:#fff;background:var(--c1);border-color:var(--c1)}}
ol.hls b{{font-size:19.5px;line-height:1.38;display:block}}
.hm{{font-size:15px;color:var(--muted);margin-top:3px}}
table.sg{{width:100%;border-collapse:collapse;font-size:16.5px}}
table.sg th,table.sg td{{border-bottom:1.5px solid var(--line);padding:9px 6px;text-align:left;vertical-align:top;line-height:1.45}}
table.sg th{{font-weight:800;width:42%}} table.sg td:nth-child(2){{width:112px}} table.sg td:last-child{{color:var(--sub);font-size:15.5px}}
.sy{{border-left:6px solid var(--line);background:#F6F8F9;border-radius:6px;padding:10px 14px;margin:0 0 10px;font-size:16.5px;line-height:1.5}}
.sy b{{display:block;font-size:18px;margin-bottom:2px}} .sy.soj{{border-color:var(--soj)}} .sy.soj b{{color:var(--soj)}} .sy.ej{{border-color:var(--ej)}} .sy.ej b{{color:var(--ej)}} .sy.spj{{border-color:var(--spj)}} .sy.spj b{{color:var(--spj)}}
.stats{{gap:10px;margin:2px 0 10px}} .stat{{padding:8px 6px}} .stat .lab{{font-size:15px}} .stat .num{{font-size:40px;margin:2px 0}} .stat .num small{{font-size:18px}}
.todo{{font-size:15.5px;line-height:1.5;color:var(--sub);margin:0;padding-left:18px}}
.cand{{font-size:16px;font-weight:800;margin:0 0 4px}}
.ft{{display:flex;justify-content:space-between;gap:24px;padding:12px 48px 16px;font-size:14.5px;color:var(--muted);border-top:2px solid var(--line);margin-top:14px}}
</style></head><body class="th-ew"><div class="sheet slide">
<header class="hd"><div><div class="k">공중 전자전 주간 분석 · 공개자료 기반</div><h1>{title}</h1><p>{e(w["lead"])}</p></div>
<div class="kpis"><div class="kpi"><div class="big">{w["total"]}<small style="font-size:20px">건</small></div><div class="cap">이번 주 수집<br>(키워드 자동 수집)</div></div>
<div class="kpi"><div class="big">{w["gov"]}<small style="font-size:20px">건</small></div><div class="cap">정부 원문 확인<br>(나머지는 보도·업체 발표)</div></div>
<div class="kpi"><div class="big" style="font-size:28px">{e(pos_label)}</div><div class="cap">결론의 시나리오 위치<br>(A 기준연도 내 확보 ↔ B 지연)</div></div></div></header>
<main class="bd">
<section><div class="sh"><span class="no">01</span><span>이번 주 핵심 {len(w["highlights"])}건</span></div><ol class="hls">{hl}</ol></section>
<section><div class="sh"><span class="no">02</span><span>관찰 신호 점검</span></div><table class="sg">{sig}</table></section>
<section><div class="sh"><span class="no">03</span><span>하위전력체계별 동향</span></div>{sy}
<div class="sh" style="margin-top:16px"><span class="no">04</span><span>확인 상태</span></div>
<div class="stats" style="--n:3"><div class="stat"><div class="lab">정부 원문</div><div class="num">{st["gov"]}<small>건</small></div></div><div class="stat"><div class="lab">업체 발표</div><div class="num">{st["company"]}<small>건</small></div></div><div class="stat"><div class="lab">보도만 ⚠</div><div class="num">{st["media"]}<small>건</small></div></div></div>
<p class="cand">아카이브 등록 후보: {cand}</p><ul class="todo">{todo}</ul></section>
</main>
<footer class="ft"><span>자료: 공중 전자전 동향 수집함(매일 06:10 키워드 자동 수집, 미검증 보도 포함) · 주간 분석 {e(w["written"])} 작성 · ⚠ = 보도 기준(정부 원문 미확인)</span><span>AI 초안 · 연구자 검토 후 게시 · gunners-juwon.github.io/Airborne_EW_Web</span></footer>
</div></body></html>'''

def main():
    wk = json.load(open(os.path.join(ROOT, "site/data/ew-feed/weekly.json"), encoding="utf-8"))
    weeks = sorted(wk["weeks"], key=lambda x: x["week"], reverse=True)
    w = next((x for x in weeks if x["week"].startswith(sys.argv[1])), None) if len(sys.argv) > 1 else weeks[0]
    try:
        fu = json.load(open(os.path.join(ROOT, "site/data/followup.json"), encoding="utf-8"))
        pos = fu["position"]["label"].split("·")[0].strip()
    except Exception:
        pos = "판단 보류"
    page = os.path.join(HERE, "_weekly.html")
    open(page, "w", encoding="utf-8").write(build(w, pos))
    outdir = os.path.join(ROOT, "site/data/ew-feed/img"); os.makedirs(outdir, exist_ok=True)
    out = os.path.join(outdir, f'weekly-{w["week"][-10:]}.jpg')
    subprocess.run([sys.executable, os.path.join(HERE, "render.py"), page, out, "--scale", "1.25", "--thumb", "480"], check=True)
    os.remove(page)

if __name__ == "__main__":
    main()
