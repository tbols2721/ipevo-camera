"""Synthetic CLI discovery tests: no camera, GStreamer or real ioctl."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import runpy
import struct
import tempfile
import unittest
from unittest.mock import patch

import camera


class DiscoveryTests(unittest.TestCase):
    def test_list_continues_if_node_disappears_before_name_read(self):
        with tempfile.TemporaryDirectory() as directory:
            sysfs = Path(directory)
            (sysfs / 'video0').mkdir()  # its name disappeared after glob
            (sysfs / 'video2').mkdir()
            (sysfs / 'video2' / 'name').write_text('IPEVO synthetic\n')

            def fake_path(path):
                if path == '/sys/class/video4linux':
                    return sysfs
                self.assertEqual(path, '/dev')
                return Path(path)

            def fake_ioctl(fd, command, capability):
                self.assertEqual(fd, 9)
                self.assertEqual(command, 0x80685600)
                struct.pack_into('II', capability, 84, 1, 0)

            out = StringIO()
            with patch.object(camera, 'Path', side_effect=fake_path), \
                 patch.object(camera.os, 'open', return_value=9) as opened, \
                 patch.object(camera.os, 'close') as closed, \
                 patch.object(camera.fcntl, 'ioctl', side_effect=fake_ioctl), \
                 patch.object(camera, 'gst', side_effect=AssertionError('No capture allowed')), \
                 patch('sys.argv', ['server.py', '--list']), redirect_stdout(out):
                runpy.run_path(str(Path(__file__).with_name('server.py')), run_name='__main__')
                self.assertEqual(opened.call_count, 1)
                self.assertEqual(opened.call_args.args[0], Path('/dev/video2'))
                closed.assert_called_once_with(9)

            self.assertEqual(json.loads(out.getvalue()), [
                {'device': '/dev/video2', 'name': 'IPEVO synthetic',
                 'accessible': True, 'capture': True},
            ])


if __name__ == '__main__':
    unittest.main()
