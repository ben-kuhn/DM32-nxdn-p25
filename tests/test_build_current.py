import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location('build_current', Path(__file__).parents[1] / 'tools/build_current.py')
build_current = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_current)



class AprsProfiles(unittest.TestCase):
    def test_tetra_and_lora_share_the_specific_handheld_build(self):
        for options, enabled in ((['--tetra'], True), (['--tetra', '--tetra-board', 'dm1801pro'], False)):
            with self.subTest(options=options), patch('sys.argv', ['build_current.py', *options]), \
                    patch.object(build_current, 'check_monitor_cw'), \
                    patch.object(build_current, 'prepare'), \
                    patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                    patch.object(build_current, 'run') as run:
                build_current.main()
                raw = [call.args[-1].name for call in run.call_args_list
                       if call.args[:3] == ('git', 'apply', '--binary')]
                names = [name for name in raw if not name.startswith('kiss-')]
                self.assertEqual(names.count('tetra-lora-aprs.patch'), int(enabled))
                self.assertEqual(names.count('talkaround-direct.patch'), int(enabled))
                if enabled:
                    self.assertEqual(names[-3:], ['aprs-rx-auto-tune.patch', 'tetra-lora-aprs.patch',
                                                  'talkaround-direct.patch'])
                    self.assertLess(names.index('tetra-rx.patch'), names.index('aprs-rx-auto-tune.patch'))
                    self.assertIn('CONFIG_TETRA=y', run.call_args.args)
                    self.assertIn('GITVERSION=eeb1b0ef-tetra', run.call_args.args)


class BuildTreeGuards(unittest.TestCase):
    def test_high_band_gain_default_and_opt_out(self):
        cases = (([], True), (['--weak-uhf-rx'], True), (['--no-weak-uhf-rx'], False))
        for options, enabled in cases:
            args = ['build_current.py', *options]
            with self.subTest(options=options), patch('sys.argv', args), \
                    patch.object(build_current, 'check_monitor_cw'), \
                    patch.object(build_current, 'prepare'), \
                    patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                    patch.object(build_current, 'run') as run:
                build_current.main()
                applied = [call.args[-1] for call in run.call_args_list
                           if call.args[:3] == ('git', 'apply', '--binary')]
                self.assertEqual(applied.count(build_current.PATCH_DIR / 'weak-uhf-rx.patch'), int(enabled))

    def test_phase2_tracking_requires_phase2_and_follows_simulcast(self):
        for options in ([], ['--p25-phase2'], ['--extended-fm']):
            with self.subTest(options=options), patch('sys.argv', ['build_current.py', *options]), \
                    patch.object(build_current, 'check_monitor_cw'), \
                    patch.object(build_current, 'prepare'), \
                    patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                    patch.object(build_current, 'run') as run:
                build_current.main()
                raw = [call.args[-1].name for call in run.call_args_list
                       if call.args[:3] == ('git', 'apply', '--binary')]
                applied = [name for name in raw if not name.startswith('kiss-')]
                self.assertEqual(applied.count('capacity-plus.patch'), 1)
                self.assertEqual(applied.count('air-grid-dtmf.patch'), 1)
                self.assertEqual(applied.count('easy-controls.patch'), 1)
                self.assertEqual(applied.count('registry-make-env.patch'), 1)
                self.assertEqual(applied.count('factory-centered-scroll-ci.patch'), 1)
                self.assertEqual(applied.count('large-bubble-menus.patch'), 1)
                self.assertLess(applied.index('frequency-copy-lang.patch'), applied.index('large-bubble-menus.patch'))
                self.assertEqual(applied.count('dtmf-dcs-ctcss-only.patch'), 1)
                self.assertLess(applied.index('large-bubble-menus.patch'), applied.index('dtmf-dcs-ctcss-only.patch'))
                self.assertEqual(applied[-5:], ['dtmf-dcs-ctcss-only.patch', 'radio-channel-delete.patch',
                                                'aprs-beacon-formats.patch', 'aprs-rx-auto-tune.patch',
                                                'talkaround-direct.patch'])
                self.assertNotIn('tetra-lora-aprs.patch', applied)
                self.assertNotIn('aprs-lora-beacon-format.patch', applied)
                self.assertEqual(applied.count('radio-issues-dec14.patch'), 1)
                self.assertEqual(applied.count('ysf-room-memory.patch'), 1)
                self.assertEqual(applied.count('p25-trunk-manual-hold.patch'), 1)
                self.assertLess(applied.index('ysf-wiresx-reply.patch'), applied.index('ysf-room-memory.patch'))
                tracking = 'p25-phase2-rx-tracking.patch'
                self.assertEqual(applied.count('wiresx-status-confirmation.patch'), 1)
                self.assertEqual(applied.count('ysf-wiresx-directory.patch'), 1)
                self.assertEqual(applied.count('ysf-wiresx-reply-diagnostics.patch'), 1)
                self.assertEqual(applied.index('ysf-wiresx-reply-diagnostics.patch'),
                                 applied.index('ysf-wiresx-directory.patch') + 1)
                self.assertEqual(applied.count('dm32-ysf-budget.patch'), int('--p25-phase2' not in options))
                self.assertLess(applied.index('wiresx-status-confirmation.patch'), applied.index('ysf-wiresx-directory.patch'))
                self.assertEqual(applied.index('ysf-wiresx-model-code.patch'), applied.index('ysf-wiresx-reply-diagnostics.patch') + 1)
                self.assertEqual(applied.index('ysf-wiresx-long-reply.patch'), applied.index('ysf-wiresx-model-code.patch') + 1)
                self.assertEqual(applied.count('extended-fm.patch'), int('--extended-fm' in options))
                if '--extended-fm' in options:
                    command = run.call_args_list[-1].args
                    self.assertIn('BUILD=build/dm32-ext-fm', command)
                    self.assertIn('GITVERSION=eeb1b0ef-xfm', command)
                    # The fork keeps the satellite TLE store off (flash fit; --with satellite opts in).
                    self.assertIn('CONFIG_SATELLITE_TLE=n', command)
                self.assertEqual(applied.count(tracking), int('--p25-phase2' in options))
                if '--p25-phase2' in options:
                    self.assertLess(applied.index('p25-simulcast.patch'), applied.index(tracking))

    def test_caller_extensions_build_with_the_registry_fix(self):
        # Every caller extension sets a CONFIG_ that other boards' checks refuse; the registry patch keeps it to dm32
        options = ['--extension', 'p25-gps', '--extension', 'ysf-gps']
        with patch('sys.argv', ['build_current.py', *options]), \
                patch.object(build_current, 'check_monitor_cw'), \
                patch.object(build_current, 'prepare'), \
                patch.object(build_current, 'out', side_effect=['eeb1b0ef', '1796523680']), \
                patch.object(build_current, 'run') as run:
            build_current.main()
            applied = [call.args[-1].name for call in run.call_args_list
                       if call.args[:3] == ('git', 'apply', '--binary')]
            make = next(call.args for call in run.call_args_list if call.args[0] == 'make')
            self.assertLess(applied.index('registry-make-env.patch'), applied.index('p25-caller-position.patch'))
            self.assertIn('CONFIG_P25_GPS=y', make)
            self.assertIn('CONFIG_YSF_GPS=y', make)

    def test_refuses_nonempty_directory_without_initializing_git(self):
        with TemporaryDirectory() as directory:
            tree = Path(directory)
            existing = tree / 'backup.txt'
            existing.write_text('keep this file', encoding='utf-8')
            with patch.object(build_current, 'run') as run:
                run.side_effect = AssertionError('Git ran in a nonempty directory')
                with self.assertRaisesRegex(SystemExit, 'not empty'):
                    build_current.prepare(tree)
                run.assert_not_called()
            self.assertEqual(existing.read_text(encoding='utf-8'), 'keep this file')
            self.assertFalse((tree / '.git').exists())


if __name__ == '__main__':
    unittest.main()
