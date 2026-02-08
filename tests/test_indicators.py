import unittest
import pandas as pd
import numpy as np
from src.indicators import calculate_rsi, calculate_sma, get_last_swings

class TestIndicators(unittest.TestCase):
    def test_sma(self):
        data = pd.Series([10, 20, 30, 40, 50])
        sma = calculate_sma(data, 3)
        self.assertEqual(sma.iloc[2], 20)
        self.assertEqual(sma.iloc[4], 40)

    def test_swings(self):
        data = {
            'high': [10, 15, 20, 18, 14, 16],
            'low':  [8,  12, 18, 12, 10, 12]
        }
        df = pd.DataFrame(data)

        last_h, last_l = get_last_swings(df, window=1)
        self.assertEqual(last_h, 20)
        self.assertEqual(last_l, 10)

    def test_rsi(self):
        data = pd.Series(np.random.rand(100) * 100)
        rsi = calculate_rsi(data, 14)
        self.assertFalse(rsi.isnull().all())
        self.assertTrue(0 <= rsi.iloc[-1] <= 100)

if __name__ == '__main__':
    unittest.main()
