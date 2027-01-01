/* Arena 99 site: three small helpers on the lesson and formula pages. No tests here (they are in the app), no tracking.
   1) the notation switch: Arabic or Latin formulas, kept on this device; 2) the print button; 3) long formulas fit the phone. */
(function () {
  var root = document.documentElement;
  function mark() {
    var en = root.getAttribute('data-m') !== 'ar';
    document.querySelectorAll('[data-set-m]').forEach(function (b) { b.setAttribute('aria-pressed', String((b.getAttribute('data-set-m') === 'en') === en)); });
  }
  function set(m) {
    root.setAttribute('data-m', m === 'ar' ? 'ar' : 'en');
    try { localStorage.setItem('a99-math', m); } catch (e) { /* private mode: the choice holds for this page */ }
    // an opened «?m=en» link must not undo a later choice on reload
    try { var u = new URL(location.href); if (u.searchParams.has('m')) { u.searchParams.delete('m'); history.replaceState(null, '', u); } } catch (e) { /* old browser */ }
    mark();
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('[data-set-m],[data-print]') : null;
    if (!b) return;
    if (b.hasAttribute('data-set-m')) return set(b.getAttribute('data-set-m'));
    var one = b.getAttribute('data-print');
    if (one) root.setAttribute('data-only', one);
    window.print();
  });
  // solutions are folded on screen and written out on paper
  var folded = [];
  window.addEventListener('beforeprint', function () {
    folded = [].slice.call(document.querySelectorAll('details:not([open])'));
    folded.forEach(function (d) { d.open = true; });
  });
  window.addEventListener('afterprint', function () {
    folded.forEach(function (d) { d.open = false; });
    folded = [];
    root.removeAttribute('data-only');
  });
  // a reaction cannot be split over two lines: on a small phone it is made smaller until it fits
  function fit() {
    document.querySelectorAll('html[lang=en] main .a99-m').forEach(function (m) {
      var w = m.clientWidth, s = m.scrollWidth;
      if (w && s > w + 1) m.style.fontSize = Math.max(0.55, Math.floor(95 * w / s) / 100) + 'em';
    });
  }
  document.addEventListener('toggle', fit, true);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  window.addEventListener('load', fit);
  mark();
})();
