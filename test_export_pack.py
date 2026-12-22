import io
import unittest
import zipfile

import export_pack

BASE = dict(power_kw=5, rpm=1440, z1=20, z2=40, module=3, face=30, allow_mpa=150)


class ExportPackTest(unittest.TestCase):
    def test_contents(self):
        with zipfile.ZipFile(io.BytesIO(export_pack.build(BASE))) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(len(z.namelist()), 6)


if __name__ == "__main__":
    unittest.main()
