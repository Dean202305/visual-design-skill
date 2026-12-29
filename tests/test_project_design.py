import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/visual-design/scripts/project_design.py'


class ProjectDesign(unittest.TestCase):
    def test_create_and_protect(self):
        with tempfile.TemporaryDirectory() as tmp:
            for profile in 'admin finance ai team android apple cross showcase'.split():
                folder = Path(tmp) / profile
                cmd = [sys.executable, str(SCRIPT), str(folder), '--profile', profile]
                self.assertEqual(subprocess.check_output(cmd).strip(), b'created')
                doc = folder / 'DESIGN.md'
                self.assertIn(profile, doc.read_text())
                css = folder / 'design-tokens.css'
                self.assertIn('--vd-module-gap', css.read_text())
                doc.write_text('custom')
                css.unlink()
                self.assertEqual(subprocess.check_output(cmd).strip(), b'existing')
                self.assertEqual(doc.read_text(), 'custom')
                self.assertFalse(css.exists())
