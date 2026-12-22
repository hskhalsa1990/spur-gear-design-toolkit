"""Runs the whole Streamlit app headless. Skipped when Streamlit is not installed."""
import importlib.util
import pathlib
import unittest

HAS_STREAMLIT = importlib.util.find_spec("streamlit") is not None
APP = str(pathlib.Path(__file__).with_name("app.py"))


@unittest.skipUnless(HAS_STREAMLIT, "streamlit is not installed")
class AppSmokeTest(unittest.TestCase):
    def run_app(self, helix=0):
        from streamlit.testing.v1 import AppTest
        at = AppTest.from_file(APP, default_timeout=120).run()
        if helix:
            next(s for s in at.slider if s.label.startswith("Helix")).set_value(helix).run()
        self.assertEqual([e.value for e in at.exception], [])

    def test_spur(self):
        self.run_app()

    def test_helical(self):
        self.run_app(helix=20)


if __name__ == "__main__":
    unittest.main()
