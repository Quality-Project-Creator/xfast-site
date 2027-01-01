
(function () {
  var cfg = window.XFAST_SITE_CONFIG || {};
  var repos = cfg.repos || {};
  var tag = (cfg.release && cfg.release.tag) || '';

  function resolveLink(kind, asset) {
    if (kind === 'repo:main') return repos.main || '';
    if (kind === 'repo:site') return repos.site || '';
    if (kind === 'release:page') return repos.main ? repos.main + '/releases/tag/' + tag : '';
    if (kind === 'release:assets') return repos.main ? repos.main + '/releases' : '';
    if (kind === 'release:asset') return repos.main ? repos.main + '/releases/download/' + tag + '/' + asset : '';
    return '';
  }

  document.querySelectorAll('[data-xf-link]').forEach(function (el) {
    var url = resolveLink(el.getAttribute('data-xf-link'), el.getAttribute('data-asset') || '');
    if (!url) return;
    el.setAttribute('href', url);
    if (el.getAttribute('data-xf-text') === 'url') {
      el.textContent = url.replace(/^https?:\/\//, '');
    }
  });

  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  var list = document.getElementById('doc-list');
  if (list) {
    var rows = Array.prototype.slice.call(list.querySelectorAll('.doc-row'));
    var search = document.getElementById('doc-search');
    var chips = Array.prototype.slice.call(document.querySelectorAll('.chip[data-filter]'));
    var count = document.getElementById('doc-count');
    var empty = document.getElementById('doc-empty');
    var activeCat = 'all';

    function apply() {
      var q = (search && search.value ? search.value : '').trim().toLowerCase();
      var shown = 0;
      rows.forEach(function (row) {
        var catOk = activeCat === 'all' || row.getAttribute('data-cat') === activeCat;
        var qOk = !q || (row.getAttribute('data-search') || '').indexOf(q) !== -1;
        var visible = catOk && qOk;
        row.hidden = !visible;
        if (visible) shown += 1;
      });
      if (count) count.textContent = shown + ' / ' + rows.length;
      if (empty) empty.hidden = shown !== 0;
    }

    function setCat(cat) {
      activeCat = cat;
      chips.forEach(function (chip) {
        chip.classList.toggle('active', chip.getAttribute('data-filter') === cat);
      });
      apply();
    }

    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var cat = chip.getAttribute('data-filter');
        setCat(cat);
        if (history.replaceState) {
          history.replaceState(null, '', cat === 'all' ? location.pathname + location.search : '#' + cat);
        }
      });
    });

    if (search) search.addEventListener('input', apply);

    function fromHash() {
      var h = (location.hash || '').replace('#', '');
      if (h && chips.some(function (c) { return c.getAttribute('data-filter') === h; })) {
        setCat(h);
      } else {
        setCat('all');
      }
    }
    fromHash();
    window.addEventListener('hashchange', fromHash);

    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== search) {
        var tag = (document.activeElement && document.activeElement.tagName) || '';
        if (tag !== 'INPUT' && tag !== 'TEXTAREA') {
          e.preventDefault();
          if (search) search.focus();
        }
      }
    });
  }

  document.querySelectorAll('[data-copy]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var text = btn.getAttribute('data-copy') || '';
      var done = function () {
        var old = btn.textContent;
        btn.textContent = '已复制';
        setTimeout(function () { btn.textContent = old; }, 1300);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallbackCopy(text, done); });
      } else {
        fallbackCopy(text, done);
      }
    });
  });

  function fallbackCopy(text, done) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
    done();
  }

  var toc = document.getElementById('toc');
  if (toc) {
    var heads = Array.prototype.slice.call(document.querySelectorAll('.prose h2, .prose h3'));
    if (!heads.length) {
      var box = toc.closest('.doc-toc');
      if (box) box.style.display = 'none';
    } else {
      heads.forEach(function (h, i) {
        if (!h.id) h.id = 'sec-' + (i + 1);
        var a = document.createElement('a');
        a.href = '#' + h.id;
        a.textContent = h.textContent;
        if (h.tagName === 'H3') a.className = 'toc-h3';
        toc.appendChild(a);
      });
    }
  }
})();
