"""Regression: application-mode startup must not change the ordinary profile."""
import argparse
import json
import os
import shutil
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument('--host-prefix', type=Path, required=True)
parser.add_argument('--launcher', type=Path, required=True)
args = parser.parse_args()
prefix_tools = args.host_prefix.resolve(strict=True)
shell = prefix_tools / 'bin/mksh'
python = prefix_tools / 'bin/python3.15'
for tool in (shell, python):
    if not tool.is_file() or not os.access(tool, os.X_OK):
        parser.error('missing selected native tool: ' + str(tool))
script = args.launcher.read_text()
with tempfile.TemporaryDirectory(prefix='webapp-wrapper-') as temporary:
    root = Path(temporary)
    prefix = root / 'prefix'
    (prefix / 'bin').mkdir(parents=True)
    (prefix / 'lib/ember-browser').mkdir(parents=True)
    for name in ('webapp-profile.py', 'webapp-layout.json'):
        shutil.copyfile(args.launcher.parent / name, prefix / 'lib/ember-browser' / name)
    (prefix / 'bin/python3.15').symlink_to(python)
    stub = prefix / 'bin/electron'
    stub.write_text('#!' + str(shell) + '\nprintf "%s\\n" "$@" > "$CAPTURE"\n')
    stub.chmod(0o755)
    launcher = root / 'blanc.sh'
    launcher.write_text(script.replace('@PREFIX@', str(prefix)))
    fixture_home = root / 'home'
    config = fixture_home / '.config/Ember Browser'
    config.mkdir(parents=True)
    state = config / 'Local State'
    cache = config / 'GPUCache'
    cache.mkdir()
    (cache / 'sentinel').write_text('retain')
    original = {'windowStates': {'old': {'left': 0, 'top': 0, 'right': 0, 'bottom': 0}},
                'other': 'retained'}
    state.write_text(json.dumps(original))
    capture = root / 'args'
    environment = {'HOME': str(fixture_home), 'CAPTURE': str(capture),
                   'PATH': str(prefix_tools / 'bin') + ':' + str(prefix_tools / 'gnu/bin')}
    def run(arguments):
        result = subprocess.run([str(shell), str(launcher), *arguments], env=environment,
                                capture_output=True, text=True, timeout=20)
        assert result.returncode == 0, result.stderr
        return capture.read_text().splitlines()
    valid = ['--webapp-id=example', '--webapp-url=https://example.com/path?q=a%20b',
             '--webapp-name=Пример']
    actual = run(valid)
    assert (cache / 'sentinel').read_text() == 'retain'
    assert json.loads(state.read_text()) == original
    assert not (config / 'Local State.bak-ozone-x11').exists()
    assert actual[-3:] == valid
    assert '--ozone-platform=x11' in actual and '--in-process-gpu' in actual
    invalid = subprocess.run([str(shell), str(launcher), '--webapp-invalid'], env=environment, capture_output=True, text=True, timeout=20)
    assert invalid.returncode != 0, 'invalid WebApp request must fail'
    assert cache.exists() and json.loads(state.read_text()) == original
    run([])
    assert not cache.exists()
    assert json.loads(state.read_text()) == {'other': 'retained'}
    assert json.loads((config / 'Local State.bak-ozone-x11').read_text()) == original
    # Closing the recovery window could save it over the session.
    session = config / 'session.json'
    backup = config / 'session.json.bak-recovery'
    newtab = ['blanc://newtab/']
    page = ['https://example.com/']
    mirror = {'activeIndex': 0, 'groups': [], 'groupIds': [None], 'pinned': [False]}
    def window(name, urls):
        return dict(mirror, id=name, urls=urls)
    def saved(windows, active, version=2):
        focused = next(w for w in windows if w['id'] == active)
        return dict(mirror, version=version, windows=windows, activeWindowId=active,
                    urls=focused['urls'], future='retained')
    def repair(content, arguments=()):
        backup.unlink(missing_ok=True)
        text = content if isinstance(content, str) else json.dumps(content)
        session.write_text(text)
        run(list(arguments))
        return text
    for version in (1, 2):
        text = repair(saved([window('recovery', newtab)], 'recovery', version))
        assert not session.exists() and backup.read_text() == text
    repair(saved([window('recovery', newtab), window('primary', page)], 'recovery'))
    result = json.loads(session.read_text())
    assert [w['id'] for w in result['windows']] == ['primary']
    assert result['activeWindowId'] == 'primary' and result['future'] == 'retained'
    assert result['windows'][0]['urls'] == page and 'urls' not in result
    repair(saved([window('recovery', page)], 'recovery'))
    result = json.loads(session.read_text())
    assert [(w['id'], w['urls']) for w in result['windows']] == [('primary', page)]
    assert result['activeWindowId'] == 'primary'
    assert session.stat().st_mode & 0o777 == 0o600
    repair(saved([window('primary', page), window('recovery', page)], 'recovery'))
    result = json.loads(session.read_text())
    assert [w['id'] for w in result['windows']] == ['primary', 'recovered-2']
    repair(dict(saved([window('recovery', page)], 'recovery'), activeWindowId=[]))
    assert json.loads(session.read_text())['activeWindowId'] == 'primary'
    odd = window('recovery', newtab), dict(window('primary', page), id=['x'])
    repair(saved(list(odd), 'recovery'))
    assert [w['id'] for w in json.loads(session.read_text())['windows']] == [['x']]
    backup.write_text('pages')
    session.write_text(json.dumps(saved([window('recovery', newtab)], 'recovery')))
    run([])
    assert not session.exists() and backup.read_text() == 'pages'
    backup.unlink()
    older = saved([window('primary', page), window('recovery', newtab)], 'primary')
    older['urls'] = ['https://example.org/']
    diverged = saved([window('recovery', newtab)], 'recovery')
    diverged['urls'] = page
    untouched = [saved([window('primary', page)], 'primary'),
                 saved([window('recovery', newtab)], 'recovery', 3),
                 diverged, older, '', '{', '[]', 'null', '{"version": 2, "windows": [1]}',
                 '{"version": 2, "windows": "recovery"}']
    for content in untouched:
        text = repair(content)
        assert session.read_text() == text and not backup.exists(), content
    text = repair(saved([window('recovery', newtab)], 'recovery'), valid)
    assert session.read_text() == text and not backup.exists()
print('PASS: WebApp preserves ordinary profile; ordinary recovery, session repair and launcher flags retained')
