// The live question in the hero and the motion graph lower down. The texts and numbers are in the page (tools/a99_demo.mjs).
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var q = $('a99q');
  if (q && q.animate) question();
  if ($('a99lab')) graph();

  function question() {
    var T = JSON.parse($('a99t-text').textContent), cap = $('a99cap'), ctl = $('a99ctl'), finger = $('a99f'), area = q.querySelector('.qps');
    var opts = [].slice.call(q.querySelectorAll('.qo')), panels = [].slice.call(q.querySelectorAll('.qp'));
    var ans = +q.dataset.a, lure = +q.dataset.lure, timer = 0;

    function show(i) { panels.forEach(function (p) { p.classList.toggle('on', +p.dataset.p === i); }); }
    function answerIn() {
      opts.forEach(function (o, n) { if (n === ans) { o.classList.remove('dim'); o.classList.add('yes'); } });
      q.classList.remove('half');
      cap.textContent = T.end;
    }
    /** Picks option i. `wait`: how long the reason stands alone before the right answer shows (-1: the show decides). */
    function pick(i, wait) {
      clearTimeout(timer);
      opts.forEach(function (o, n) { o.className = 'qo' + (n === i ? (n === ans ? ' yes' : ' no') : ' dim'); o.setAttribute('aria-pressed', n === i); });
      q.classList.toggle('half', i !== ans && !!wait);
      if (wait) cap.textContent = '';
      show(i);
      if (i === ans || !wait) answerIn(); else if (wait > 0) timer = setTimeout(answerIn, wait);
    }
    function clear() {
      clearTimeout(timer);
      opts.forEach(function (o) { o.className = 'qo'; o.removeAttribute('aria-pressed'); });
      q.classList.remove('half');
      show(-1);
      cap.textContent = ''; // the empty panel already asks for an answer
    }

    /* the short show: once, only while it is on screen, and never again after the first touch */
    var line = [
      [0, clear],
      [900, function () { point(opts[lure]); }],
      [1700, function () { press(); pick(lure, -1); }],
      [2500, function () { finger.classList.remove('show'); }],
      [4200, answerIn],
      [7400, end],
    ];
    var clock = 0, step = 0, last = 0, playing = false, paused = false, seen = false, mine = false, started = false, glowed = false, wait = 0;
    function point(o) {
      var a = q.getBoundingClientRect(), b = o.getBoundingClientRect();
      finger.style.transform = 'translate(' + (b.left - a.left + b.width * 0.5) + 'px,' + (b.top - a.top + b.height * 0.55) + 'px)';
      finger.classList.add('show');
    }
    function press() { finger.animate([{ scale: 1 }, { scale: 0.7 }, { scale: 1 }], { duration: 260, pseudoElement: '::before' }); }
    function mode(m) { ctl.className = m; ctl.setAttribute('aria-label', T[m]); ctl.title = T[m]; }
    function frame(now) {
      if (!playing) return;
      if (seen && !paused && !document.hidden) {
        clock += Math.min(now - last, 100);
        while (playing && step < line.length && clock >= line[step][0]) line[step++][1]();
      }
      last = now;
      requestAnimationFrame(frame);
    }
    function play() {
      clock = step = 0; paused = false; playing = started = true;
      area.setAttribute('aria-live', 'off');
      mode('pause'); last = performance.now(); requestAnimationFrame(frame);
    }
    function end() {
      playing = false; mode('replay'); q.classList.add('invite');
      var b = document.querySelector('.hero .duo a');
      if (!glowed && b) { glowed = true; b.animate([{ boxShadow: '0 0 0 0 rgba(15,118,110,0)' }, { boxShadow: '0 0 0 5px rgba(15,118,110,.45)' }, { boxShadow: '0 0 0 8px rgba(15,118,110,0)' }], { duration: 600, easing: 'ease-out' }); }
    }
    function take() {
      playing = false; mine = true; mode('reset'); area.setAttribute('aria-live', 'polite');
      finger.classList.remove('show'); q.classList.remove('invite');
    }
    opts.forEach(function (o, i) { o.addEventListener('click', function () { take(); pick(i, still ? 0 : 700); }); });
    ctl.addEventListener('click', function () {
      if (playing) { paused = !paused; mode(paused ? 'play' : 'pause'); }
      else if (mine || still) { take(); clear(); }
      else { q.classList.remove('invite'); play(); }
    });
    if (still) return mode('reset');
    mode('pause');
    new IntersectionObserver(function (es) {
      seen = es[es.length - 1].intersectionRatio >= 0.45;
      clearTimeout(wait);
      if (seen && !started && !mine) wait = setTimeout(function () { if (!mine) play(); }, 400);
    }, { threshold: [0, 0.45] }).observe(q);
  }

  function graph() {
    var lab = $('a99lab'), r = $('a99t'), out = $('a99to').querySelector('b'), lt = $('a99lt'), lv = $('a99lv');
    var k = lab.dataset.k.split(',').map(Number), V0 = k[0], A = k[1], TM = k[2], VM = k[3], L = k[4], R = k[5], TOP = k[6], BOT = k[7];
    var x = function (t) { return L + (t / TM) * (R - L); }, y = function (v) { return BOT - (v / VM) * (BOT - TOP); };
    var fill = lab.querySelector('.ar'), cut = lab.querySelector('.cu'), dot = lab.querySelector('.dt');
    function set(t, run) { // `run`: always one decimal while it plays, so the line does not jitter
      var v = V0 + A * t;
      out.textContent = Math.round(t * 10) / 10;
      lt.textContent = run ? t.toFixed(1) : out.textContent;
      lv.textContent = run ? v.toFixed(1) : Math.round(v * 10) / 10;
      fill.setAttribute('d', 'M' + x(0) + ' ' + y(0) + 'V' + y(V0) + 'L' + x(t) + ' ' + y(v) + 'V' + y(0) + 'Z');
      cut.setAttribute('d', 'M' + x(t) + ' ' + TOP + 'V' + BOT);
      dot.setAttribute('cx', x(t)); dot.setAttribute('cy', y(v));
      r.style.setProperty('--p', t / TM);
    }
    var hands = false;
    r.addEventListener('input', function () { hands = true; set(+r.value); });
    r.addEventListener('pointerdown', function () { hands = true; });
    set(+r.value);
    if (still || !window.IntersectionObserver) return;
    // plays once: the time runs from 0 to the question's 3 seconds
    var goal = +r.value;
    new IntersectionObserver(function (es, o) {
      if (!es[0].isIntersecting) return;
      o.disconnect();
      if (hands) return;
      var t0 = 0;
      requestAnimationFrame(function f(now) {
        t0 = t0 || now;
        if (hands) return;
        var p = Math.min(1, (now - t0) / 2400), e = p < 0.5 ? 2 * p * p : 1 - Math.pow(2 - 2 * p, 2) / 2;
        var t = Math.round(goal * e * 10) / 10;
        r.value = t; set(p < 1 ? goal * e : goal, p < 1);
        if (p < 1) requestAnimationFrame(f);
      });
    }, { threshold: 0.7 }).observe(lab);
  }
})();
