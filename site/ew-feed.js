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
    render();
  }

  fetch('data/ew-feed/feed.json', { cache: 'no-cache' })
    .then(r => r.ok ? r.json() : Promise.reject(r.status))
    .then(init)
    .catch(() => {
      $('count').textContent = '아직 수집 결과가 없습니다. 첫 자동 수집 후 표시됩니다.';
    });
})();
