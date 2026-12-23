import unittest
from src.predict import FEATURES, MEASURED, features, predict, weighted_mean


class TestModel(unittest.TestCase):
    def test_do(self):
        self.assertAlmostEqual(weighted_mean([(4.0035,[5.84]),(4.0265,[5.96]),
                                              (4.1067,[5.87])])[0], 5.89, places=3)

    def test_exact(self):
        self.assertEqual(weighted_mean([(0,[2]),(0,[4]),(1,[10])]), [3])

    def test_synthetic_record(self):
        row = dict.fromkeys(MEASURED, 1)
        row.update(deviceSerialNumber='demo', region='demo', latitude=1, longitude=1,
                   latestReceivedDate='2025-12-31T18:00:00Z')
        x = features(row)
        self.assertEqual(x[-3:], [2026, 0, 1])
        keys = [str(i) for i in range(21)]
        model = dict(featureColumns=FEATURES, neighbors=3, scalerMean=[0]*8,
                     scalerScale=[1]*8, featureWeights=[1]*8, trainingX=[x]*3,
                     trainingY=[[4]*21]*3, targetColumns=keys,
                     targetBounds={k:dict(min=0,max=3) for k in keys})
        out = predict(row, model)
        self.assertEqual(len(out), 31)
        self.assertEqual(out['merged_0'], 3)
        self.assertTrue(all(out[k] == row[k] for k in row))
