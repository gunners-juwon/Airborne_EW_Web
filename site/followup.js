/* 후속 연구·동향 — 시나리오 추적판 (데이터: data/followup.json, 판단이 바뀐 주에만 갱신) */
(() => {
  'use strict';
  const box = document.querySelector('[data-follow="board"]');
  if (!box) return;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const G = { gov: ['정부 원문', 'gov'], company: ['업체 발표', 'co'], media: ['보도 ⚠', 'md'] };
  const grade = g => G[g] ? `<span class="fu-g ${G[g][1]}">${G[g][0]}</span>` : '';
  const lnk = (h, t) => h ? `<a href="${esc(h)}">${esc(t)}</a>` : '';

  function render(d) {
    const p = d.position;
    const trail = p.trail.map((t, i) => `<span class="fu-dot${i === p.trail.length - 1 ? ' now' : ''}" style="left:${t.value}%" title="${esc(t.date + ' · ' + t.why)}"></span>`).join('');
    const gauge = `<div class="fu-card fu-pos">
      <h3><span class="fu-n">①</span> 지금 결론은 어디에 가까운가 <small>시나리오 위치</small></h3>
      <div class="fu-scale" role="img" aria-label="시나리오 A와 B 사이 현재 위치: ${esc(p.label)}">
        <div class="fu-track"><span class="fu-mid"></span>${trail}<span class="fu-pin" style="left:${p.value}%"><b>${esc(p.label)}</b></span></div>
        <div class="fu-ends"><div><b>${esc(p.a.name)}</b><span>${esc(p.a.desc)}</span></div><div><b>${esc(p.b.name)}</b><span>${esc(p.b.desc)}</span></div></div>
      </div>
      <p class="fu-note">${esc(p.note)} <span class="fu-muted">${esc(p.c)}</span> ${lnk('#s-future', '제출본 시나리오')}</p>
    </div>`;

    const ms = d.milestones.map(m => `<li class="fu-ms ${esc(m.state)}">
      <span class="when">${esc(m.when)}</span><b>${esc(m.title)}</b>
      <span class="st">${esc(m.stateLabel)}</span><span class="lean">${esc(m.lean)}</span>
      <p>${esc(m.note)} ${m.refs.map(r => lnk(r[0], r[1])).join(' ')}</p></li>`).join('');
    const msBox = `<div class="fu-card"><h3><span class="fu-n">②</span> 점검 일정 진행판 <small>제출본 08의 확인 시점</small></h3><ol class="fu-mss">${ms}</ol></div>`;

    const recs = d.recs.map(r => {
      const cnt = k => r.support.filter(s => s.grade === k).length;
      const li = arr => arr.map(s => `<li>${grade(s.grade)} ${esc(s.text)} <span class="fu-muted">${esc(s.date)}</span> ${lnk(s.link, '근거')}</li>`).join('');
      return `<article class="fu-rec"><header><span class="no">제언 ${r.no}</span><span class="fu-stat">${esc(r.status)}</span></header>
        <h4>${esc(r.title)}</h4>
        <p class="fu-meter">${grade('gov')} ${cnt('gov')} · ${grade('company')} ${cnt('company')} · ${grade('media')} ${cnt('media')}</p>
        <h5>받쳐 주는 근거</h5><ul>${li(r.support) || '<li class="fu-muted">아직 없음</li>'}</ul>
        <h5>약하게 하는 근거</h5><ul>${li(r.weaken) || '<li class="fu-muted">이번까지 확인된 것 없음</li>'}</ul>
        <h5>비어 있는 근거</h5><ul class="gap">${r.gaps.map(g => `<li>${esc(g)}</li>`).join('')}</ul></article>`;
    }).join('');
    const recBox = `<div class="fu-card"><h3><span class="fu-n">③</span> 제언별 논리 상태 <small>근거 강도: 정부 원문 &gt; 업체 발표 &gt; 보도 ⚠</small></h3><div class="fu-recs">${recs}</div></div>`;

    const qs = `<div class="fu-card fu-q"><h3><span class="fu-n">④</span> 다음 협의 질문 <small>판단이 바뀌었거나 근거가 빈 항목</small></h3><ol>${d.questions.map(q => `<li><span class="fu-tag">${esc(q.tag)}</span>${esc(q.q)}</li>`).join('')}</ol></div>`;

    const log = `<div class="fu-card fu-log"><h3><span class="fu-n">⑤</span> 판단 기록 <small>최신이 위</small></h3><ol>${d.log.map(l => `<li><span class="date">${esc(l.date)}</span><span class="fu-kind">${esc(l.kind)}</span><b>${esc(l.title)}</b><p>${esc(l.text)} ${lnk(l.link, l.linkText)}</p></li>`).join('')}</ol></div>`;

    box.innerHTML = `<p class="fu-upd">${esc(d.basis)} · 최근 판단 갱신 ${esc(d.updated)}${d.report ? ` · <a href="${esc(d.report.src)}" target="_blank" rel="noopener">${esc(d.report.label)} ↗</a>` : ''}</p>` + gauge + msBox + recBox + `<div class="fu-two">${qs}${log}</div>`;
    box.hidden = false;
    const fb = document.querySelector('[data-follow="fallback"]'); if (fb) fb.hidden = true;
  }
  fetch('data/followup.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : Promise.reject(r.status)).then(render).catch(() => {});
})();
