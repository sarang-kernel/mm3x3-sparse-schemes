// Sparse rank-23 schemes: documentation site behaviour.
// Typesets mathematics, drives the product readout of the coefficient grid, filters the ledger and searches the site.
(function () {
  'use strict';

  function typeset() {
    if (typeof window.renderMathInElement !== 'function') return;
    var main = document.getElementById('main');
    if (!main) return;
    window.renderMathInElement(main, {
      delimiters: [
        { left: '\\[', right: '\\]', display: true },
        { left: '\\(', right: '\\)', display: false }
      ],
      macros: { '\\F': '\\mathbb{F}', '\\Z': '\\mathbb{Z}', '\\Q': '\\mathbb{Q}', '\\Zp': '\\mathbb{Z}_{(#1)}' },
      throwOnError: false,
      ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']
    });
  }

  function grid() {
    var dataEl = document.getElementById('hero-data');
    var out = document.getElementById('readout');
    if (!dataEl || !out) return;
    var data = JSON.parse(dataEl.textContent);
    var rows = document.querySelectorAll('.hero-grid .prow');
    function show(row) {
      rows.forEach(function (r) { r.classList.toggle('sel', r === row); });
      out.innerHTML = data[row.getAttribute('data-row')] || '';
    }
    rows.forEach(function (row) {
      row.addEventListener('mouseenter', function () { show(row); });
      row.addEventListener('focus', function () { show(row); });
      row.addEventListener('click', function () { show(row); });
      row.addEventListener('keydown', function (ev) {
        var n = parseInt(row.getAttribute('data-row'), 10);
        var next = null;
        if (ev.key === 'ArrowDown') next = rows[n];
        if (ev.key === 'ArrowUp') next = rows[n - 2];
        if (next) { ev.preventDefault(); next.focus(); }
      });
    });
  }

  function ledger() {
    var input = document.getElementById('ledger-filter');
    var table = document.getElementById('ledger');
    var count = document.getElementById('ledger-count');
    if (!input || !table) return;
    var rows = Array.prototype.slice.call(table.tBodies[0].rows);
    function apply() {
      var words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      var shown = 0;
      rows.forEach(function (r) {
        var q = r.getAttribute('data-q') || '';
        var ok = words.every(function (w) { return q.indexOf(w) !== -1; });
        r.hidden = !ok;
        if (ok) shown++;
      });
      count.textContent = shown + ' of ' + rows.length + ' entries shown';
    }
    input.addEventListener('input', apply);
    apply();
  }

  function search() {
    var input = document.getElementById('site-search');
    var list = document.getElementById('search-results');
    var count = document.getElementById('search-count');
    if (!input || !list) return;
    var root = document.body.getAttribute('data-root') || '';
    var index = null;
    var pending = null;
    function load() {
      if (pending) return pending;
      pending = fetch(root + 'assets/search.json').then(function (r) { return r.json(); }).then(function (j) {
        index = j.pages.concat(j.files.map(function (p) {
          return [p, j.blob + p.split('/').map(encodeURIComponent).join('/'), 'file'];
        }));
        return index;
      });
      return pending;
    }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function run() {
      var words = input.value.toLowerCase().split(/\s+/).filter(Boolean);
      if (!words.length) { list.innerHTML = ''; count.textContent = ''; return; }
      load().then(function () {
        var hits = [];
        for (var i = 0; i < index.length; i++) {
          var e = index[i];
          var hay = (e[0] + ' ' + e[1]).toLowerCase();
          var ok = true;
          for (var w = 0; w < words.length; w++) { if (hay.indexOf(words[w]) === -1) { ok = false; break; } }
          if (ok) {
            var score = (e[2] === 'file' ? 2 : 0) + (e[0].toLowerCase().indexOf(words[0]) === 0 ? 0 : 1);
            hits.push([score, e]);
          }
        }
        hits.sort(function (a, b) { return a[0] - b[0]; });
        var top = hits.slice(0, 200);
        list.innerHTML = top.map(function (h) {
          var e = h[1];
          var href = /^https?:/.test(e[1]) ? e[1] : root + e[1];
          return '<li><a href="' + esc(href) + '">' + esc(e[0]) + '</a><span class="k">' + esc(e[2]) + '</span></li>';
        }).join('');
        count.textContent = hits.length + ' matches' + (hits.length > 200 ? ', showing the first 200' : '');
      });
    }
    var t = null;
    input.addEventListener('input', function () { clearTimeout(t); t = setTimeout(run, 150); });
    var qs = new URLSearchParams(window.location.search).get('q');
    if (qs) { input.value = qs; run(); }
  }

  document.addEventListener('DOMContentLoaded', function () {
    typeset();
    grid();
    ledger();
    search();
  });
})();
