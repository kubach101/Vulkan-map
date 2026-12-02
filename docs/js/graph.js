/* Interaktywny graf pojęć (SVG, bez bibliotek).
 * Układ: drzewo poziome (korzeń po lewej), rozwijane kliknięciem.
 * Dodatkowo przerywane linie pokazują powiązania między gałęziami dla zaznaczonego pojęcia. */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var ROW_H = 46, NODE_H = 34, COL_GAP = 70, PAD_L = 12, DOTS_W = 30, EXP_W = 26;
  var MIN_K = 0.2, MAX_K = 2;

  function svgEl(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    if (attrs) for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function ease(t) { return t < .5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2; }
  var reduce = (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) || /[?&]still\b/.test(location.search);

  function Graph(opts) {
    var self = this;
    var svg = opts.svg, stage = opts.stage;
    var gView = svg.querySelector('#viewport'), gNodes = svg.querySelector('#nodes'),
        gLinks = svg.querySelector('#links'), gRel = svg.querySelector('#links-rel');
    var onSelect = opts.onSelect || function () {}, isLearned = opts.isLearned || function () { return false; };

    // ---- model ----
    var byId = {}, root = null;
    opts.concepts.forEach(function (c) {
      byId[c.id] = { id: c.id, c: c, kids: [], parent: null, x: 0, y: 0, a: 0, tx: 0, ty: 0, ta: 0, w: 120, depth: 0, shown: false, dom: null };
    });
    opts.concepts.forEach(function (c) {
      var n = byId[c.id];
      if (c.parent) { n.parent = byId[c.parent]; n.parent.kids.push(n); } else root = n;
    });
    var expanded = new Set([root.id]);
    var selected = null, vis = [];
    var view = { x: 0, y: 0, k: 1 }, vTarget = null;

    // ---- pomiar tekstu ----
    var ctx = document.createElement('canvas').getContext('2d');
    ctx.font = '500 13.5px ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif';
    function measure(t) { return Math.ceil(ctx.measureText(t).width * 1.05); }

    function widthOf(n) {
      var w = PAD_L + DOTS_W + measure(n.c.title) + 12;
      if (n.kids.length) w += EXP_W;
      if (isLearned(n.c.id)) w += 18;
      if (n === root) w -= DOTS_W - 6;
      return w;
    }

    // ---- DOM węzła ----
    function build(n) {
      var c = n.c;
      var g = svgEl('g', { 'class': 'node' + (n === root ? ' root' : ''), tabindex: 0, role: 'treeitem', 'data-id': c.id }, gNodes);
      var rect = svgEl('rect', { 'class': 'box', x: 0, y: -NODE_H / 2, height: NODE_H, rx: 9 }, g);
      var dots = [];
      if (n !== root) for (var i = 0; i < 3; i++) {
        var d = svgEl('circle', { 'class': 'dpip', cx: PAD_L + 4 + i * 9, cy: 0, r: 3 }, g);
        d.style.setProperty('--c', i < c.diff ? 'var(--d' + c.diff + ')' : 'var(--line)');
        dots.push(d);
      }
      var label = svgEl('text', { 'class': 'label', y: 0 }, g); label.textContent = c.title;
      var exp = null, cnt = null;
      if (n.kids.length) {
        exp = svgEl('circle', { 'class': 'exp', cy: 0, r: 10 }, g);
        cnt = svgEl('text', { 'class': 'count', y: 0 }, g);
      }
      var check = svgEl('path', { 'class': 'check', d: 'M-4 0 L-1 3 L4 -3' }, g);
      n.dom = { g: g, rect: rect, label: label, exp: exp, cnt: cnt, check: check };
      g.addEventListener('click', function () { self.toggle(c.id, true); });
      g.addEventListener('focus', function () { if (selected !== c.id) { setSelected(c.id); onSelect(c.id, 'focus'); } });
      g.addEventListener('keydown', function (e) { onKey(e, n); });
    }

    function sizeNode(n) {
      n.w = widthOf(n);
      var d = n.dom, c = n.c;
      d.rect.setAttribute('width', n.w);
      d.label.setAttribute('x', n === root ? PAD_L : PAD_L + DOTS_W);
      var learned = isLearned(c.id);
      d.g.classList.toggle('learned', learned);
      d.check.style.display = learned ? '' : 'none';
      var right = n.w - 10;
      if (d.exp) { d.exp.setAttribute('cx', n.w - 6 - 10); d.cnt.setAttribute('x', n.w - 16); right = n.w - EXP_W - 10; }
      if (learned) d.check.setAttribute('transform', 'translate(' + (right - 7) + ' 0)');
      d.g.setAttribute('aria-label', c.title + ', ' + window.VkI18n.t('level') + ': ' + window.VkI18n.t('d' + c.diff));
    }

    function updateOpenState(n) {
      var open = expanded.has(n.id), d = n.dom;
      d.g.classList.toggle('open', open);
      if (d.cnt) d.cnt.textContent = open ? '−' : String(n.kids.length);
      if (n.kids.length) d.g.setAttribute('aria-expanded', open ? 'true' : 'false');
    }

    // ---- układ ----
    function layout() {
      vis = [];
      var leaf = 0, maxW = [];
      (function walk(n, depth) {
        n.depth = depth; vis.push(n);
        if (!n.dom) build(n);
        maxW[depth] = Math.max(maxW[depth] || 0, n.w = widthOf(n));
        var kids = expanded.has(n.id) ? n.kids : [];
        if (!kids.length) n.ty = leaf++ * ROW_H;
        else { kids.forEach(function (k) { walk(k, depth + 1); }); n.ty = (kids[0].ty + kids[kids.length - 1].ty) / 2; }
      })(root, 0);
      var xs = [0];
      for (var i = 1; i < maxW.length; i++) xs[i] = xs[i - 1] + maxW[i - 1] + COL_GAP;
      var visSet = new Set();
      vis.forEach(function (n) {
        n.tx = xs[n.depth]; n.ta = 1; visSet.add(n.id);
        sizeNode(n); updateOpenState(n);
        if (!n.shown) { // nowy: wyjedź z miejsca rodzica
          n.shown = true; n.dom.g.style.display = '';
          var p = n.parent;
          n.x = p ? p.x : n.tx; n.y = p ? p.y : n.ty; n.a = 0;
        }
      });
      Object.keys(byId).forEach(function (id) {
        var n = byId[id];
        if (visSet.has(id)) return;
        if (n.shown) { // znika: zjedź do rodzica
          var p = n.parent; while (p && !visSet.has(p.id)) p = p.parent;
          n.tx = p ? p.tx : n.tx; n.ty = p ? p.ty : n.ty; n.ta = 0;
        }
      });
    }

    // ---- rysowanie ----
    function linkPath(p, c) {
      var x1 = p.x + p.w, y1 = p.y, x2 = c.x, y2 = c.y, mx = (x1 + x2) / 2;
      return 'M' + x1 + ' ' + y1 + 'C' + mx + ' ' + y1 + ' ' + mx + ' ' + y2 + ' ' + x2 + ' ' + y2;
    }
    var linkEls = {};
    function draw() {
      Object.keys(byId).forEach(function (id) {
        var n = byId[id];
        if (!n.shown) return;
        n.dom.g.setAttribute('transform', 'translate(' + n.x.toFixed(1) + ' ' + n.y.toFixed(1) + ')');
        n.dom.g.style.opacity = n.a.toFixed(2);
        if (n.parent) {
          var l = linkEls[id];
          if (!l) { l = linkEls[id] = svgEl('path', { 'class': 'link' }, gLinks); }
          l.setAttribute('d', linkPath(n.parent, n));
          l.style.opacity = n.a.toFixed(2);
          l.classList.toggle('active', !!selected && (id === selected || n.parent.c.id === selected));
        }
      });
      drawRel();
      gView.setAttribute('transform', 'translate(' + view.x.toFixed(1) + ' ' + view.y.toFixed(1) + ') scale(' + view.k.toFixed(3) + ')');
    }
    function drawRel() {
      while (gRel.firstChild) gRel.removeChild(gRel.firstChild);
      Object.keys(byId).forEach(function (id) { byId[id].dom && byId[id].dom.g.classList.remove('relhl'); });
      if (!selected) return;
      var a = byId[selected];
      (a.c.links || []).forEach(function (rid) {
        var b = byId[rid];
        if (!b || !b.shown || b.ta === 0 || !a.shown) return;
        b.dom.g.classList.add('relhl');
        var ax, bx, bulge = 0;
        if (a.x < b.x) { ax = a.x + a.w; bx = b.x; }
        else if (a.x > b.x) { ax = a.x; bx = b.x + b.w; }
        else { ax = a.x + a.w; bx = b.x + b.w; bulge = 50; }
        var m = (ax + bx) / 2 + bulge * (ax > a.x ? 1 : -1);
        var d = 'M' + ax + ' ' + a.y + 'C' + (bulge ? ax + bulge : m) + ' ' + a.y + ' ' + (bulge ? bx + bulge : m) + ' ' + b.y + ' ' + bx + ' ' + b.y;
        svgEl('path', { 'class': 'rel', d: d }, gRel);
      });
    }

    // ---- animacja ----
    var raf = 0, anim = null;
    function startAnim() {
      var from = {};
      Object.keys(byId).forEach(function (id) { var n = byId[id]; from[id] = [n.x, n.y, n.a]; });
      var vFrom = { x: view.x, y: view.y, k: view.k };
      anim = { t0: performance.now(), dur: reduce ? 0 : 280, from: from, vFrom: vFrom };
      if (!raf) raf = requestAnimationFrame(tick);
    }
    function tick(now) {
      raf = 0;
      var t = anim.dur ? Math.min(1, (now - anim.t0) / anim.dur) : 1, e = ease(t);
      Object.keys(byId).forEach(function (id) {
        var n = byId[id], f = anim.from[id];
        if (!n.shown) return;
        n.x = f[0] + (n.tx - f[0]) * e; n.y = f[1] + (n.ty - f[1]) * e; n.a = f[2] + (n.ta - f[2]) * e;
        if (t === 1 && n.ta === 0) { n.shown = false; n.dom.g.style.display = 'none'; if (linkEls[id]) { gLinks.removeChild(linkEls[id]); delete linkEls[id]; } }
      });
      if (vTarget) {
        view.x = anim.vFrom.x + (vTarget.x - anim.vFrom.x) * e;
        view.y = anim.vFrom.y + (vTarget.y - anim.vFrom.y) * e;
        view.k = anim.vFrom.k + (vTarget.k - anim.vFrom.k) * e;
        if (t === 1) vTarget = null;
      }
      draw();
      if (t < 1) raf = requestAnimationFrame(tick); else anim = null;
    }
    // ---- widok ----
    function stageSize() { var r = stage.getBoundingClientRect(); return { w: r.width, h: r.height }; }
    // widoczny obszar grafu: na telefonie dolną część zasłania panel (bottom sheet)
    function viewSize() { var s = stageSize(); s.h = Math.max(120, s.h - (opts.getInset ? opts.getInset() : 0)); return s; }
    var narrow = function () { return stage.getBoundingClientRect().width < 640; };
    var compact = function () { return stage.getBoundingClientRect().width < 900; };
    function bbox(nodes) {
      var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
      nodes.forEach(function (n) {
        x0 = Math.min(x0, n.tx); x1 = Math.max(x1, n.tx + n.w);
        y0 = Math.min(y0, n.ty - NODE_H / 2); y1 = Math.max(y1, n.ty + NODE_H / 2);
      });
      return { x0: x0, y0: y0, x1: x1, y1: y1 };
    }
    // pokaż wskazane węzły w widoku, przesuwając/przybliżając minimalnie
    function reveal(nodes, allowZoomOut) {
      var s = viewSize(), b = bbox(nodes), m = narrow() ? 16 : 40;
      var k = view.k, bw = (b.x1 - b.x0) * k, bh = (b.y1 - b.y0) * k;
      if (allowZoomOut && (bw > s.w - 2 * m || bh > s.h - 2 * m)) {
        k = Math.max(compact() ? 0.6 : MIN_K, Math.min(k, (s.w - 2 * m) / (b.x1 - b.x0), (s.h - 2 * m - 30) / (b.y1 - b.y0)));
      }
      var x = view.x, y = view.y;
      var sx0 = b.x0 * k + x, sx1 = b.x1 * k + x, sy0 = b.y0 * k + y, sy1 = b.y1 * k + y;
      if (k !== view.k) { x = view.x; y = view.y; sx0 = b.x0 * k + x; sx1 = b.x1 * k + x; sy0 = b.y0 * k + y; sy1 = b.y1 * k + y; }
      if (sx1 > s.w - m) x -= sx1 - (s.w - m);
      if (sx0 < m) x += m - sx0;
      sy0 = b.y0 * k + y; sy1 = b.y1 * k + y;
      if (sy1 > s.h - m - 30) y -= sy1 - (s.h - m - 30);
      if (sy0 < m + 24) y += m + 24 - sy0;
      vTarget = { x: x, y: y, k: k };
    }
    this.fit = function (animate) {
      var s = viewSize(), b = bbox(vis), m = narrow() ? 14 : 48, mobile = narrow();
      var fitK = Math.min(1.1, (s.w - 2 * m) / (b.x1 - b.x0), (s.h - 2 * m - 30) / (b.y1 - b.y0));
      var k = Math.max(MIN_K, fitK);
      if (compact()) k = Math.max(k, 0.7);                                // na telefonie nie za drobno
      var cx = (b.x0 + b.x1) / 2 * k, cy = (b.y0 + b.y1) / 2 * k;
      var x = s.w / 2 - cx, y = s.h / 2 - cy + 8;
      if ((b.x1 - b.x0) * k > s.w - 2 * m) x = m - b.x0 * k;           // za szerokie: wyrównaj do lewej
      if ((b.y1 - b.y0) * k > s.h - 2 * m) y = m + 14 - b.y0 * k;      // za wysokie: wyrównaj do góry
      vTarget = { x: x, y: y, k: k };
      if (animate === false) { view = vTarget; vTarget = null; draw(); } else startAnim();
    };
    function zoomAt(px, py, factor) {
      var k = Math.max(MIN_K, Math.min(MAX_K, view.k * factor)); factor = k / view.k;
      view.x = px - (px - view.x) * factor; view.y = py - (py - view.y) * factor; view.k = k;
      vTarget = null; draw();
    }
    this.zoom = function (f) { var s = stageSize(); zoomAt(s.w / 2, s.h / 2, f); };

    // ---- pan / zoom wskaźnikami ----
    var pts = new Map(), pinch = null, moved = 0;
    svg.addEventListener('pointerdown', function (e) {
      if (e.target.closest && e.target.closest('.node')) return;
      svg.setPointerCapture(e.pointerId);
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved = 0;
      svg.classList.add('dragging');
      if (pts.size === 2) { var a = Array.from(pts.values()); pinch = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y); }
      vTarget = null;
    });
    svg.addEventListener('pointermove', function (e) {
      if (!pts.has(e.pointerId)) return;
      var p = pts.get(e.pointerId), dx = e.clientX - p.x, dy = e.clientY - p.y;
      moved += Math.abs(dx) + Math.abs(dy);
      p.x = e.clientX; p.y = e.clientY;
      if (pts.size === 1) { view.x += dx; view.y += dy; draw(); }
      else if (pts.size === 2) {
        var a = Array.from(pts.values()), d = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
        var r = stage.getBoundingClientRect();
        zoomAt((a[0].x + a[1].x) / 2 - r.left, (a[0].y + a[1].y) / 2 - r.top, d / pinch); pinch = d;
      }
    });
    function up(e) { pts.delete(e.pointerId); pinch = null; if (!pts.size) svg.classList.remove('dragging'); }
    svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);
    svg.addEventListener('wheel', function (e) {
      e.preventDefault();
      var r = stage.getBoundingClientRect();
      zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0016)));
    }, { passive: false });
    svg.addEventListener('click', function (e) { if (!e.target.closest('.node') && moved < 5) self.deselect(); });

    // ---- klawiatura ----
    function onKey(e, n) {
      var i = vis.indexOf(n), t = null;
      switch (e.key) {
        case 'Enter': case ' ': e.preventDefault(); self.toggle(n.c.id, true); return;
        case 'ArrowDown': t = vis[i + 1]; break;
        case 'ArrowUp': t = vis[i - 1]; break;
        case 'ArrowLeft': if (expanded.has(n.id) && n.kids.length) { self.toggle(n.c.id, false); return; } t = n.parent; break;
        case 'ArrowRight':
          if (n.kids.length && !expanded.has(n.id)) { self.toggle(n.c.id, false); return; }
          t = n.kids[0]; break;
        case 'Home': t = vis[0]; break;
        case 'End': t = vis[vis.length - 1]; break;
        default: return;
      }
      e.preventDefault();
      if (t && t.dom) { t.dom.g.focus(); reveal([t], false); startAnim(); }
    }

    // ---- API ----
    function setSelected(id) {
      if (selected && byId[selected] && byId[selected].dom) byId[selected].dom.g.classList.remove('selected');
      selected = id;
      if (id && byId[id].dom) byId[id].dom.g.classList.add('selected');
    }
    this.toggle = function (id, select) {
      var n = byId[id];
      if (select) { setSelected(id); onSelect(id, 'click'); }
      if (!n.kids.length) { draw(); return; }
      if (expanded.has(id)) expanded.delete(id); else expanded.add(id);
      layout();
      reveal([n].concat(expanded.has(id) ? n.kids : []), true);
      startAnim();
    };
    this.reveal = function (id) { // rozwiń przodków, zaznacz, pokaż w widoku
      var n = byId[id], p = n.parent;
      while (p) { expanded.add(p.id); p = p.parent; }
      setSelected(id); layout(); reveal([n].concat(n.parent ? [n.parent] : []), true); startAnim();
      n.dom.g.focus({ preventScroll: true });
    };
    this.deselect = function () { if (selected) { setSelected(null); onSelect(null, 'blur'); draw(); } };
    this.select = function (id) { setSelected(id); draw(); };
    this.expandAll = function () { Object.keys(byId).forEach(function (id) { if (byId[id].kids.length) expanded.add(id); }); layout(); this.fit(); };
    this.collapseAll = function () { expanded = new Set([root.id]); layout(); this.fit(); };
    this.refresh = function () { layout(); startAnim(); };
    this.expandedCount = function () { return expanded.size; };
    this.visibleCount = function () { return vis.length; };
    this.node = function (id) { return byId[id]; };
    this.debug = function () { return vis.map(function (n) { return [n.c.id, Math.round(n.x), Math.round(n.y), n.a, n.shown, Math.round(n.w), 'd' + n.depth, 'tx' + Math.round(n.tx), 'ty' + Math.round(n.ty), 'k' + n.kids.length, 'p' + (n.parent ? n.parent.c.id : '-')].join(','); }).join(' | ') + ' view=' + JSON.stringify(view); };

    window.addEventListener('resize', function () { draw(); });
    layout();
    Object.keys(byId).forEach(function (id) { var n = byId[id]; n.x = n.tx; n.y = n.ty; n.a = n.ta; });
    vis.forEach(function (n) { n.a = 1; });
    this.fit(false);
    draw();
  }
  window.VkGraph = Graph;
})();
