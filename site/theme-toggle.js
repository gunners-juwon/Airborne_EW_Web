/* 일반/다크 모드 선택 버튼 — 처음에는 기기 설정을 따르고, 누르면 선택을 이 브라우저에 기억 */
(function () {
  var KEY = 'ew-theme';
  var root = document.documentElement;
  var mq = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;

  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function store(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }
  function current() {
    var t = root.getAttribute('data-theme');
    if (t === 'dark' || t === 'light') return t;
    return mq && mq.matches ? 'dark' : 'light';
  }

  var css = '.theme-toggle{position:fixed;right:max(16px,env(safe-area-inset-right,0px));bottom:max(16px,env(safe-area-inset-bottom,0px));z-index:50;' +
    'display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 16px;border-radius:999px;cursor:pointer;' +
    'font:600 13px/1 var(--f-body,system-ui,sans-serif);color:var(--ink);background:var(--surface,#fff);' +
    'border:1px solid var(--line);box-shadow:0 4px 14px rgba(0,0,0,.18)}' +
    '.theme-toggle:hover{background:var(--soft)}' +
    '.theme-toggle:focus-visible{outline:2px solid var(--soj,#0d6e6e);outline-offset:2px}' +
    '.theme-toggle svg{width:16px;height:16px;flex:none}' +
    '@media (max-width:600px){.theme-toggle{width:44px;padding:0;justify-content:center}.theme-toggle span{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}}' +
    '@media print{.theme-toggle{display:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>';
  var SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';

  var btn = document.createElement('button');
  btn.type = 'button';
  btn.className = 'theme-toggle';
  function paint() {
    var dark = current() === 'dark';
    btn.innerHTML = (dark ? SUN : MOON) + '<span>' + (dark ? '일반 모드' : '다크 모드') + '</span>';
    btn.setAttribute('aria-label', dark ? '일반 모드로 전환' : '다크 모드로 전환');
    btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
  }
  btn.addEventListener('click', function () {
    var next = current() === 'dark' ? 'light' : 'dark';
    root.setAttribute('data-theme', next);
    store(next);
    paint();
    window.dispatchEvent(new CustomEvent('themechange', { detail: next }));
  });
  if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (!saved()) paint(); });
  paint();
  document.body.appendChild(btn);
})();
