/* Python Class - editor, run and submit */
var PyClass = (function () {
  var csrf = document.querySelector('meta[name=csrf]').content;

  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }
  function unstore(k) { try { localStorage.removeItem(k); } catch (e) {} }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function makeEditor(textarea, onRun) {
    if (!window.CodeMirror) {               // fallback: plain textarea with Tab = 4 spaces
      textarea.addEventListener('keydown', function (e) {
        if (e.key === 'Tab') {
          e.preventDefault();
          var s = textarea.selectionStart;
          textarea.setRangeText('    ', s, textarea.selectionEnd, 'end');
        } else if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); onRun(); }
      });
      return { getValue: function () { return textarea.value; }, setValue: function (v) { textarea.value = v; },
               on: function (ev, fn) { textarea.addEventListener('input', fn); } };
    }
    var cm = CodeMirror.fromTextArea(textarea, {
      mode: { name: 'python', version: 3 }, lineNumbers: true, indentUnit: 4, tabSize: 4,
      indentWithTabs: false, matchBrackets: true, autoCloseBrackets: true, viewportMargin: Infinity,
      extraKeys: {
        'Tab': function (c) { if (c.somethingSelected()) c.indentSelection('add'); else c.replaceSelection('    ', 'end'); },
        'Shift-Tab': function (c) { c.indentSelection('subtract'); },
        'Ctrl-Enter': function () { onRun(); }, 'Cmd-Enter': function () { onRun(); }
      }
    });
    return cm;
  }

  function post(url, body) {
    return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
                        body: JSON.stringify(body), credentials: 'same-origin' })
      .then(function (r) {
        return r.json().catch(function () { return { error: 'Server error (' + r.status + ')' }; })
          .then(function (j) { if (!r.ok && !j.error) j.error = 'Server error (' + r.status + ')'; return j; });
      })
      .catch(function () { return { error: 'Could not reach the server. Check your network connection.' }; });
  }

  function showRun(out, r) {
    if (r.error) { out.innerHTML = '<span class="err">' + esc(r.error) + '</span>'; return; }
    var html = esc(r.stdout || '');
    if (r.stderr) html += (html ? '\n' : '') + '<span class="err">' + esc(r.stderr) + '</span>';
    if (!html) html = '<span class="dim">(your program printed nothing)</span>';
    out.innerHTML = html;
  }

  function wireRun(editor, runBtn, stdinEl, out) {
    function run() {
      runBtn.disabled = true;
      out.innerHTML = '<span class="dim">Running…</span>';
      post('/api/run', { code: editor.getValue(), stdin: stdinEl.value }).then(function (r) {
        runBtn.disabled = false; showRun(out, r);
      });
    }
    runBtn.addEventListener('click', run);
    return run;
  }

  function testHtml(d) {
    var head = '<summary><span class="badge ' + (d.ok ? 'ok' : 'bad') + '">' + (d.ok ? 'Passed' : 'Failed') + '</span> Test ' + d.n +
      (d.sample ? ' <span class="muted small">(example)</span>' : ' <span class="muted small">(hidden)</span>') +
      (!d.ok && !d.sample && d.error ? ' <span class="muted small">— ' + esc(d.error) + '</span>' : '') + '</summary>';
    if (!d.sample) return '<details class="test">' + head + '</details>';
    var body = '<div class="body"><div><h5>Input</h5><pre>' + esc(d.input || '(no input)') + '</pre></div>' +
      '<div><h5>Expected</h5><pre>' + esc(d.expected) + '</pre></div>' +
      '<div><h5>Your output</h5><pre>' + (esc(d.got) || '<span class="muted">(nothing)</span>') + '</pre></div>' +
      (d.error ? '<div class="wide"><h5>Error</h5><pre style="color:var(--red)">' + esc(d.error) + '</pre></div>' : '') + '</div>';
    return '<details class="test"' + (d.ok ? '' : ' open') + '>' + head + body + '</details>';
  }

  function problemPage(opt) {
    var ta = document.getElementById('code');
    var out = document.getElementById('out');
    var stdinEl = document.getElementById('stdin');
    var starter = JSON.parse(document.getElementById('starter').textContent);
    var run;
    var editor = makeEditor(ta, function () { run(); });
    run = wireRun(editor, document.getElementById('run'), stdinEl, out);

    // restore an unsaved draft if it is newer than the last submission
    var draft = null;
    try { draft = JSON.parse(store(opt.draftKey) || 'null'); } catch (e) {}
    if (draft && draft.code && draft.t / 1000 > (opt.lastSubmitted || 0) && draft.code !== editor.getValue()) editor.setValue(draft.code);
    var timer;
    editor.on('change', function () {
      clearTimeout(timer);
      timer = setTimeout(function () { store(opt.draftKey, JSON.stringify({ code: editor.getValue(), t: Date.now() })); }, 400);
    });

    document.getElementById('reset').addEventListener('click', function () {
      if (confirm('Replace your code with the starter code?')) editor.setValue(starter);
    });
    var sol = document.getElementById('loadsol');
    if (sol) sol.addEventListener('click', function () { editor.setValue(document.getElementById('solution').textContent); });

    var sub = document.getElementById('submit');
    var tests = document.getElementById('tests');
    if (sub) sub.addEventListener('click', function () {
      sub.disabled = true; sub.textContent = 'Checking…';
      tests.innerHTML = '<div class="verdict part">Running your program against all tests…</div>';
      post(opt.submitUrl, { code: editor.getValue() }).then(function (r) {
        sub.disabled = false; sub.textContent = 'Submit for checking';
        if (r.error) { tests.innerHTML = '<div class="verdict bad">' + esc(r.error) + '</div>'; return; }
        unstore(opt.draftKey);
        var cls = r.passed === r.total ? 'ok' : (r.passed ? 'part' : 'bad');
        var msg = r.passed === r.total ? '✔ All ' + r.total + ' tests passed — well done!' :
          r.passed + ' of ' + r.total + ' tests passed. Check the failed tests below, fix your code and submit again.';
        if (opt.isAdmin) msg += ' (teacher test — not saved)';
        tests.innerHTML = '<div class="verdict ' + cls + '">' + msg + '</div>' + r.details.map(testHtml).join('');
        var badge = document.getElementById('bestbadge');
        if (!opt.isAdmin) {
          if (!badge) { badge = document.createElement('span'); badge.id = 'bestbadge'; badge.className = 'badge'; document.querySelector('.statement .row').appendChild(badge); }
          var prev = parseInt((badge.textContent.match(/\d+/) || ['-1'])[0], 10);
          if (cls === 'ok') { badge.className = 'badge ok'; badge.textContent = 'Solved'; }
          else if (badge.textContent !== 'Solved' && r.passed > prev) { badge.className = 'badge ' + cls; badge.textContent = 'Best ' + r.passed + '/' + r.total; }
        }
        tests.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });
  }

  function playground(opt) {
    var ta = document.getElementById('code');
    var saved = store(opt.draftKey);
    if (saved) ta.value = saved;
    var run;
    var editor = makeEditor(ta, function () { run(); });
    run = wireRun(editor, document.getElementById('run'), document.getElementById('stdin'), document.getElementById('out'));
    editor.on('change', function () { store(opt.draftKey, editor.getValue()); });
    document.getElementById('clear').addEventListener('click', function () { editor.setValue(''); });
  }

  return { problemPage: problemPage, playground: playground };
})();
