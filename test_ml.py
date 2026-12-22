import importlib.util
import os
import tempfile
import unittest

import cv2
import numpy as np

import gear
import ml_data as data
import ml_models as models
import ml_timeseries as timeseries
import ml_vision as vision


class MLTest(unittest.TestCase):
    def test_sql_and_model(self):
        df = data.make_dataset(1500)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "g.db")
            data.to_sql(df, path)
            best = data.best_designs(path)
        self.assertTrue((best.bending_sf >= 1.5).all())
        self.assertGreater(models.train_ml(df)[1], 0.9)

    def test_timeseries(self):
        rms = 2 + 0.01 * np.arange(300)
        _, hours = timeseries.analyse(rms)
        self.assertTrue(abs(hours - 211) < 1)
        rms[250] = 20
        self.assertTrue(timeseries.analyse(rms)[0].anomaly[250])

    def test_vision(self):
        for z in (20, 40):
            img = np.full((600, 600), 255, np.uint8)
            pts = np.array(gear.profile(z, 500 / (z + 2))) + 300
            cv2.fillPoly(img, [pts.astype(np.int32)], 0)
            self.assertEqual(vision.count_teeth(img), z)

    @unittest.skipUnless(importlib.util.find_spec("torch"), "torch is not installed")
    def test_deep(self):
        self.assertGreater(models.train_deep(data.make_dataset(1500))[1], 0.9)


if __name__ == "__main__":
    unittest.main()
