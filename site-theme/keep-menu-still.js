// Keep the left-hand menu still when you move between pages.
//
// On every page load Material scrolls the menu so the current page's link sits in the middle of it. In a long section,
// such as Engineers > Build, that makes the menu jump each time you click a link low down the list. This script saves
// how far the menu was scrolled when you leave a page, and puts it back on the next page in the same tab (Engineers,
// Architects...). It lets Material centre the link only when the link would otherwise be out of sight: on a first
// visit, after switching tabs, or when the window has changed size.
//
// Material centres the link one animation frame after its script runs. This script loads straight after Material's,
// so it can take over the menu's scrollTo before then.
(function () {
  const wrap = document.querySelector('.md-sidebar--primary .md-sidebar__scrollwrap');
  if (!wrap) return;

  const activeTab = document.querySelector('.md-tabs__item--active .md-tabs__link');
  const tab = activeTab ? activeTab.textContent.trim() : '';
  const KEY = 'cdp-menu-scroll';

  let saved = null;
  try {
    saved = JSON.parse(sessionStorage.getItem(KEY));
  } catch (e) { /* no storage, or bad value: let Material centre the link */ }

  if (saved && saved.tab === tab) {
    const centre = wrap.scrollTo.bind(wrap);
    wrap.scrollTo = function (options) {
      delete wrap.scrollTo; // only take over the first call, the one made when the page loads
      const link = wrap.querySelector('.md-nav__link--active[href]');
      if (link) {
        const top = link.getBoundingClientRect().top - wrap.getBoundingClientRect().top + wrap.scrollTop;
        if (top >= saved.top && top + link.offsetHeight <= saved.top + wrap.clientHeight) {
          wrap.scrollTop = saved.top;
          return;
        }
      }
      centre(options);
    };
  }

  // pagehide also fires when the browser keeps the page for the back button, which beforeunload does not always.
  window.addEventListener('pagehide', () => {
    try {
      sessionStorage.setItem(KEY, JSON.stringify({ tab, top: wrap.scrollTop }));
    } catch (e) { /* no storage: nothing to keep */ }
  });
})();
