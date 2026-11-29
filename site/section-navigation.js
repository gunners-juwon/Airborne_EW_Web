(() => {
  const main = document.getElementById('main');
  const hero = document.getElementById('top');
  const nav = document.querySelector('.toc .in');
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const sections = links.map(link => document.getElementById(link.hash.slice(1)));
  const pager = document.getElementById('section-pager');
  const previous = pager.querySelector('[data-previous]');
  const next = pager.querySelector('[data-next]');
  const position = pager.querySelector('[data-position]');
  const pageTop = document.getElementById('section-top-link');
  const originalTitle = document.title;
  let currentIndex = 0;

  function setPagerLink(control, index, prefix) {
    const item = links[index];
    control.hidden = !item;
    if (item) {
      control.href = item.hash;
      control.textContent = prefix + item.textContent.trim();
    } else {
      control.removeAttribute('href');
      control.textContent = '';
    }
  }

  function targetFor(hash) {
    try {
      return document.getElementById(decodeURIComponent(hash.slice(1)));
    } catch {
      return null;
    }
  }

  function render(hash, { focus = false, initial = false } = {}) {
    const target = targetFor(hash);
    const section = target?.closest('main > section.sec');
    const index = sections.indexOf(section);
    if (index !== -1) currentIndex = index;
    else if (!hash || target === hero || !target) currentIndex = 0;

    const active = sections[currentIndex];
    sections.forEach(item => { item.hidden = item !== active; });
    hero.hidden = currentIndex !== 0;

    links.forEach((link, i) => {
      link.classList.toggle('on', i === currentIndex);
      if (i === currentIndex) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    });
    const selected = links[currentIndex];
    nav.scrollLeft += selected.getBoundingClientRect().left - nav.getBoundingClientRect().left
      - (nav.clientWidth - selected.offsetWidth) / 2;

    setPagerLink(previous, currentIndex - 1, '이전 · ');
    setPagerLink(next, currentIndex + 1, '다음 · ');
    position.textContent = `${currentIndex + 1} / ${sections.length}`;
    pager.hidden = false;
    pageTop.href = currentIndex === 0 ? '#top' : selected.hash;
    document.title = currentIndex === 0 ? originalTitle : `${selected.textContent.trim()} · ${originalTitle}`;

    if (initial && !hash) return;
    if (target && section === active) {
      for (let parent = target.parentElement; parent && parent !== active; parent = parent.parentElement) {
        if (parent.tagName === 'DETAILS') parent.open = true;
      }
    }

    const mainTarget = target === main;
    const pageStart = !target || target === hero || target === active;
    const destination = mainTarget ? main : pageStart ? (active.querySelector('h2') || active) : target;
    if (focus && destination) {
      if (!destination.matches('a[href], button, input, select, textarea, [tabindex]')) destination.tabIndex = -1;
      destination.focus({ preventScroll: true });
    }
    if (pageStart) window.scrollTo({ top: 0, behavior: 'instant' });
    else destination?.scrollIntoView({ block: 'start', behavior: 'instant' });
  }

  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const hash = link.hash;
    if (!targetFor(hash)) return;
    event.preventDefault();
    if (hash !== location.hash) history.pushState(null, '', hash);
    render(hash, { focus: true });
  });
  window.addEventListener('hashchange', () => render(location.hash));
  render(location.hash, { initial: true });
})();
