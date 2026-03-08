import unittest
import pandas as pd

from forecasting.feature_engineering import create_lag_features, build_training_matrix
from forecasting.model_training import ModelTrainer


class ForecastingSmokeTests(unittest.TestCase):
    def test_lag_matrix(self):
        # build a tiny dataset with two series
        dates = pd.date_range('2025-01-01', periods=5)
        df = pd.DataFrame({8: [1, 2, 3, 4, 5], 9: [5, 4, 3, 2, 1]}, index=dates)
        lagged = create_lag_features(df, max_lag=2)
        # should have original 2 cols plus 2*2 lag cols
        self.assertEqual(lagged.shape[1], 6)
        # check one value
        self.assertEqual(lagged.loc['2025-01-03', 'lag_8_1'], 2)

    def test_training_matrix(self):
        dates = pd.date_range('2025-01-01', periods=10)
        df = pd.DataFrame({34: range(10)}, index=dates)
        X, y = build_training_matrix(df, target_series=34, max_lag=3, horizon=1)
        # we expect 10-3-1=6 rows
        self.assertEqual(len(X), 6)
        self.assertTrue('lag_34_1' in X.columns)
        self.assertEqual(y.iloc[0], 4)

    def test_trainer(self):
        # synthetic linear series
        dates = pd.date_range('2025-01-01', periods=50)
        base = pd.Series(range(50), index=dates)
        df = pd.DataFrame({34: base})
        trainer = ModelTrainer(target_series=34, max_lag=5, horizon=1)
        results = trainer.fit(df)
        self.assertIn('test_mae', results)
        # make sure model saved/loaded works
        trainer.save('/tmp/test_model.pkl')
        loaded = ModelTrainer.load('/tmp/test_model.pkl')
        self.assertEqual(loaded.target_series, 34)


if __name__ == '__main__':
    unittest.main()
