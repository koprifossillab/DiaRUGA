/* 오프라인 Diadiction — 서버가 하던 일 가운데 **브라우저가 대신하는 것** (374).
   화면은 뷰어를 구운 것 그대로이고, 여기 있는 것은 셋이다: 자료 받기(`DX.fetch`),
   항목 찾기(`DX.search`), 비교(`DX.compare`). `file://` 에서는 fetch 가 막혀 자료가
   `data/*.js` 로 나와 `DX.put` 을 부른다. 규칙은 `viewer/data.py`·`views.py` 의 두
   벌이다 — 굽고 나면 `tools/check_offline_site.py` 가 뷰어의 답과 맞춰 본다. */
(function () {
  var R = window.DXR || '', D = {}, waiting = {};
  var DX = window.DX = {root: R, data: D};
  DX.put = function (k, v) { D[k] = v; };
  // 옛 크롬은 file:// 에서 주소를 고치면 예외를 낸다 — 주소가 안 바뀔 뿐 화면은 돈다
  var rs = history.replaceState.bind(history);
  history.replaceState = function (a, b, c) { try { rs(a, b, c); } catch (e) { /* 위 */ } };

  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]; }); }
  function enc(p) { return p.split('/').map(encodeURIComponent).join('/'); }
  DX.img = function (rel, w) {
    var r = rel.replace(/^atlas\//, '').replace(/\.png$/i, '.jpg');
    return R + (w && w <= 300 && /\/p\d+\.jpg$/.test(r) ? 'thumb/' : 'img/') + enc(r);
  };
  DX.load = function (k) {
    if (D[k]) return Promise.resolve(D[k]);
    return waiting[k] || (waiting[k] = new Promise(function (ok, no) {
      var s = document.createElement('script');
      s.src = R + 'data/' + k + '.js';
      s.onload = function () { ok(D[k]); };
      s.onerror = function () { delete waiting[k]; no(new Error(k)); };
      document.head.appendChild(s);
    }));
  };

  // ── 거르개. 도감을 골랐으면 권역·시대는 안 본다(`data._atlas_scope`)
  function inside(w, areas, eras) { return (!areas.length || areas.indexOf(w[1]) >= 0) && (!eras.length || eras.indexOf(w[2]) >= 0); }
  function scope(keys, areas, eras) {
    if (keys.length) return function (w) { return keys.indexOf(w[0]) >= 0; };
    return function (w) { return inside(w, areas, eras); };
  }
  function uniq(a) { return a.filter(function (x, i) { return x && a.indexOf(x) === i; }); }
  function tree(T, ok) {
    var on = T.w.map(ok), out = [], g = null;
    T.s.forEach(function (s) {
      var n = 0, old = [];
      s[1].forEach(function (x) { if (on[x[0]]) { n += x[1]; old = old.concat(x[2]); } });
      if (!n) return;
      var i = s[0].indexOf(' '), gen = s[0].slice(0, i);
      if (!g || g[0] !== gen) out.push(g = [gen, []]);
      g[1].push([s[0].slice(i + 1), n, uniq(old).sort()]);
    });
    return out;
  }
  function suggest(I, q, ok) {
    q = q.trim().toLowerCase();
    if (q.length < 2) return [];
    var on = I.w.map(ok), by = {}, out = [];
    I.e.filter(function (e) { return e[1] && on[e[3]] && (e[1].toLowerCase().indexOf(q) >= 0 || e[0].toLowerCase().indexOf(q) >= 0); })
      .sort(function (a, b) { return a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : a[3] - b[3] || a[5] - b[5]; })
      .slice(0, 80).forEach(function (e) {
        var k = e[1].toLowerCase(), r = by[k], s = I.b[e[3]].short;
        if (!r) out.push(r = by[k] = {value: e[1], atlases: [], genus_guess: false});
        if (r.atlases.indexOf(s) < 0) r.atlases.push(s);
        r.genus_guess = r.genus_guess || !!e[4];
      });
    return out.slice(0, 20);
  }
  DX._tree = tree; DX._suggest = suggest; DX._scope = scope;
  // 뷰어의 `fetch` 자리. 주소는 `api:<이름>?…` 이다
  DX.fetch = function (u) {
    var m = /^api:(\w+)\??(.*)$/.exec(u), p = new URLSearchParams(m[2]);
    var ok = scope(p.getAll('atlas'), p.getAll('area'), p.getAll('era'));
    return DX.load(m[1] === 'suggest' ? 'index' : m[1]).then(function (d) {
      var v = m[1] === 'taxa' ? {genera: tree(d, ok)} : m[1] === 'suggest' ? {rows: suggest(d, p.get('q') || '', ok)} : d;
      return {ok: true, status: 200, json: function () { return v; }};
    });
  };

  // ── 항목 찾기 (`views.atlas_index` · `data.atlas_search`)
  function picks(I) {
    var p = new URLSearchParams(location.search);
    function rank(v, t) { return uniq(p.getAll(v)).sort(function (a, b) { return ix(t, a) - ix(t, b); }); }
    function ix(t, c) { for (var i = 0; i < t.length; i++) if (t[i][0] === c) return i; return t.length; }
    return {q: (p.get('q') || '').trim(), genus: (p.get('genus') || '').trim(), keys: uniq(p.getAll('atlas')),
            areas: rank('area', I.areas), eras: rank('era', I.eras), offset: Math.max(0, parseInt(p.get('offset'), 10) || 0)};
  }
  function qs(s, off) {
    var p = new URLSearchParams();
    if (s.q) p.append('q', s.q);
    s.keys.forEach(function (k) { p.append('atlas', k); });
    if (s.genus) p.append('genus', s.genus);
    s.areas.forEach(function (k) { p.append('area', k); });
    s.eras.forEach(function (k) { p.append('era', k); });
    if (off != null) p.append('offset', off);
    return p.toString();
  }
  function flip(l, c, t) {
    var g = l.indexOf(c) >= 0 ? l.filter(function (x) { return x !== c; }) : l.concat(c);
    return t ? t.map(function (x) { return x[0]; }).filter(function (x) { return g.indexOf(x) >= 0; }) : g;
  }
  function has(s) { return !!(s.q || s.keys.length || s.genus); }
  function chips(I, s) {
    function url(o) {
      var n = {q: s.q, genus: s.genus, keys: s.keys, areas: s.areas, eras: s.eras}, k;
      for (k in o) n[k] = o[k];
      if (o.areas || o.eras) n.keys = n.keys.filter(function (x) { return I.p.some(function (w) { return w[0] === x && inside(w, n.areas, n.eras); }); });
      var a = qs(n);
      return R + (has(n) ? 'search.html' : has(s) ? 'index.html' : 'works.html') + (a ? '?' + a : '');
    }
    function count(a, e) { return I.p.filter(function (w) { return inside(w, a, e); }).length; }
    function chip(on, href, text, n, cls, title) {
      return '<a class="chip' + (on ? ' on' : '') + (cls || '') + '" href="' + esc(href) + '"' + (title ? ' title="' + esc(title) + '"' : '') + '>' + esc(text) + (n == null ? '' : ' <span class="dim">' + n + '</span>') + '</a> ';
    }
    function all(on, href, ko, en) { return '<a class="chip' + (on ? ' on' : '') + '" href="' + esc(href) + '" data-en="' + en + '">' + ko + '</a> '; }
    var box = document.querySelectorAll('.atlaschips'), h;
    h = '<span class="dim" data-en="Area">권역</span> ' + all(!s.areas.length, url({areas: []}), '모든 권역', 'All areas');
    I.areas.forEach(function (a) { var n = count([a[0]], s.eras), on = s.areas.indexOf(a[0]) >= 0; h += chip(on, url({areas: flip(s.areas, a[0], I.areas)}), a[1], n, n || on ? '' : ' zero'); });
    box[0].innerHTML = h;
    h = '<span class="dim" data-en="Period">시대</span> ' + all(!s.eras.length, url({eras: []}), '모든 시대', 'All periods');
    I.eras.forEach(function (a) { var n = count(s.areas, [a[0]]), on = s.eras.indexOf(a[0]) >= 0; h += chip(on, url({eras: flip(s.eras, a[0], I.eras)}), a[1], n, n || on ? '' : ' zero'); });
    box[1].innerHTML = h;
    var narrow = s.areas.length || s.eras.length, books = I.b.filter(function (b, i) {
      return !narrow || inside(I.w[i], s.areas, s.eras) || s.keys.indexOf(b.key) >= 0; });
    function bk(b) { return url({keys: flip(s.keys, b.key)}); }
    h = '<span class="dim" data-en="Atlas">도감</span> ' + all(!s.keys.length, url({keys: []}), '전체', 'All');
    books.forEach(function (b) {
      var on = s.keys.indexOf(b.key) >= 0;
      if (narrow || b.book) h += chip(on, bk(b), b.short, b.count, '', b.title);
      else if (on) h += '<a class="chip on" href="' + esc(bk(b)) + '" title="' + esc(b.title) + ' — 누르면 뺀다">' + esc(b.short) + ' <span class="dim">' + b.count + '</span> ✕</a> ';
    });
    if (!narrow) {
      h += '<select class="bookpick" aria-label="논문 도판집을 고른다" onchange="if (this.value) location.href = this.value;"><option value="" data-en="Paper atlases…">논문 도판집…</option>';
      I.areas.concat([['', '권역 미정']]).forEach(function (a) {
        var g = books.filter(function (b) { return !b.book && b.area === a[0]; });
        if (g.length) h += '<optgroup label="' + esc(a[1]) + '">' + g.map(function (b) { return '<option value="' + esc(bk(b)) + '">' + (s.keys.indexOf(b.key) >= 0 ? '✓ ' : '') + esc(b.short) + ' (' + b.count + ')</option>'; }).join('') + '</optgroup>';
      });
      h += '</select>';
    }
    box[2].innerHTML = h;
    return url;
  }
  function form(I, s) {
    // 찾는 칸 — 고른 거르개를 숨은 칸으로 들고 간다
    var f = document.getElementById('atlasq'), on = I.w.map(scope(s.keys, s.areas, s.eras)), n = {};
    document.getElementById('atlas-q').value = s.q;
    [['atlas', s.keys], ['area', s.areas], ['era', s.eras]].forEach(function (x) {
      x[1].forEach(function (v) { var i = document.createElement('input'); i.type = 'hidden'; i.name = x[0]; i.value = v; f.appendChild(i); });
    });
    I.e.forEach(function (e) { if (e[2] && on[e[3]]) n[e[2]] = (n[e[2]] || 0) + 1; });
    f.elements.genus.innerHTML = '<option value="" data-en="All genera">속 전체</option>' + Object.keys(n).sort().map(function (g) {
      return '<option value="' + esc(g) + '"' + (g.toLowerCase() === s.genus.toLowerCase() ? ' selected' : '') + '>' + esc(g) + ' (' + n[g] + (I.nd[g] ? ' · 기준면 ' + I.nd[g] : '') + ')</option>'; }).join('');
    DX.scope = {atlas: s.keys, area: s.areas, era: s.eras};
  }
  function find(I, s) {
    var q = s.q.toLowerCase(), g = s.genus.toLowerCase(), on = I.w.map(scope(s.keys, s.areas, s.eras)), syn = q ? I.syn[q] || [] : [], out = [];
    I.e.forEach(function (e, i) {
      if (!on[e[3]] || g && e[2].toLowerCase() !== g) return;
      if (q && e[0].toLowerCase().indexOf(q) < 0 && e[1].toLowerCase().indexOf(q) < 0 && e[2].toLowerCase().indexOf(q) < 0 && syn.indexOf(e[1]) < 0) return;
      out.push(i);
    });
    return out;
  }
  function match(T, s) {
    var q = s.q.toLowerCase(), g = s.genus.toLowerCase(), out = [];
    if (!q && !g) return out;
    tree(T, scope(s.keys, s.areas, s.eras)).forEach(function (x) {
      if (g && x[0].toLowerCase() !== g) return;
      x[1].forEach(function (sp) {
        var name = x[0] + ' ' + sp[0], via = '';
        if (name.toLowerCase().indexOf(q) < 0) { via = sp[2].filter(function (o) { return o.toLowerCase().indexOf(q) >= 0; })[0]; if (!via) return; }
        out.push([name, sp[1], via]);
      });
    });
    return out;
  }
  DX._find = find; DX._match = match;
  function need(kind, ids, then) {
    // 읽는 중에 필요한 조각만 끼운다 — 뒤의 스크립트보다 먼저 돌아야 한다
    uniq(ids.map(function (i) { return String(Math.floor(i / D.index.per)); })).forEach(function (c) {
      document.write('<script src="' + R + 'data/' + kind + '/' + c + '.js"><\/script>');
    });
    document.write('<script>' + then + '<\/script>');
  }
  DX.search = function () {
    var I = D.index, s = picks(I), url = chips(I, s), hit = find(I, s), PER = I.page;
    form(I, s);
    document.title = (s.q || s.genus || '찾기') + ' — Diadiction';
    document.getElementById('dxclear').href = url({keys: [], q: '', genus: ''});
    var off = Math.max(0, Math.min(s.offset, Math.max(0, hit.length - 1))), page = hit.slice(off, off + PER);
    var sp = match(D.taxa, s), box = document.getElementById('dxhits');
    if (sp.length) box.innerHTML = '<section class="dxhits"><h2><b data-en="Species">종</b> <span>' + sp.length + (sp.length > 24 ? ' · 앞 24종' : '') + '</span></h2><ul>' + sp.slice(0, 24).map(function (t) {
      return '<li><a href="' + R + 'taxon/' + encodeURIComponent(t[0].replace(/ /g, '_')) + '.html"><i>' + esc(t[0]) + '</i>' + (t[2] ? '<span class="dim">← ' + esc(t[2]) + '</span>' : '') + '<span class="n dim">항목 ' + t[1] + '</span></a></li>'; }).join('') + '</ul></section>';
    var nav = (off > 0 ? '<a class="chip" href="?' + esc(qs(s, Math.max(0, off - PER))) + '" data-en="← Prev">← 앞</a> ' : '') + (off + PER < hit.length ? '<a class="chip" href="?' + esc(qs(s, off + PER)) + '" data-en="Next →">뒤 →</a>' : '');
    document.getElementById('dxcount').innerHTML = hit.length + '건' + (hit.length ? ' 중 ' + (off + 1) + '~' + (off + page.length) : '') + (s.genus ? ' · 속 <b>' + esc(s.genus) + '</b>' : '');
    [].forEach.call(document.querySelectorAll('.dxnavs'), function (e) { e.innerHTML = nav; });
    document.getElementById('dxnone').hidden = !!hit.length;
    DX._page = page;
    if (page.length) need('e', page, 'DX.fill()');
  };
  function piece(kind, i) { var p = D.index.per; return D[kind + '/' + Math.floor(i / p)][i % p]; }
  DX.fill = function () {
    var l = '', g = '';
    DX._page.forEach(function (i) { var x = piece('e', i); l += x[0]; g += x[1]; });
    document.querySelector('.alist').innerHTML = l;
    document.querySelector('.agrid').innerHTML = g;
  };

  // ── 도판집 목록 — 화면은 다 구워 두고 고른 권역·시대만 남긴다
  DX.works = function () {
    var I = D.index, s = picks(I), ok = {};
    chips(I, s); form(I, s);
    if (!s.areas.length && !s.eras.length) return;
    I.w.forEach(function (w) { ok[w[0]] = inside(w, s.areas, s.eras); });
    function code(e) { var a = e.matches('a') ? e : e.querySelector('a[href*="plates/"]'), m = a && /plates\/([^/]+)\//.exec(a.getAttribute('href')); return m && m[1]; }
    document.querySelectorAll('.areagrp').forEach(function (g) {
      var n = {atlasrow: 0, papercard: 0};
      g.querySelectorAll('.atlasrow, .papercard').forEach(function (c) { if (ok[code(c)]) n[c.classList[0]]++; else c.remove(); });
      g.querySelectorAll('.papergrid').forEach(function (p) {
        var k = p.querySelectorAll('.papercard').length;
        if (k) p.previousElementSibling.querySelector('.dim').textContent = k + '편';
        else { p.previousElementSibling.remove(); p.remove(); }
      });
      if (!n.atlasrow && !n.papercard) { g.remove(); return; }
      g.querySelector('summary .dim').textContent = [n.atlasrow ? n.atlasrow + '권' : '', n.papercard ? '논문 ' + n.papercard + '편' : ''].filter(Boolean).join(' · ');
    });
    if (!document.querySelector('.areagrp')) document.getElementById('dxnowork').hidden = false;
  };

  // ── 비교 (`views.atlas_compare`)
  DX.compare = function () {
    var I = D.index, want = uniq(new URLSearchParams(location.search).getAll('e').map(function (k) { return k.trim(); })), pos = {};
    I.e.forEach(function (e, i) { var k = I.w[e[3]][0] + ':' + e[0]; if (!(k in pos) || e[5] < I.e[pos[k]][5]) pos[k] = i; });
    DX._over = Math.max(0, want.length - 5); want = want.slice(0, 5);
    DX._missing = want.filter(function (k) { return !(k in pos); });
    DX._cmp = want.filter(function (k) { return k in pos; }).map(function (k) { return [k, pos[k]]; });
    window.DXROWS = DX._cmp.map(function (x) { return {k: x[0], n: I.e[x[1]][0]}; });
    if (want.length) need('c', DX._cmp.map(function (x) { return x[1]; }), 'DX.fillCompare()');
  };
  DX.fillCompare = function () {
    var rows = DX._cmp.map(function (x) { return piece('c', x[1]); }), n = rows.length, h = '';
    document.getElementById('dxcmpn').textContent = n;
    if (DX._missing.length) h += '<p class="warn">도감 색인에서 못 찾았습니다: ' + DX._missing.map(function (k) { return '<code>' + esc(k) + '</code>'; }).join(' · ') + '</p>';
    if (DX._over) h += '<p class="warn">앞의 다섯 종만 놓았습니다 — ' + DX._over + '종은 뺐습니다.</p>';
    if (n) {
      if (n === 1) h += '<p class="dim">한 종만 남았습니다 — 도감 바둑판 보기에서 더 고르세요.</p>';
      h += '<div class="cmpwrap"><table class="cmp" id="cmp" style="min-width: ' + n * 250 + 'px"><thead><tr>' + rows.map(function (r, i) {
        var rest = DX._cmp.filter(function (x, j) { return j !== i; }).map(function (x) { return 'e=' + encodeURIComponent(x[0]); }).join('&');
        return r.head.replace('DXDROP', 'compare.html' + (rest ? '?' + rest : '')); }).join('') + '</tr></thead><tbody>';
      D.index.sec.forEach(function (sec) {
        if (!rows.some(function (r) { return sec[0] in r.sec; })) return;
        h += '<tr class="sec"><th colspan="' + n + '" data-en="' + esc(sec[0]) + '">' + esc(sec[1]) + '</th></tr><tr>' + rows.map(function (r) { return '<td>' + (sec[0] in r.sec ? r.sec[sec[0]] : '—') + '</td>'; }).join('') + '</tr>';
      });
      h += '</tbody></table></div>';
      document.getElementById('dxcmpbox').innerHTML = h;
    } else document.getElementById('dxcmpbox').insertAdjacentHTML('afterbegin', h);
  };

  // ── 기준면 — 속 × 권역 × 정렬 × 이름 가르기를 미리 그려 두었다
  DX.datums = function (cur) {
    var J = D.datums, f = document.getElementById('dxbd'), E = f.elements;
    E.genus.innerHTML = '<option value="">속을 고른다</option>' + J.genera.map(function (g) { return '<option value="' + esc(g[0]) + '">' + esc(g[0]) + ' (' + g[1] + ')</option>'; }).join('');
    E.genus.value = cur.genus || ''; E.area.value = cur.area || ''; E.sort.value = cur.sort || 'fo'; E.split.checked = !!cur.split;
    document.getElementById('dxbdn').innerHTML = J.names.map(function (n) { return '<option value="' + esc(n) + '">'; }).join('');
    var g = J.genera.filter(function (x) { return x[0] === cur.genus; })[0];
    [].forEach.call(E.area.options, function (o) { o.disabled = !!(g && o.value && g[2].indexOf(o.value) < 0); });
    ['area', 'sort', 'split'].forEach(function (k) { E[k].disabled = !cur.genus; });
    f.addEventListener('change', function (e) {
      if (e.target.name === 'name') { go(); return; }
      if (!E.genus.value) { location.href = R + 'datums/index.html'; return; }
      var n = J.genera.filter(function (x) { return x[0] === E.genus.value; })[0];
      var a = n[2].indexOf(E.area.value) >= 0 ? E.area.value : '';
      location.href = R + 'datums/' + DX.datumFile(E.genus.value, a, E.sort.value, E.split.checked);
    });
    function go() {
      var v = E.name.value.trim().toLowerCase(), hit = J.names.filter(function (n) { return n.toLowerCase() === v; })[0];
      if (hit) location.href = R + 'datums/q/' + encodeURIComponent(hit.replace(/ /g, '_')) + '.html';
      E.name.setCustomValidity(v && !hit ? '기준면이 있는 이름을 목록에서 고릅니다' : ''); E.name.reportValidity();
    }
    f.addEventListener('submit', function (e) { e.preventDefault(); go(); });
  };
  DX.datumFile = function (g, area, sort, split) {
    var v = [area, sort === 'fo' ? '' : sort, split ? 'split' : ''].filter(Boolean).join('.');
    return g + (v ? '.' + v : '') + '.html';
  };

  // ── 쪽 번호로 가기 · 옛 이름으로 온 표시
  document.addEventListener('submit', function (e) {
    var f = e.target, r = f.dataset && f.dataset.dxn;
    if (!r) return;
    e.preventDefault();
    var i = f.elements.n, n = parseInt(i.value, 10);
    var ok = r.split(',').some(function (x) { var a = x.split('-'); return n >= +a[0] && n <= +(a[1] || a[0]); });
    i.setCustomValidity(ok ? '' : '이 권에 없는 쪽입니다');
    if (ok) location.href = R + 'plates/' + f.dataset.dxv + '/' + n + (f.elements.spread ? 's' : '') + '.html';
    else { i.reportValidity(); i.addEventListener('input', function () { i.setCustomValidity(''); }, {once: true}); }
  });
  document.addEventListener('DOMContentLoaded', function () {
    var box = document.querySelector('.dxbody.tx'), from = new URLSearchParams(location.search).get('from');
    if (box && from) box.insertAdjacentHTML('afterbegin', '<p class="came"><i>' + esc(from) + '</i><span data-en=" — a synonym, shown under the current name."> — 이명이라 현재 이름으로 모아 보여 줍니다.</span></p>');
  });
})();
