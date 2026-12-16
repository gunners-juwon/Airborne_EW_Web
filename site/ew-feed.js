(() => {
  const root = document.getElementById('s-feed');
  if (!root) return;
  const $ = k => root.querySelector(`[data-feed="${k}"]`);
  const CAT = { soj: 'var(--soj)', ej: 'var(--ej)', spj: 'var(--spj)', emso: 'var(--muted)' };
  const PAGE = 30;
  let data = null, cat = '', shown = PAGE;

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '#';
  const daysAgo = n => { const d = new Date(Date.now() + 9 * 3600e3 - n * 864e5); return d.toISOString().slice(0, 10); };

  function filtered() {
    const region = $('region').value, days = +$('days').value, gov = $('govonly').checked;
    const q = $('q').value.trim().toLowerCase();
    const since = days ? daysAgo(days) : '';
    return data.items.filter(x =>
      (!cat || x.cat.includes(cat)) && (!region || x.region.includes(region)) &&
      (!gov || x.kind === 'gov') && (!since || x.date >= since) &&
      (!q || `${x.title} ${x.title_ko || ''} ${x.src} ${x.excerpt} ${(x.keys || []).join(' ')}`.toLowerCase().includes(q)));
  }

  function render() {
    const list = filtered();
    const L = data.labels;
    if (!data.items.length) { $('count').textContent = '첫 자동 수집 전입니다. 수집이 시작되면 매일 아침 06:10(KST)에 갱신됩니다.'; $('list').innerHTML = ''; $('empty').hidden = true; $('more').hidden = true; return; }
    $('count').textContent = `${list.length}건 표시 · 전체 ${data.items.length}건(최근 180일)`;
    $('list').innerHTML = list.slice(0, shown).map(x => {
      const c = x.cat[0] || 'emso';
      const tags = x.cat.map(k => `<span class="c" style="--tc:${CAT[k]}">${esc(L.cat[k])}</span>`).join('') +
        x.region.map(k => `<span>${esc(L.region[k])}</span>`).join('');
      return `<li style="--c:${CAT[c]}"><div class="meta"><time datetime="${esc(x.date)}">${esc(x.date)}</time>` +
        `<span class="${x.kind === 'gov' ? 'gov' : ''}">${x.kind === 'gov' ? '정부 발표 · ' : ''}${esc(x.src)}</span></div>` +
        (x.title_ko ? `<a class="t has-ko" href="${esc(safeUrl(x.url))}" target="_blank" rel="noopener noreferrer" data-ko="${esc(x.title_ko)}" aria-describedby="ko-${esc(x.id)}">${esc(x.title)}</a><span class="ko-line" id="ko-${esc(x.id)}" lang="ko">${esc(x.title_ko)} <em>자동 번역</em></span>` :
          `<a class="t" href="${esc(safeUrl(x.url))}" target="_blank" rel="noopener noreferrer">${esc(x.title)}</a>`) +
        (x.excerpt ? `<p class="ex">${esc(x.excerpt)}</p>` : '') +
        `<div class="feed-tags">${tags}</div></li>`;
    }).join('');
    $('empty').hidden = list.length > 0;
    $('more').hidden = list.length <= shown;
  }

  // A안: 최근 7일 통계 배너(AI 미사용, 수집 데이터로 계산)
  const GENERIC = /^(electronic warfare|electronic-warfare|EW|전자전|jamming|jammer|electromagnetic|spectrum|재밍|방해|electronic attack)$/i;
  function weekly(d) {
    const box = $('week'); if (!box || !d.items.length) return;
    const s7 = daysAgo(6), s14 = daysAgo(13);
    const cur = d.items.filter(x => x.date >= s7), prev = d.items.filter(x => x.date >= s14 && x.date < s7);
    const L = d.labels, cnt = (arr, k, f) => arr.filter(x => x[f].includes(k)).length;
    const diff = n => n > 0 ? `<span class="up">+${n}</span>` : n < 0 ? `<span class="down">${n}</span>` : '<span class="eq">±0</span>';
    const max = Math.max(1, ...Object.keys(L.cat).map(k => cnt(cur, k, 'cat')));
    const cats = Object.keys(L.cat).map(k => {
      const c = cnt(cur, k, 'cat'), p = cnt(prev, k, 'cat');
      return `<li><span class="nm">${esc(L.cat[k])}</span><span class="bar" style="background:linear-gradient(90deg, ${CAT[k]} ${Math.round(c / max * 100)}%, var(--soft) 0)"></span><b>${c}</b>${diff(c - p)}</li>`;
    }).join('');
    const regs = Object.keys(L.region).map(k => [k, cnt(cur, k, 'region')]).filter(r => r[1]).sort((a, b) => b[1] - a[1]).slice(0, 4)
      .map(([k, n]) => `<span class="chip">${esc(L.region[k])} ${n}</span>`).join('') || '<span class="chip">—</span>';
    const kc = {}; cur.forEach(x => (x.keys || []).forEach(k => { if (!GENERIC.test(k)) kc[k] = (kc[k] || 0) + 1; }));
    const keys = Object.entries(kc).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([k, n]) => `<span class="chip k">${esc(k)} ${n}</span>`).join('') || '<span class="chip">—</span>';
    const fmt = s => s.slice(5).replace('-', '.');
    box.innerHTML = `<h3>이번 주 동향 <small>${fmt(s7)}~${fmt(daysAgo(0))} · 최근 7일 ${cur.length}건 ${diff(cur.length - prev.length)} <em>전주 대비</em></small></h3>` +
      `<div class="wk-grid"><ul class="wk-cats">${cats}</ul><div class="wk-side"><p><b>많이 나온 지역</b>${regs}</p><p><b>자주 나온 용어</b>${keys}</p></div></div>` +
      `<p class="wk-note">수집 데이터로 자동 계산한 통계(AI 요약 아님) · 한 기사가 여러 분류에 걸릴 수 있음</p>`;
    box.hidden = false;
  }

  function reset() { shown = PAGE; render(); }

  function init(d) {
    data = d;
    $('updated').textContent = d.updated || '—';
    $('last7').textContent = `${d.stats.last7}건`;
    $('last30').textContent = `${d.stats.last30}건`;
    $('gov').textContent = `${d.stats.gov}건`;
    const sel = $('region');
    Object.entries(d.labels.region).forEach(([k, v]) => {
      if (d.stats.region[k]) sel.insertAdjacentHTML('beforeend', `<option value="${esc(k)}">${esc(v)} (${d.stats.region[k]})</option>`);
    });
    $('cats').addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      cat = b.dataset.cat;
      $('cats').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b));
      reset();
    });
    ['region', 'days'].forEach(k => $(k).addEventListener('change', reset));
    $('govonly').addEventListener('change', reset);
    $('q').addEventListener('input', reset);
    $('more').addEventListener('click', () => { shown += PAGE; render(); });
    weekly(d);
    render();
  }


  // 주간 분석(AI 초안 → 연구자 검토 후 게시, 데이터: data/ew-feed/weekly.json)
  const SYS = { soj: ['원거리 지원', 'soj'], ej: ['근접 호위', 'ej'], spj: ['자체보호', 'spj'], emso: ['EMSO·기타', 'emso'] };
  const CHK = { gov: ['정부 원문 확인', 'gov'], company: ['업체 발표 · 정부 미확인', 'co'], media: ['보도만 ⚠', 'md'] };
  const ST = { '변화 없음': 'same', '강화': 'up', '약화': 'down', '새 신호': 'new' };
  function weekHtml(w) {
    const hl = w.highlights.map((h, i) => {
      const s = SYS[h.sys] || SYS.emso, c = CHK[h.check] || CHK.media;
      const maps = h.maps.map(([href, t]) => `<a href="${esc(href)}">${esc(t)}</a>`).join(' · ');
      const refs = h.refs.map(r => `<li><a href="${esc(r.url)}" target="_blank" rel="noopener noreferrer">${esc(r.title)}</a> <span>${esc(r.src)} · ${esc(r.date.slice(5).replace('-', '.'))}</span></li>`).join('');
      return `<li class="ana-hl s-${s[1]}"><div class="ana-hl-top"><span class="n">${i + 1}</span><span class="tag s-${s[1]}">${s[0]}</span><span class="chk ${c[1]}">${c[0]}</span></div>` +
        `<h5>${esc(h.title)}</h5><p>${esc(h.summary)}</p><p class="map"><b>보고서 연결</b> ${maps}</p>${(h.impact || []).length ? `<p class="map"><b>후속 연구</b> <a href="#follow-title">${h.impact.map(esc).join(' · ')} 근거로 반영</a></p>` : ''}` +
        `<details><summary>근거 기사 ${h.refs.length}건</summary><ul class="ana-refs">${refs}</ul></details></li>`;
    }).join('');
    const sig = w.signals.map(g => `<tr><th scope="row">${esc(g.name)}</th><td><span class="st ${ST[g.state] || 'same'}">${esc(g.state)}</span></td><td>${esc(g.note)}</td></tr>`).join('');
    const sy = ['soj', 'ej', 'spj'].map(k => `<li class="s-${k}"><b>${SYS[k][0]}</b><span>${esc(w.systems[k])}</span></li>`).join('');
    const st = w.status;
    const cand = st.candidates.length ? `<ul>${st.candidates.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
    const todo = st.todo.length ? `<ul class="ana-todo">${st.todo.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '';
    const img = w.img ? `<figure class="ana-img"><a href="${esc(w.img.src)}" target="_blank" rel="noopener"><img src="${esc(w.img.thumb || w.img.src)}" alt="${esc(w.label)} 주간 분석 한 장 요약" loading="lazy" width="480" height="270"></a><figcaption>한 장 요약 이미지 — 눌러서 크게 보기·내려받기(팀 공유용)</figcaption></figure>` : '';
    return `<div class="ana-top">${img}<p class="ana-lead">${esc(w.lead)}</p></div>` +
      `<h4>① 이번 주 핵심 ${w.highlights.length}건</h4><ol class="ana-hls">${hl}</ol>` +
      `<h4>② 관찰 신호 점검</h4><div class="ana-tbl"><table><thead><tr><th scope="col">신호</th><th scope="col">이번 주</th><th scope="col">근거</th></tr></thead><tbody>${sig}</tbody></table></div>` +
      `<h4>③ 하위전력체계별 동향</h4><ul class="ana-sys">${sy}</ul>` +
      `<h4>④ 확인 상태</h4><p class="ana-st"><span class="chk gov">정부 원문 ${st.gov}건</span><span class="chk co">업체 발표 ${st.company}건</span><span class="chk md">보도만 ${st.media}건</span></p>` +
      `<p class="ana-note">${esc(st.note)}</p>${cand}${todo}` +
      (w.others ? `<p class="ana-others"><b>그 밖에</b> ${esc(w.others)}</p>` : '');
  }
  function analysis() {
    const box = $('analysis'); if (!box) return;
    fetch('data/ew-feed/weekly.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : Promise.reject(r.status)).then(d => {
      if (!d.weeks || !d.weeks.length) return;
      const ws = d.weeks.slice().sort((a, b) => b.week.localeCompare(a.week));
      const head = w => `<summary><span class="wk">${esc(w.label)}</span> 주간 분석 <small>수집 ${w.total}건 · 정부 ${w.gov}건 · ${esc(w.written)} 작성</small></summary>`;
      box.innerHTML = `<header><span class="feed-badge">AI 초안 · 연구자 검토 후 게시</span><h3 id="feed-ana-title">주간 분석</h3>` +
        `<p>한 주 수집분을 보고서의 세 하위전력체계와 관찰 신호에 맞춰 읽은 결과입니다. 미검증 보도를 바탕으로 한 판단이므로 근거로 쓰기 전에 원문을 확인합니다.</p></header>` +
        ws.map((w, i) => `<details class="ana-week"${i ? '' : ' open'}>${head(w)}<div class="ana-body">${weekHtml(w)}</div></details>`).join('') +
        (ws.length > 1 ? '' : '<p class="ana-past">지난 주 분석은 다음 주부터 접힌 상태로 쌓입니다.</p>');
      box.hidden = false;
    }).catch(() => {});
  }
  analysis();

  fetch('data/ew-feed/feed.json', { cache: 'no-cache' })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(init)
    .catch(() => {
      $('count').textContent = '아직 수집 결과가 없습니다. 첫 자동 수집 후 표시됩니다.';
    });
})();
