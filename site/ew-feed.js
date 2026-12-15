(() => {
  const root = document.getElementById('s-feed');
  if (!root) return;
  const $ = k => root.querySelector(`[data-feed="${k}"]`);
  const CAT = { soj: 'var(--soj)', ej: 'var(--ej)', spj: 'var(--spj)', emso: 'var(--muted)' };
  const PAGE = 30;
  let data = null, cat = '', shown = PAGE;

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '#';
  // 영문 기사: Google 번역으로 열기(기사 직접 링크는 페이지 번역, Google 뉴스 경유 링크는 제목 번역)
  const koUrl = x => /^https?:\/\/news\.google\.com\//i.test(x.url || '')
    ? 'https://translate.google.com/?sl=en&tl=ko&op=translate&text=' + encodeURIComponent(x.title)
    : 'https://translate.google.com/translate?sl=auto&tl=ko&u=' + encodeURIComponent(x.url);
  const daysAgo = n => { const d = new Date(Date.now() + 9 * 3600e3 - n * 864e5); return d.toISOString().slice(0, 10); };

  function filtered() {
    const region = $('region').value, days = +$('days').value, gov = $('govonly').checked;
    const q = $('q').value.trim().toLowerCase();
    const since = days ? daysAgo(days) : '';
    return data.items.filter(x =>
      (!cat || x.cat.includes(cat)) && (!region || x.region.includes(region)) &&
      (!gov || x.kind === 'gov') && (!since || x.date >= since) &&
      (!q || `${x.title} ${x.src} ${x.excerpt} ${(x.keys || []).join(' ')}`.toLowerCase().includes(q)));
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
        `<a class="t" href="${esc(safeUrl(x.url))}" target="_blank" rel="noopener noreferrer">${esc(x.title)}</a>` +
        (x.excerpt ? `<p class="ex">${esc(x.excerpt)}</p>` : '') +
        `<div class="feed-tags">${tags}${x.lang === 'en' ? `<a class="ko" href="${esc(koUrl(x))}" target="_blank" rel="noopener noreferrer" title="Google 번역으로 열기">한글로 보기 ↗</a>` : ''}</div></li>`;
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

  fetch('data/ew-feed/feed.json', { cache: 'no-cache' })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(init)
    .catch(() => {
      $('count').textContent = '아직 수집 결과가 없습니다. 첫 자동 수집 후 표시됩니다.';
    });
})();
