import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
BIN = ROOT / 'session' / 'bin'

class SessionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.home = pathlib.Path(self.tmp.name)
        self.tools = self.home / 'tools'
        self.tools.mkdir()
        self.log = self.home / 'log'
        self.env = dict(os.environ, HOME=str(self.home), PATH=str(self.tools) + ':/usr/bin:/bin', LOG=str(self.log), TMPDIR=str(self.home))

    def tool(self, name, body):
        path = self.tools / name
        path.write_text('#!/bin/sh\n' + body + '\n')
        path.chmod(0o755)

    def run_script(self, name, *args):
        path = BIN / name
        if not path.exists():
            self.fail(f'missing script {path}')
        return subprocess.run([str(path), *args], env=self.env, capture_output=True)

    def test_passmenu_copies_selected_entry_via_pass(self):
        store = self.home / '.password-store'
        (store / 'folder').mkdir(parents=True)
        (store / 'folder' / 'entry.gpg').touch()
        self.env['WAYLAND_DISPLAY'] = 'wayland-test'
        self.env['PASSWORD_STORE_DIR'] = str(store)
        self.tool('wmenu', 'printf "folder/entry\\n"')
        self.tool('pass', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('passmenu')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(), 'show\n-c\n--\nfolder/entry\n')

    def test_passmenu_cancel_and_unlisted_selection_never_call_pass(self):
        store = self.home / 'store'
        store.mkdir()
        (store / 'entry.gpg').touch()
        self.env.update(WAYLAND_DISPLAY='wayland-test', PASSWORD_STORE_DIR=str(store))
        self.tool('pass', 'echo called > "$LOG"')
        self.tool('wmenu', 'exit 1')
        self.assertEqual(self.run_script('passmenu').returncode, 0)
        self.assertFalse(self.log.exists())
        self.tool('wmenu', 'printf "../other\\n"')
        self.assertNotEqual(self.run_script('passmenu').returncode, 0)
        self.assertFalse(self.log.exists())
        self.assertNotEqual(self.run_script('passmenu', '--type').returncode, 0)
        self.assertFalse(self.log.exists())

    def test_bemoji_uses_native_picker_and_clipboard(self):
        self.env['WAYLAND_DISPLAY'] = 'wayland-test'
        self.env['BEMOJI_CUSTOM_LIST'] = str(self.home / 'emoji.txt')
        self.env['BEMOJI_HISTORY_LOCATION'] = str(self.home)
        pathlib.Path(self.env['BEMOJI_CUSTOM_LIST']).write_text('🐈 cat\n')
        self.tool('wmenu', 'printf "🐈 cat\\n"')
        self.tool('wl-copy', 'cat > "$LOG"')
        result = self.run_script('bemoji', '-p')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(), '🐈\n')

    def test_bemoji_backend_override_supports_spaces(self):
        self.env.update(WAYLAND_DISPLAY='wayland-test', DWL_BEMOJI_BACKEND=str(self.tools / 'emoji backend'))
        self.tool('emoji backend', 'printf "%s\\n" "$BEMOJI_PICKER_CMD" "$@" > "$LOG"')
        result = self.run_script('bemoji', '--example', 'two words')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['wmenu', '--example', 'two words'])

    def test_music_directory_override(self):
        music = self.home / 'my music'
        music.mkdir()
        song = music / 'song.flac'
        song.touch()
        self.env['DWL_MUSIC_DIR'] = str(music)
        self.tool('wmenu', 'cat')
        self.tool('cmus-remote', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('wdmenu-music')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['-q', str(song)])

    def test_music_default_uses_home_music_without_machine_mount(self):
        music = self.home / 'Music'
        music.mkdir()
        song = music / 'default.flac'
        song.touch()
        self.env.pop('DWL_MUSIC_DIR', None)
        self.env.pop('XDG_MUSIC_DIR', None)
        self.tool('wmenu', 'cat')
        self.tool('cmus-remote', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('wdmenu-music')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['-q', str(song)])

    def test_native_menus_keep_selection_and_cancel_behavior(self):
        notes = self.home / 'documents/notes'
        notes.mkdir(parents=True)
        (notes / 'a note.md').touch()
        self.tool('wmenu', 'printf "a note.md\\n"')
        self.tool('setsid', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('wdmenu-notes')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['-f', 'dwl-foot', '-e', 'micro', str(notes / 'a note.md')])
        self.log.unlink()
        self.tool('wmenu', 'exit 1')
        self.run_script('wdmenu-notes')
        self.assertFalse(self.log.exists())

    def test_install_docs_name_wrapper_for_note_helpers(self):
        install = (ROOT / 'docs/install.md').read_text()
        self.assertIn('`dwl-foot`/micro', install)
        self.assertNotIn('kitty/micro', install)

    def test_directory_terminal_defaults_to_foot_in_selected_directory(self):
        self.env.pop('TERMINAL', None)
        directory = self.home / 'my dir'
        directory.mkdir()
        self.tool('dmenu-dir', 'printf "%s\\n" "$HOME/my dir"')
        self.tool('dwl-foot', 'pwd > "$LOG"; printf "%s\\n" "$@" >> "$LOG"')
        self.tool('kitty', 'exit 42')
        result = self.run_script('dmenu-term')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), [str(directory), ''])

    def test_yazi_launchers_use_wrapper_and_preserve_paths(self):
        self.env.pop('TERMINAL', None)
        directory = self.home / 'my dir'
        directory.mkdir()
        self.tool('dmenu-dir', 'printf "%s\\n" "$HOME/my dir"')
        self.tool('fd', 'printf "my dir\\n"')
        self.tool('wmenu', 'printf "my dir\\n"')
        self.tool('kitty', 'exit 42')
        self.tool('dwl-foot', 'pwd > "$LOG"; printf "%s\\n" "$@" >> "$LOG"')
        result = self.run_script('dmenu-yazi')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), [str(directory), '-e', 'yazi'])
        result = self.run_script('dmenu-yazy')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), [str(self.home), 'yazi', str(directory)])

    def test_terminal_override_is_one_executable_and_keeps_yazi_arguments(self):
        directory = self.home / 'my dir'
        directory.mkdir()
        self.env['TERMINAL'] = str(self.tools / 'my terminal')
        self.tool('my terminal', 'pwd > "$LOG"; printf "%s\\n" "$@" >> "$LOG"')
        self.tool('dmenu-dir', 'printf "%s\\n" "$HOME/my dir"')
        for script, args in [('dmenu-term', ['']), ('dmenu-yazi', ['-e', 'yazi'])]:
            with self.subTest(script=script):
                result = self.run_script(script)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.log.read_text().splitlines(), [str(directory), *args])

    def test_terminal_helpers_preserve_shell_environment_and_cancel(self):
        self.env.pop('TERMINAL', None)
        self.env['SHELL'] = '/usr/bin/fish'
        self.tool('dwl-foot', 'printf "%s\\n" "$SHELL" > "$LOG"')
        self.tool('dmenu-dir', 'printf "%s\\n" "$HOME"')
        for script in ('dmenu-term', 'dmenu-yazi'):
            with self.subTest(script=script):
                result = self.run_script(script)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.log.read_text(), '/usr/bin/fish\n')
                self.log.unlink()
        self.tool('dmenu-dir', 'exit 1')
        self.tool('wmenu', 'exit 1')
        for script in ('dmenu-term', 'dmenu-yazi', 'dmenu-yazy'):
            with self.subTest(script=script):
                self.run_script(script)
                self.assertFalse(self.log.exists())

    def test_new_note_uses_wrapper_and_preserves_name(self):
        notes = self.home / 'documents/notes'
        notes.mkdir(parents=True)
        self.tool('wmenu', 'case "$*" in *"Enter a name"*) printf "new note\\n";; *) printf "New\\n";; esac')
        self.tool('setsid', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('wdmenu-notes')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['-f', 'dwl-foot', '-e', 'micro', str(notes / 'new note.md')])

    def test_power_menu_requires_confirmation(self):
        self.tool('wmenu', 'if [ "$*" = "-i -l 3 -p Power Menu" ]; then printf " shutdown\\n"; else printf "no\\n"; fi')
        self.tool('sudo', 'echo called > "$LOG"')
        self.run_script('wdmenu-sys')
        self.assertFalse(self.log.exists())

    def test_clipp_uses_wayland_socket_and_forwards_arguments(self):
        self.env.pop('WAYLAND_DISPLAY', None)
        self.env['WAYLAND_SOCKET'] = '7'
        self.tool('wl-copy', 'printf "%s\\n" "$*" > "$LOG"')
        script = ROOT / 'session/templates/clipp.fish'
        result = subprocess.run(['fish', '-c', f'source {script}; clipp --type text/plain'], env=self.env, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(), '--type text/plain\n')

    def test_native_directory_and_cheatsheet_menus(self):
        self.env['PATH'] = str(BIN) + ':' + self.env['PATH']
        (self.home / 'my dir').mkdir()
        self.tool('fd', 'printf "my dir\\n"')
        self.tool('wmenu', 'printf "my dir\\n"')
        result = self.run_script('dmenu-dir')
        self.assertEqual(result.stdout.decode().strip(), str(self.home / 'my dir'))
        self.tool('wmenu', 'printf "reference.pdf\\n"')
        self.tool('zathura', 'printf "%s\\n" "$1" > "$LOG"')
        self.assertEqual(self.run_script('wdmenu-cheatsheets').returncode, 0)
        self.assertEqual(self.log.read_text().strip(), str(self.home / '.config/cheatsheets/reference.pdf'))

    def test_opt_in_centered_fuzzy_picker_receives_music_options(self):
        self.env['DWL_MENU_BACKEND'] = 'fuzzel'
        self.tool('fuzzel', 'printf "%s\\n" "$@" > "$LOG"; cat >/dev/null; printf "/music/example.flac\\n"')
        self.tool('cmus-remote', 'exit 0')
        result = self.run_script('wdmenu-music')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.log.exists(), 'fuzzel was not invoked')
        self.assertEqual(self.log.read_text().splitlines(), ['--dmenu', '--anchor=center', '--match-mode=fzf', '--cache=/dev/null', '-i', '-l', '20', '-p', '🎵 Aggiungi brano >'])

    def test_run_launcher_opt_in_uses_fuzzel_and_executes_selection(self):
        self.env['DWL_MENU_BACKEND'] = 'fuzzel'
        self.tool('dmenu_path', 'printf "example\\n"')
        self.tool('fuzzel', 'printf "%s\\n" "$@" > "$LOG"; cat >/dev/null; printf "example\\n"')
        self.tool('setsid', 'printf "%s\\n" "$*" > "$LOG.exec"')
        result = self.run_script('wdmenu-run', '-l', '4')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(self.log.exists(), 'fuzzel was not invoked')
        self.assertEqual(self.log.read_text().splitlines(), ['--dmenu', '--anchor=center', '--match-mode=fzf', '--cache=/dev/null', '-i', '-l', '4'])
        self.assertIn('example', pathlib.Path(str(self.log) + '.exec').read_text())

    def test_default_run_launcher_uses_wmenu_run(self):
        self.env.pop('DWL_MENU_BACKEND', None)
        self.tool('wmenu-run', 'printf "%s\\n" "$@" > "$LOG"')
        result = self.run_script('wdmenu-run', '-l', '4')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text().splitlines(), ['-l', '4'])

    def test_native_music_menu(self):
        self.tool('wmenu', 'printf "/music/example.flac\\n"')
        self.tool('cmus-remote', 'printf "%s\\n" "$*" > "$LOG"')
        self.assertEqual(self.run_script('wdmenu-music').returncode, 0)
        self.assertEqual(self.log.read_text().strip(), '-q /music/example.flac')

    def test_cancelled_area_preserves_clipboard(self):
        self.tool('slurp', 'exit 1')
        self.tool('wl-copy', 'echo called >> "$LOG"')
        result = self.run_script('dwl-screenshot', 'area')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.log.exists())

    def test_session_uses_existing_bus_or_starts_private_bus(self):
        self.env.pop('DISPLAY', None)
        self.env.pop('WAYLAND_DISPLAY', None)
        self.env.pop('WAYLAND_SOCKET', None)
        self.env['XDG_RUNTIME_DIR'] = str(self.home)
        self.env.pop('DBUS_SESSION_BUS_ADDRESS', None)
        self.tool('dbus-run-session', 'printf "dbus:%s:%s:%s\\n" "$*" "$XDG_SESSION_TYPE" "$XDG_CURRENT_DESKTOP" > "$LOG"')
        self.tool('dwl', 'printf "dwl:%s\\n" "$*" > "$LOG"')
        self.assertEqual(self.run_script('dwl-session').returncode, 0)
        self.assertEqual(self.log.read_text(), 'dbus:-- dwl -s dwl-session-start:wayland:dwl\n')
        self.env['DBUS_SESSION_BUS_ADDRESS'] = 'unix:path=/fake'
        self.assertEqual(self.run_script('dwl-session').returncode, 0)
        self.assertEqual(self.log.read_text(), 'dwl:-s dwl-session-start\n')

    def test_otp_cancellation_does_not_read_or_copy_secret(self):
        store = self.home / '.local/share/pass-otp'
        store.mkdir(parents=True)
        (store / 'entry.gpg').touch()
        self.tool('wmenu', 'exit 1')
        self.tool('pass', 'echo pass >> "$LOG"')
        self.tool('wl-copy', 'echo copy >> "$LOG"')
        result = self.run_script('otpmenu')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.log.exists())

    def test_startup_imports_display_environment_and_sets_wallpaper(self):
        self.env['WAYLAND_DISPLAY'] = 'wayland-test'
        self.env['XDG_CONFIG_HOME'] = str(self.home / 'config')
        wall = self.home / 'config' / 'wallpapers' / 'wall'
        wall.parent.mkdir(parents=True)
        wall.write_text('wall')
        self.tool('dbus-update-activation-environment', 'printf "env:%s\\n" "$*" >> "$LOG"')
        self.tool('swaybg', 'printf "wall:%s\\n" "$*" >> "$LOG"')
        self.tool('gpg-connect-agent', 'exit 0')
        result = self.run_script('dwl-session-start')
        self.assertEqual(result.returncode, 0, result.stderr)
        log = self.log.read_text()
        self.assertIn('WAYLAND_DISPLAY', log)
        self.assertIn('wall:-i ' + str(wall) + ' -m fill', log)

    def test_session_requires_runtime_and_refuses_nested_display(self):
        self.env.pop('XDG_RUNTIME_DIR', None)
        self.env.pop('DISPLAY', None)
        self.env.pop('WAYLAND_DISPLAY', None)
        result = self.run_script('dwl-session')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'XDG_RUNTIME_DIR', result.stderr)
        self.env['XDG_RUNTIME_DIR'] = str(self.home)
        self.env['DISPLAY'] = ':99'
        result = self.run_script('dwl-session')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'nested', result.stderr)

    def test_full_capture_uses_png_clipboard(self):
        self.tool('grim', 'printf capture > "$1"')
        self.tool('wl-copy', 'printf "%s\\n" "$*" > "$LOG"; cat >> "$LOG"')
        result = self.run_script('dwl-screenshot', 'full')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.log.read_text(), '--type image/png\ncapture')

    def test_area_capture_passes_selection_and_copies_png(self):
        self.tool('slurp', 'printf "%s\\n" "-10,20 300x200"')
        self.tool('grim', 'printf "%s\\n" "$1" "$2" > "$LOG.grim"; printf capture > "$3"')
        self.tool('wl-copy', 'printf "%s\\n" "$*" > "$LOG"; cat >> "$LOG"')
        result = self.run_script('dwl-screenshot', 'area')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(pathlib.Path(str(self.log) + '.grim').read_text().splitlines(), ['-g', '-10,20 300x200'])
        self.assertEqual(self.log.read_text(), '--type image/png\ncapture')

    def test_capture_failure_or_empty_output_preserves_clipboard(self):
        self.tool('slurp', 'printf "1,2 30x40\\n"')
        self.tool('wl-copy', 'echo called >> "$LOG"')
        for mode in ('full', 'area'):
            for body in ('exit 1', 'exit 0'):
                with self.subTest(mode=mode, grim=body):
                    self.tool('grim', body)
                    result = self.run_script('dwl-screenshot', mode)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertFalse(self.log.exists())

    def test_clipboard_failure_is_reported_for_both_capture_modes(self):
        self.tool('slurp', 'printf "1,2 30x40\\n"')
        self.tool('grim', 'for last do :; done; printf capture > "$last"')
        self.tool('wl-copy', 'exit 42')
        for mode in ('full', 'area'):
            with self.subTest(mode=mode):
                self.assertEqual(self.run_script('dwl-screenshot', mode).returncode, 42)

    def test_save_rejects_non_png_and_avoids_collisions(self):
        self.tool('wl-paste', 'printf notpng')
        self.assertNotEqual(self.run_script('dwl-screenshot', 'save').returncode, 0)
        self.assertFalse((self.home / 'pictures').exists())
        self.tool('wl-paste', "printf '\\211PNG\\r\\n\\032\\ncontent'")
        self.tool('date', 'echo 20260101-120000')
        first = self.run_script('dwl-screenshot', 'save')
        second = self.run_script('dwl-screenshot', 'save')
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertNotEqual(first.stdout, second.stdout)
        self.assertEqual(pathlib.Path(first.stdout.decode().strip()).read_bytes(), b'\x89PNG\r\n\x1a\ncontent')

if __name__ == '__main__':
    unittest.main()
