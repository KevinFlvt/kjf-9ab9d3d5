/* Pour Jessie : interactions
   1. le fil rouge qui se tisse au défilement et allume les dates
   2. les photos qui se posent
   3. la question : « Non » qui s'échappe, « Oui » qui déclenche la suite
   Aucune dépendance externe : tout tient dans ce fichier. */
(() => {
  'use strict';

  const root = document.documentElement;
  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => Array.from(ctx.querySelectorAll(sel));
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const dev = /[?&]dev\b/.test(location.search);

  const username = 'Jessie';
  const password = 'Kevin';

  window.__pj = true; // signale au secours de index.html que le script est bien chargé

  const login = $('#login');
  const loginForm = $('#login-form');
  const loginError = $('#login-error');
  const loginFields = [$('#login-id'), $('#login-password'), $('button[type="submit"]', loginForm)];
  loginForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const username = $('#login-id').value;
    const password = $('#login-password').value;
    if (username === this.username && password === this.password) {
      login.hidden = true;
      root.classList.remove('auth-locked');
      main.inert = false;
      main.removeAttribute('aria-hidden');
      $('#start').focus();
      return;
    }
    loginError.hidden = false;
    $('#login-password').value = '';
    $('#login-password').focus();
  });
  loginForm.addEventListener('input', () => { loginError.hidden = true; });
  loginForm.addEventListener('keydown', (event) => {
    if (event.key !== 'Tab') return;
    if (event.shiftKey && document.activeElement === loginFields[0]) {
      event.preventDefault();
      loginFields[2].focus();
    } else if (!event.shiftKey && document.activeElement === loginFields[2]) {
      event.preventDefault();
      loginFields[0].focus();
    }
  });

  // Le mode ?dev saute l'écran verrouillé et surligne les textes à compléter
  if (dev) { root.classList.add('dev'); root.classList.remove('locked'); }
  try { history.scrollRestoration = 'manual'; } catch (e) { /* ignoré */ }
  // Si le script est arrivé très tard et que le secours a déjà débloqué la page, on ne ramène pas en haut
  if (!window.__unlocked) window.scrollTo(0, 0);

  const main = $('#story');
  const svg = $('#thread');
  const line = $('#thread-line');
  const ghost = $('#thread-ghost');
  const ask = $('#b-ask');
  const ring = $('.ring', ask);

  /* ------------------------------------------------------------------
     1. Le fil rouge
     Un seul tracé passe par chaque date (data-node) puis rejoint la bague.
     Sa longueur visible dépend du défilement, avec un léger effet d'inertie.
     ------------------------------------------------------------------ */
  let table = [];        // échantillons [longueur, y] pour retrouver la longueur à une hauteur donnée
  let total = 0;
  let nodes = [];        // [{ el, y }]
  let ringY = Infinity;
  let baseTop = 0;
  let drawn = 0;         // hauteur (dans main) jusqu'où le fil est tissé
  let raf = 0;
  let ringOn = false;

  function rebuild() {
    const box = main.getBoundingClientRect();
    baseTop = box.top + window.scrollY;
    const W = Math.round(box.width);
    const H = Math.round(main.offsetHeight);
    const rel = (el, f) => {
      const r = el.getBoundingClientRect();
      return r.top + window.scrollY - baseTop + r.height * f;
    };
    const rail = parseFloat(getComputedStyle(root).getPropertyValue('--rail')) || 24;

    const dates = $$('[data-node]');
    nodes = dates.map((el) => ({ el, y: rel(el, 0.5) }));

    // Le fil descend du haut de la page
    const pts = [{ x: rail, y: 0 }];
    nodes.forEach((n) => pts.push({ x: rail, y: n.y }));

    const rr = ring.getBoundingClientRect();
    const k = rr.width / 160;
    const end = { x: rr.left - box.left + 32 * k, y: rr.top + window.scrollY - baseTop + 110 * k, end: true };
    pts.push(end);
    ringY = end.y;

    let d = 'M' + pts[0].x.toFixed(1) + ',' + pts[0].y.toFixed(1);
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1];
      const p = pts[i];
      const dy = p.y - a.y;
      const bulge = (i % 2 ? 1 : -1) * Math.min(16, Math.max(6, dy * 0.05));
      const c1 = { x: a.x + bulge, y: a.y + dy * 0.34 };
      const c2 = p.end
        ? { x: p.x - Math.min(70, (p.x - a.x) * 0.8), y: p.y }
        : { x: p.x + bulge, y: a.y + dy * 0.7 };
      d += ' C' + [c1.x, c1.y, c2.x, c2.y, p.x, p.y].map((n) => n.toFixed(1)).join(' ');
    }

    svg.setAttribute('viewBox', '0 0 ' + W + ' ' + H);
    line.setAttribute('d', d);
    ghost.setAttribute('d', d);
    total = line.getTotalLength();
    line.style.strokeDasharray = total + ' ' + total;

    table = [];
    for (let len = 0; len < total; len += 5) table.push([len, line.getPointAtLength(len).y]);
    table.push([total, line.getPointAtLength(total).y]);
    paint();
  }

  function lenAt(y) {
    if (!table.length || y <= table[0][1]) return 0;
    let lo = 0;
    let hi = table.length - 1;
    if (y >= table[hi][1]) return total;
    while (hi - lo > 1) {
      const mid = (lo + hi) >> 1;
      if (table[mid][1] < y) lo = mid; else hi = mid;
    }
    const l0 = table[lo][0], y0 = table[lo][1];
    const l1 = table[hi][0], y1 = table[hi][1];
    return y1 === y0 ? l1 : l0 + (l1 - l0) * (y - y0) / (y1 - y0);
  }

  function paint() {
    line.style.strokeDashoffset = String(total - lenAt(drawn));
    for (const n of nodes) n.el.classList.toggle('on', drawn >= n.y);
    if (!ringOn && drawn >= ringY - 1) {
      ringOn = true;
      ask.classList.add('arrived');
    }
  }

  function frame() {
    raf = 0;
    const target = window.scrollY + window.innerHeight * 0.62 - baseTop;
    drawn = reduce ? target : drawn + (target - drawn) * 0.14;
    if (Math.abs(target - drawn) < 0.5) drawn = target;
    paint();
    if (drawn !== target) raf = requestAnimationFrame(frame);
  }
  function kick() { if (!raf) raf = requestAnimationFrame(frame); }

  let rbRaf = 0;
  function scheduleRebuild() {
    cancelAnimationFrame(rbRaf);
    rbRaf = requestAnimationFrame(() => { rebuild(); kick(); });
  }

  rebuild();
  kick();
  window.addEventListener('scroll', kick, { passive: true });
  window.addEventListener('resize', scheduleRebuild);
  if ('ResizeObserver' in window) new ResizeObserver(scheduleRebuild).observe(main);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(scheduleRebuild);

  /* ------------------------------------------------------------------
     Écran d'accueil : le défilement reste bloqué jusqu'au premier appui
     ------------------------------------------------------------------ */
  $('#start').addEventListener('click', () => {
    root.classList.remove('locked');
    requestAnimationFrame(() => {
      $('#b-2015').scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    });
  });

  /* ------------------------------------------------------------------
     2. Les photos se posent quand elles arrivent à l'écran
     ------------------------------------------------------------------ */
  const photos = $$('.photo');
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) { e.target.classList.add('landed'); io.unobserve(e.target); }
      });
    }, { threshold: 0.35 });
    photos.forEach((p) => io.observe(p));
  } else {
    photos.forEach((p) => p.classList.add('landed'));
  }

  /* ------------------------------------------------------------------
     3. La question
     ------------------------------------------------------------------ */
  const yes = $('#yes');
  const no = $('#no');
  const slot = no.parentElement;
  const hint = $('#hint');
  const finale = $('#finale');
  const question = $('#q');
  const theme = $('meta[name="theme-color"]');
  const lines = [
    'Hop, raté 😏',
    'Awa sa pa possib',
    'Pas par là…',
    'Tu es sûre ? 🤨',
    `Je ne fais qu'acte de présence`,
    'Tchiiiip',
    'Boum ça décolle.',
    'Option indisponible 😌',
    
  ];
  let dodges = 0;
  let loose = false;
  let answered = false;
  let lastDodge = 0;

  // Sort le bouton du flux de la page (sans que « Oui » bouge) pour pouvoir le déplacer
  function loosen() {
    if (loose) return;
    const r = no.getBoundingClientRect();
    const a = ask.getBoundingClientRect();
    slot.style.width = r.width + 'px';
    slot.style.height = r.height + 'px';
    no.classList.add('is-loose');
    no.style.left = (r.left - a.left) + 'px';
    no.style.top = (r.top - a.top) + 'px';
    no.getBoundingClientRect(); // force le calcul pour que le déplacement suivant soit animé
    loose = true;
  }

  // Cherche, parmi quelques positions au hasard, la plus éloignée du doigt
  function dodge(px, py, silent) {
    if (answered) return;
    loosen();
    const a = ask.getBoundingClientRect();
    const b = no.getBoundingClientRect();
    const y = yes.getBoundingClientRect();
    const margin = 14;
    const minX = margin;
    const maxX = Math.max(minX, a.width - b.width - margin);
    const minY = Math.max(0, hint.getBoundingClientRect().bottom - a.top + 14);
    const maxY = Math.max(minY, a.height - b.height - 24);
    const fromX = px == null ? b.left + b.width / 2 : px;
    const fromY = py == null ? b.top + b.height / 2 : py;
    const ox = y.left - a.left - 16, oy = y.top - a.top - 16;
    const ow = y.width + 32, oh = y.height + 32;

    let best = null;
    let bestDist = -1;
    for (let i = 0; i < 16; i++) {
      const x = minX + Math.random() * (maxX - minX);
      const t = minY + Math.random() * (maxY - minY);
      const overlapsYes = x < ox + ow && x + b.width > ox && t < oy + oh && t + b.height > oy;
      if (overlapsYes) continue;
      const dist = Math.hypot(x + b.width / 2 + a.left - fromX, t + b.height / 2 + a.top - fromY);
      if (dist > bestDist) { bestDist = dist; best = { x, y: t }; }
    }
    if (!best) best = { x: minX, y: maxY };
    no.style.left = best.x + 'px';
    no.style.top = best.y + 'px';

    if (!silent) {
      dodges++;
      lastDodge = performance.now();
      hint.textContent = lines[Math.min(dodges - 1, lines.length - 1)];
    }
  }

  no.addEventListener('pointerdown', (e) => { e.preventDefault(); dodge(e.clientX, e.clientY); });
  no.addEventListener('click', (e) => {
    e.preventDefault();
    if (performance.now() - lastDodge < 700) return; // le même appui a déjà fait fuir le bouton
    dodge();                                          // sinon : clavier ou lecteur d'écran
  });
  document.addEventListener('pointermove', (e) => {
    if (answered || e.pointerType !== 'mouse') return; // sur téléphone, seul l'appui compte
    const b = no.getBoundingClientRect();
    const d = Math.hypot(e.clientX - (b.left + b.width / 2), e.clientY - (b.top + b.height / 2));
    if (d < Math.max(b.width, 90)) dodge(e.clientX, e.clientY);
  });
  window.addEventListener('resize', () => { if (loose) dodge(null, null, true); });

  yes.addEventListener('click', () => {
    if (answered) return;
    answered = true;
    root.classList.add('yes');
    if (theme) theme.setAttribute('content', '#0D1A30');
    ask.classList.add('answered');
    no.hidden = true;
    try { if (navigator.vibrate) navigator.vibrate([40, 70, 40]); } catch (e) { /* ignoré */ }
    confetti();
    finale.hidden = false;
    setTimeout(() => {
      finale.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    }, reduce ? 0 : 1700);
  });

  /* ------------------------------------------------------------------
     Confettis (canvas maison, aucune bibliothèque)
     ------------------------------------------------------------------ */
  function confetti() {
    if (reduce) return;
    const cv = $('#confetti');
    const ctx = cv.getContext('2d');
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = window.innerWidth;
    const h = window.innerHeight;
    cv.width = w * dpr;
    cv.height = h * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const colors = ['#C41E3A', '#FF93A6', '#BFE6F5', '#F3F6FB', '#F2C14E'];
    const parts = [];
    const burst = (n, x, y, spread, power) => {
      for (let i = 0; i < n; i++) {
        const a = -Math.PI / 2 + (Math.random() - 0.5) * spread;
        const s = power * (0.55 + Math.random() * 0.6);
        parts.push({
          x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s,
          w: 6 + Math.random() * 7, h: 10 + Math.random() * 8,
          r: Math.random() * 6.28, vr: (Math.random() - 0.5) * 0.35,
          c: colors[i % colors.length], t: 0, ttl: 110 + Math.random() * 70
        });
      }
    };
    burst(70, w * 0.12, h * 0.92, 1.1, 17);
    burst(70, w * 0.88, h * 0.92, 1.1, 17);
    let pending = true;
    setTimeout(() => { burst(90, w * 0.5, h * 0.78, 1.6, 19); pending = false; }, 450);

    let last = performance.now();
    (function tick(now) {
      const dt = Math.min((now - last) / 16.67, 3);
      last = now;
      ctx.clearRect(0, 0, w, h);
      for (let i = parts.length - 1; i >= 0; i--) {
        const p = parts[i];
        p.vy += 0.32 * dt;
        p.vx *= Math.pow(0.985, dt);
        p.vy *= Math.pow(0.992, dt);
        p.x += p.vx * dt;
        p.y += p.vy * dt;
        p.r += p.vr * dt;
        p.t += dt;
        const fade = Math.max(0, 1 - Math.max(0, p.t - p.ttl * 0.65) / (p.ttl * 0.35));
        if (fade <= 0 || p.y > h + 40) { parts.splice(i, 1); continue; }
        ctx.save();
        ctx.globalAlpha = fade;
        ctx.translate(p.x, p.y);
        ctx.rotate(p.r);
        ctx.scale(1, Math.cos(p.t * 0.15 + i));
        ctx.fillStyle = p.c;
        ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h);
        ctx.restore();
      }
      if (parts.length || pending) requestAnimationFrame(tick);
      else ctx.clearRect(0, 0, w, h);
    })(last);
  }
})();
