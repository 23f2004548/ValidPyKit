import unittest
import subprocess
import sys
import tempfile
import json
from pathlib import Path

class CLITest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, '-m', 'validpykit', *args], capture_output=True, text=True)
    def test_email(self):
        self.assertEqual(self.run_cli('email', 'a@example.com').returncode, 0)
        self.assertEqual(self.run_cli('email', 'bad').returncode, 1)
    def test_ip(self):
        self.assertEqual(self.run_cli('ip', '::1').returncode, 0)
    def test_json_output(self):
        self.assertEqual(json.loads(self.run_cli('pin_code', '800001', '--json').stdout)['valid'], True)
    def test_json_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'data.json'
            path.write_text('{"a":1}')
            self.assertEqual(self.run_cli('check', str(path)).returncode, 0)
            path.write_text('{bad}')
            self.assertEqual(self.run_cli('check', str(path)).returncode, 1)
            path.write_text('NaN')
            self.assertEqual(self.run_cli('check', str(path)).returncode, 1)
    def test_version(self):
        self.assertEqual(self.run_cli('--version').stdout.strip(), '1.0.0rc1')
    def test_range(self):
        self.assertEqual(self.run_cli('number_range', '25', '--minimum', '18', '--maximum', '60').returncode, 0)
    def test_missing_file(self):
        self.assertEqual(self.run_cli('check', 'nonexistent.json').returncode, 2)
