(function () {
  var TITLES = { bg: %%TITLE_BG%%, en: %%TITLE_EN%% };
  var root = document.documentElement;

  function setLang(l) {
    root.setAttribute('data-lang', l);
    root.setAttribute('lang', l);
    document.title = TITLES[l];
    var bs = document.querySelectorAll('[data-setlang]');
    for (var i = 0; i < bs.length; i++) {
      bs[i].setAttribute('aria-pressed', bs[i].getAttribute('data-setlang') === l ? 'true' : 'false');
    }
    try { localStorage.setItem('grh-lang', l); } catch (e) {}
  }

  function copyText(text) {
    return new Promise(function (resolve, reject) {
      function fallback() {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        var done = false;
        try { done = document.execCommand('copy'); } catch (e) {}
        document.body.removeChild(ta);
        if (done) { resolve(); } else { reject(new Error('copy')); }
      }
      try { navigator.clipboard.writeText(text).then(resolve, fallback); } catch (e) { fallback(); }
    });
  }

  function isEn() { return root.getAttribute('data-lang') === 'en'; }

  var saved = null;
  try { saved = localStorage.getItem('grh-lang'); } catch (e) {}
  setLang(saved === 'en' ? 'en' : 'bg');

  document.addEventListener('click', function (ev) {
    var t = ev.target;
    if (!t || !t.closest) { return; }

    var lb = t.closest('[data-setlang]');
    if (lb) { setLang(lb.getAttribute('data-setlang')); return; }

    var cb = t.closest('.copy');
    if (cb) {
      var pre = cb.parentNode.querySelector('pre');
      copyText(pre.innerText || pre.textContent).then(function () {
        cb.classList.add('done');
        setTimeout(function () { cb.classList.remove('done'); }, 1800);
      }).catch(function () {});
      return;
    }

    var nb = t.closest('.nbcopy');
    if (nb) {
      var st = nb.parentNode.querySelector('.nbstate');
      fetch(nb.getAttribute('data-file'))
        .then(function (r) { if (!r.ok) { throw new Error('http'); } return r.text(); })
        .then(copyText)
        .then(function () { st.textContent = isEn() ? 'Copied' : 'Копирано'; })
        .catch(function () {
          st.textContent = isEn() ? 'Could not copy: use the link and save the file.' : 'Не успя копирането: ползвай връзката и запази файла.';
        });
    }
  });
})();
