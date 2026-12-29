import json
try:
    import mistune
except ImportError:
    mistune = None
import shutil
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
QML = ROOT / 'Scratchpad.qml'
HELPER = ROOT / 'scripts/note-writer.py'


def find_qmltestrunner():
    return (os.environ.get('QMLTESTRUNNER') or shutil.which('qmltestrunner6')
            or next((str(p) for p in (Path('/usr/lib/qt6/bin/qmltestrunner'),
                                      Path('/usr/lib/x86_64-linux-gnu/qt6/bin/qmltestrunner'))
                     if p.is_file()), None)
            or shutil.which('qmltestrunner'))


def capture_note(text):
    source = QML.read_text()
    function = source[source.index('  function capture() {'):source.index('\n  // Text of the note being saved')]
    script = '''
const input = {text: %s};
const root = {step:'capture', vaultDir:'/unused', vaultPath:'/unused', folder:'Scratchpad',
  log:()=>{}, dismiss:()=>{}, datestamp:()=> '2026-01-02', pad2:n=>String(n).padStart(2,'0')};
const helperPath = 'helper'; const noteWriter = {};
%s
capture(); console.log(JSON.stringify({note: noteWriter.environment && noteWriter.environment.SCRATCHPAD_NOTE, pending: root.pendingNote}));
''' % (json.dumps(text), function)
    return json.loads(subprocess.check_output(['node', '-e', script], text=True))


class MultilineTests(unittest.TestCase):
    @unittest.skipUnless(mistune, 'install mistune to run Markdown rendering tests')
    def test_first_line_blocks_render_inside_timestamped_bullet(self):
        cases = [
            ('- child\n- another', '<ul>\n<li>child</li>\n<li>another</li>\n</ul>'),
            ('# Heading', '<h1>Heading</h1>'),
            ('> quoted', '<blockquote>\n<p>quoted</p>\n</blockquote>'),
            ('    code', '<pre><code>code</code></pre>'),
            ('1. child', '<ol>\n<li>child</li>\n</ol>'),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                note = capture_note(text)['note']
                ast = mistune.create_markdown(renderer='ast')(note)
                self.assertEqual(len(ast), 1)
                self.assertEqual(ast[0]['type'], 'list')
                self.assertEqual(len(ast[0]['children']), 1)
                self.assertIn(expected, mistune.html(note))

    def test_simple_single_line_retains_inline_format(self):
        self.assertRegex(capture_note('ordinary text')['note'], r'^- \d\d:\d\d — ordinary text$')

    @unittest.skipUnless(mistune, 'install mistune to run Markdown rendering tests')
    def test_first_line_fence_renders_as_code_inside_bullet(self):
        note = capture_note('```python\n  x = 1\n```')['note']
        html = mistune.html(note)
        self.assertIn('<pre><code class="language-python">  x = 1\n</code></pre>', html)
        self.assertEqual(len(mistune.create_markdown(renderer='ast')(note)), 1)

    def test_multiline_capture_preserves_boundary_whitespace(self):
        text = '\n    indented code\nlast  \n\n'
        result = capture_note(text)
        self.assertEqual(result['pending'], text)
        self.assertTrue(result['note'].endswith('\n      indented code\n  last  \n  \n  '))

    def test_qml_runner_discovery_uses_path(self):
        from unittest.mock import patch
        with patch('shutil.which', side_effect=lambda name: '/opt/qt/bin/qmltestrunner' if name == 'qmltestrunner' else None), patch.object(Path, 'is_file', return_value=False), patch.dict(os.environ, {}, clear=True):
            self.assertEqual(find_qmltestrunner(), '/opt/qt/bin/qmltestrunner')

    @unittest.skipUnless(mistune, 'install mistune to run Markdown rendering tests')
    def test_capture_saves_multiline_as_indented_list_item(self):
        source = QML.read_text()
        function = source[source.index('  function capture() {'):source.index('\n  // Text of the note being saved')]
        script = '''
const input = {text: "first\\nsecond\\n\\n- child\\n\\n```\\ncode\\n```"};
const root = {step:'capture', vaultDir:'/unused', vaultPath:'/unused', folder:'Scratchpad',
  log:()=>{}, datestamp:()=> '2026-01-02', pad2:n=>String(n).padStart(2,'0')};
const helperPath = 'helper'; const noteWriter = {};
%s
capture(); console.log(JSON.stringify(noteWriter.environment));
''' % function
        env_data = json.loads(subprocess.check_output(['node', '-e', script], text=True))
        with tempfile.TemporaryDirectory() as vault:
            env = os.environ.copy()
            env.update(env_data)
            subprocess.run(['python3', str(HELPER), 'note', vault, 'Scratchpad',
                            '2026-01-02.md', '# 2026-01-02'], env=env, check=True)
            text = (Path(vault) / 'Scratchpad/2026-01-02.md').read_text()
        ast = mistune.create_markdown(renderer='ast')(text)
        self.assertEqual([node['type'] for node in ast], ['heading', 'list'])
        self.assertEqual(len(ast[1]['children']), 1)
        html = mistune.html(text)
        self.assertIn('first<br', html)
        self.assertIn('second', html)
        self.assertIn('<li>child</li>', html)
        self.assertIn('<code>code\n</code>', html)

    def test_shift_enter_inserts_newline_enter_submits(self):
        source = QML.read_text()
        start = source.rfind('          Flickable {', 0, source.index('            id: input'))
        end = source.index('\n\n          Text {\n            width: parent.width\n            horizontalAlignment', start)
        field = source[start:end]
        field = field.replace('root.step === "capture"', 'true').replace('parent.width', '400')
        field = field.replace('Math.min(root.inputHeight, windowArea.height * 0.55)', '200')
        field = field.replace('root.foreground', '"black"').replace('Color.accent', '"blue"')
        field = field.replace('root.background', '"white"').replace('root.fontFamily', '"sans"')
        field = field.replace('Style.font.heading', '20').replace('root.placeholderText', '"placeholder"')
        qml = '''import QtQuick
import QtTest
TestCase {
 id: root
 name: "CaptureKeys"
 when: windowShown
 width: 400; height: 300
 property int submitted: 0
 function submit() { submitted++ }
 function dismiss() {}
 %s
 function test_overflow_caret_visible() {
   input.forceActiveFocus(); input.text = Array(50).join("long line of text\\n");
   input.cursorPosition = input.text.length;
   wait(100);
   var caret = input.mapToItem(root, input.cursorRectangle.x, input.cursorRectangle.y);
   verify(caret.y >= 0);
   verify(caret.y + input.cursorRectangle.height <= 200);
 }
 function test_keys() {
   input.forceActiveFocus(); input.text = "first"; input.cursorPosition = 5;
   keyClick(Qt.Key_Return, Qt.ShiftModifier);
   compare(input.text, "first\\n");
   compare(root.submitted, 0);
   keyClick(Qt.Key_Return);
   compare(root.submitted, 1);
 }
}
''' % field
        runner = find_qmltestrunner()
        if not runner:
            self.skipTest('Qt qmltestrunner not found; set QMLTESTRUNNER')
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, 'tst_capture.qml').write_text(qml)
            env = os.environ.copy()
            env['QT_QPA_PLATFORM'] = 'offscreen'
            env.pop('QT_QPA_PLATFORMTHEME', None)
            result = subprocess.run([runner, '-input', directory], env=env,
                                    text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == '__main__':
    unittest.main()
