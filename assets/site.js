/* Rytm site behaviour. Every block checks that its elements exist, so the same file runs on all pages. */
(function () {
  var PHASE = {
    menstruation: { idx: '01', label: 'Menstruation', ghost: 'Mens', col: '#C0526C', flood: '#ECC5CC', intensity: 40, mid: 3,
      lead: 'Vila eller lätt rörelse',
      why: 'Energin är låg och kroppen jobbar. Håll det lätt: promenad, rörlighet eller ett kort pass om du känner för det.' },
    follikel: { idx: '02', label: 'Follikelfas', ghost: 'Follikel', col: '#7BA88C', flood: '#CBDCCD', intensity: 100, mid: 9,
      lead: 'Bygg styrka — din starkaste fas',
      why: 'Stigande östrogen ger mer kraft och snabbare återhämtning. Perfekt för progressiv överbelastning och att slå rekord.' },
    agglossning: { idx: '03', label: 'Ägglossning', ghost: 'Ägglossning', col: '#C69B6D', flood: '#EAD6B8', intensity: 95, mid: 14,
      lead: 'Peak — kör tungt',
      why: 'Styrkan toppar. Ta ut svängarna på baslyften, men värm upp ordentligt då lederna är något mer sårbara.' },
    luteal: { idx: '04', label: 'Lutealfas', ghost: 'Luteal', col: '#9887C0', flood: '#D4CCE8', intensity: 65, mid: 21,
      lead: 'Jämnt och stadigt — teknik & volym',
      why: 'Energin sjunker mot slutet. Fokusera på teknik, rörlighet och medelhög volym. Lyssna på kroppen.' }
  };
  var EN = document.documentElement.lang === 'en';
  if (EN) { var T = {
    menstruation: ['Menstruation', 'Period', 'Rest or light movement', 'Energy is low and the body is working. Keep it light: a walk, mobility or a short session if you feel like it.'],
    follikel: ['Follicular phase', 'Follicular', 'Build strength: your strongest phase', 'Rising oestrogen gives more power and faster recovery. Well suited to progressive overload and personal bests.'],
    agglossning: ['Ovulation', 'Ovulation', 'Peak: go heavy', 'Strength peaks. Push the big lifts, but warm up properly since the joints are slightly more vulnerable.'],
    luteal: ['Luteal phase', 'Luteal', 'Even and steady: technique and volume', 'Energy drops towards the end. Focus on technique, mobility and moderate volume. Listen to your body.'] };
    Object.keys(T).forEach(function (k) { PHASE[k].label = T[k][0]; PHASE[k].ghost = T[k][1]; PHASE[k].lead = T[k][2]; PHASE[k].why = T[k][3]; }); }
  var ORDER = ['menstruation', 'follikel', 'agglossning', 'luteal'];
  function phaseOf(d) { return d <= 5 ? 'menstruation' : d <= 12 ? 'follikel' : d <= 15 ? 'agglossning' : 'luteal'; }

  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s) { return document.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(document.querySelectorAll(s)); };
  var frame = [];   /* functions run once per animation frame */

  /* ---------- mobile menu ---------- */
  var nav = $('.nav'), menuBtn = $('.menu-btn');
  if (nav && menuBtn) {
    menuBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      menuBtn.setAttribute('aria-expanded', String(open));
      menuBtn.textContent = EN ? (open ? 'Close' : 'Menu') : (open ? 'Stäng' : 'Meny');
    });
  }

  /* ---------- click through the app in the hero phone ---------- */
  $$('.phone.live').forEach(function (ph) {
    var tabs = Array.prototype.slice.call(ph.querySelectorAll('.tabbar button'));
    var screens = Array.prototype.slice.call(ph.querySelectorAll('.app'));
    tabs.forEach(function (b) {
      b.addEventListener('click', function () {
        tabs.forEach(function (x) { var on = x === b; x.classList.toggle('on', on); x.setAttribute('aria-selected', String(on)); });
        screens.forEach(function (sc) { sc.hidden = sc.dataset.screen !== b.dataset.tab; });
      });
    });
  });

  /* ---------- copy e-mail ---------- */
  $$('.copy').forEach(function (b) {
    b.addEventListener('click', function () {
      var text = b.dataset.copy, done = function () { b.textContent = (EN ? 'Copied' : 'Kopierad'); setTimeout(function () { b.textContent = (EN ? 'Copy address' : 'Kopiera adress'); }, 2000); };
      var fallback = function () {
        var el = b.parentNode.querySelector('.mail'); if (!el) return;
        var r = document.createRange(); r.selectNodeContents(el);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = (EN ? 'Selected' : 'Markerad');
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, fallback); else fallback();
    });
  });

  /* ---------- cycle engine: one day drives hero, ruler, curve, panel and calendar ---------- */
  if ($('[data-cycle]')) {
    var ticksEl = $('#ticks'), tickEls = [];
    if (ticksEl) for (var i = 1; i <= 28; i++) { var t = document.createElement('i'); t.dataset.p = phaseOf(i); ticksEl.appendChild(t); tickEls.push(t); }

    var KEYS = [[1, 40], [5, 42], [10, 100], [14, 95], [19, 65], [28, 62]];
    var intensityAt = function (d) {
      for (var k = 0; k < KEYS.length - 1; k++) {
        var a = KEYS[k], b = KEYS[k + 1];
        if (d <= b[0]) { var u = (d - a[0]) / (b[0] - a[0]); u = (1 - Math.cos(Math.PI * Math.max(0, u))) / 2; return a[1] + (b[1] - a[1]) * u; }
      }
      return KEYS[KEYS.length - 1][1];
    };
    var X = function (d) { return 40 + (d - 1) / 27 * 920; };
    var Y = function (v) { return 250 - v / 100 * 200; };
    var line = $('#curveLine'), dot = $('#curveDot'), rule = $('#curveRule');
    if (line) {
      var pts = [];
      for (var d = 1; d <= 28.001; d += .25) pts.push(X(d).toFixed(1) + ' ' + Y(intensityAt(d)).toFixed(1));
      line.setAttribute('d', 'M' + pts.join(' L'));
      $('#curveArea').setAttribute('d', 'M' + pts.join(' L') + ' L960 250 L40 250 Z');
    }

    var day = 2, current = null, shownDay = null, holdUntil = 0;
    var mark = $('#mark'), ghost = $('#ghost'), ghostSpan = ghost && ghost.firstElementChild, calCells = $$('.ph-cal i');
    var out = function (name, fn) { $$('[data-out="' + name + '"]').forEach(fn); };
    var setGhost = function (word, animate) {
      if (!ghost) return;
      var apply = function () { ghostSpan.textContent = word; ghost.style.setProperty('--len', Math.max(5, word.length)); };
      if (!animate || reduce || !ghostSpan.animate) { apply(); return; }
      ghostSpan.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translateY(-18%)' }], { duration: 380, easing: 'cubic-bezier(.4,0,.2,1)', fill: 'forwards' })
        .onfinish = function () {
          apply();
          ghostSpan.animate([{ opacity: 0, transform: 'translateY(22%)' }, { opacity: 1, transform: 'none' }], { duration: 900, easing: 'cubic-bezier(.22,1,.36,1)', fill: 'forwards' });
        };
    };
    var render = function () {
      var whole = Math.min(28, Math.max(1, Math.floor(day)));
      if (mark) mark.style.left = ((day - 1) / 28 * 100).toFixed(2) + '%';
      if (dot) {
        var cd = Math.min(28, day), cx = X(cd), cy = Y(intensityAt(cd));
        dot.setAttribute('cx', cx.toFixed(1)); dot.setAttribute('cy', cy.toFixed(1));
        rule.setAttribute('x1', cx.toFixed(1)); rule.setAttribute('x2', cx.toFixed(1)); rule.setAttribute('y1', (cy + 12).toFixed(1));
      }
      if (whole !== shownDay) {
        shownDay = whole;
        out('day', function (e) { e.textContent = whole; });
        out('day2', function (e) { e.textContent = (whole < 10 ? '0' : '') + whole; });
        calCells.forEach(function (c) { c.classList.toggle('today', Number(c.dataset.d) === whole); });
      }
      var key = phaseOf(whole);
      if (key !== current) {
        var first = current === null; current = key; var p = PHASE[key];
        root.style.setProperty('--phase', p.col); root.style.setProperty('--flood', p.flood); root.setAttribute('data-phase', key);
        setGhost(p.ghost, !first);
        out('idx', function (e) { e.textContent = p.idx; });
        out('label', function (e) { e.textContent = p.label; });
        out('lead', function (e) { e.textContent = p.lead; });
        out('why', function (e) { e.textContent = p.why; });
        out('intensity', function (e) { e.textContent = p.intensity; });
        out('meter', function (e) { e.style.transform = 'scaleX(' + p.intensity / 100 + ')'; });
        tickEls.forEach(function (el) { el.classList.toggle('cur', el.dataset.p === key); });
        $$('.phase-tab').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.p === key)); });
      }
    };
    var go = function (key) { day = PHASE[key].mid + .01; holdUntil = performance.now() + 10000; render(); };
    $$('.phase-tab').forEach(function (b) { b.addEventListener('click', function () { go(b.dataset.p); }); });
    var step = function (n) { go(ORDER[(ORDER.indexOf(current) + n + 4) % 4]); };
    if ($('#prev')) { $('#prev').addEventListener('click', function () { step(-1); }); $('#next').addEventListener('click', function () { step(1); }); }
    render();
    frame.push(function (now, dt) { if (now > holdUntil) { day += dt / 1000 * (28 / 30); if (day >= 29) day -= 28; render(); } });
  }

  /* ---------- statement words fill as you scroll ---------- */
  var man = $('#manifesto');
  if (man && !reduce) {
    man.innerHTML = man.textContent.trim().split(/\s+/).map(function (w) { return '<span class="w">' + w + '</span>'; }).join(' ');
    var words = $$('#manifesto .w');
    frame.push(function () {
      var r = man.getBoundingClientRect(), vh = window.innerHeight;
      var prog = Math.max(0, Math.min(1, (vh * .88 - r.top) / (r.height + vh * .38))), n = words.length;
      for (var i = 0; i < n; i++) words[i].style.opacity = Math.max(.16, Math.min(1, prog * (n + 2) - i)).toFixed(2);
    });
  }

  /* ---------- pointer parallax on the home hero ---------- */
  var hero = $('#hero.home'), tx = 0, ty = 0, px = 0, py = 0;
  if (hero && !reduce && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    hero.addEventListener('pointermove', function (e) {
      var r = hero.getBoundingClientRect();
      tx = ((e.clientX - r.left) / r.width - .5) * 2; ty = ((e.clientY - r.top) / r.height - .5) * 2;
    });
    hero.addEventListener('pointerleave', function () { tx = 0; ty = 0; });
    frame.push(function () {
      px += (tx - px) * .07; py += (ty - py) * .07;
      hero.style.setProperty('--px', px.toFixed(3)); hero.style.setProperty('--py', py.toFixed(3));
    });
  }

  /* ---------- three phones drift apart as the section scrolls ---------- */
  var trio = $('.trio');
  if (trio && !reduce) frame.push(function () {
    var r = trio.getBoundingClientRect(), vh = window.innerHeight;
    trio.style.setProperty('--sp', Math.max(-1, Math.min(1, ((r.top + r.height / 2) - vh / 2) / vh)).toFixed(3));
  });

  /* ---------- scroll story: swap the sticky phone's screen per step ---------- */
  var story = $('#story');
  if (story && 'IntersectionObserver' in window) {
    var sScreens = Array.prototype.slice.call(story.querySelectorAll('.story-phone .app'));
    var sTabs = Array.prototype.slice.call(story.querySelectorAll('.story-phone .tabbar span'));
    var sSteps = Array.prototype.slice.call(story.querySelectorAll('.story-step'));
    var showStep = function (st) {
      sSteps.forEach(function (x) { x.classList.toggle('on', x === st); });
      sScreens.forEach(function (a) { a.hidden = a.dataset.screen !== st.dataset.screen; });
      sTabs.forEach(function (t) { t.classList.toggle('on', t.dataset.tab === st.dataset.screen); });
    };
    showStep(sSteps[0]);
    /* the step whose middle is nearest the middle of the window owns the phone, whichever way you scroll */
    var sCur = sSteps[0];
    frame.push(function () {
      var mid = window.innerHeight / 2, best = null, bd = 1e9;
      sSteps.forEach(function (st) { var r = st.getBoundingClientRect(), d = Math.abs(r.top + r.height / 2 - mid); if (d < bd) { bd = d; best = st; } });
      if (best && best !== sCur) { sCur = best; showStep(best); }
    });
  }

  /* ---------- scroll progress and the floating call to action ---------- */
  var bar = $('.progress i'), fcta = $('.float-cta'), heroEl = $('#hero'), finalEl = $('.final');
  var onScroll = function () {
    var max = document.documentElement.scrollHeight - window.innerHeight;
    if (bar) bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(1, window.scrollY / max) : 0).toFixed(4) + ')';
    if (fcta && heroEl) {
      var past = heroEl.getBoundingClientRect().bottom < 80;
      var atEnd = finalEl && finalEl.getBoundingClientRect().top < window.innerHeight * .75;
      fcta.classList.toggle('show', past && !atEnd);
    }
  };
  window.addEventListener('scroll', onScroll, { passive: true }); window.addEventListener('resize', onScroll); onScroll();

  /* ---------- numbers count up when first seen ---------- */
  var nums = $$('.stats b');
  if (nums.length && !reduce && 'IntersectionObserver' in window) {
    var nio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; nio.unobserve(e.target);
        var el = e.target, to = parseInt(el.textContent, 10), s0 = performance.now();
        (function up(n) { var u = Math.min(1, (n - s0) / 1400); el.textContent = Math.round(to * (1 - Math.pow(1 - u, 3))); if (u < 1) requestAnimationFrame(up); })(s0);
      });
    }, { threshold: .6 });
    nums.forEach(function (n) { nio.observe(n); });
  }

  if (!reduce && frame.length) {
    var last = performance.now();
    (function loop(now) {
      var dt = Math.min(100, now - last); last = now;
      for (var i = 0; i < frame.length; i++) frame[i](now, dt);
      requestAnimationFrame(loop);
    })(last);
  }

  /* ---------- exercise steps cycle ---------- */
  var steps = $$('#steps li'), si = 0;
  if (steps.length && !reduce) setInterval(function () { steps[si].classList.remove('on'); si = (si + 1) % steps.length; steps[si].classList.add('on'); }, 2400);

  /* ---------- kcal count-up in the hero phone ---------- */
  var kt = $('#kcalTop');
  if (kt && !reduce) {
    var t0 = performance.now() + 900;
    (function tick(n) {
      var u = Math.max(0, Math.min(1, (n - t0) / 1800)), v = Math.round(1440 * (1 - Math.pow(1 - u, 3)));
      kt.textContent = v >= 1000 ? Math.floor(v / 1000) + ' ' + String(v % 1000).padStart(3, '0') : v;
      if (u < 1) requestAnimationFrame(tick);
    })(performance.now());
  }

  /* ---------- water glasses ---------- */
  var glasses = $$('#glasses i'), waterN = $('#waterN'), water = $('.c-water');
  function fillWater() {
    if (!glasses.length) return;
    var n = 0;
    (function next() {
      if (n >= 6) return;
      glasses[n].classList.add('full'); n++; waterN.textContent = n;
      setTimeout(next, reduce ? 0 : 320);
    })();
  }

  /* ---------- reveal: hide only what is below the fold, then bring it in ---------- */
  if ('IntersectionObserver' in window && !reduce) {
    var vh0 = window.innerHeight;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.remove('pre'); io.unobserve(e.target);
        if (e.target === water) setTimeout(fillWater, 400);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.rv').forEach(function (el, i) {
      if (el.getBoundingClientRect().top > vh0 * .92) { el.classList.add('pre'); el.style.transitionDelay = (i % 3) * 90 + 'ms'; }
      else if (el === water) fillWater();
      io.observe(el);
    });
    setTimeout(function () { $$('.pre').forEach(function (el) { el.classList.remove('pre'); }); }, 6000);
  } else { fillWater(); }

  /* Cookie choice: Google Analytics is only loaded after a yes. The choice is kept in this browser and can be changed from the footer. */
  (function () {
    var KEY = 'rytm-kakor', get = function () { try { return localStorage.getItem(KEY); } catch (e) { return null; } }, put = function (v) { try { localStorage.setItem(KEY, v); } catch (e) { /* the choice then lasts for this page only */ } };
    var T = EN ? ['We use cookies from Google Analytics to see how the site is used, and only if you say yes.', 'Accept', 'No thanks', 'Read more', 'Cookies'] : ['Vi använder kakor från Google Analytics för att se hur sajten används, och bara om du säger ja.', 'Godkänn', 'Nej tack', 'Läs mer', 'Kakor'];
    var bar = null;
    function close() { if (bar) { bar.remove(); bar = null; } }
    function show() {
      if (bar) return; bar = document.createElement('div'); bar.className = 'kakor'; bar.setAttribute('role', 'dialog'); bar.setAttribute('aria-label', T[4]);
      bar.innerHTML = '<p></p><div><button type="button" class="btn small" data-k="ja"></button><button type="button" class="btn small nej" data-k="nej"></button></div>';
      var p = bar.querySelector('p'), a = document.createElement('a'); p.textContent = T[0] + ' '; a.href = 'din-data.html'; a.textContent = T[3]; p.appendChild(a);
      bar.querySelector('[data-k=ja]').textContent = T[1]; bar.querySelector('[data-k=nej]').textContent = T[2];
      bar.addEventListener('click', function (ev) { var k = ev.target.getAttribute && ev.target.getAttribute('data-k'); if (!k) return; put(k); if (k === 'ja' && window.rytmGA) window.rytmGA(); close(); });
      document.body.appendChild(bar);
    }
    if (!get()) show();
    document.addEventListener('click', function (ev) { var t = ev.target.closest && ev.target.closest('[data-kakor]'); if (t) show(); });
  })();
})();
