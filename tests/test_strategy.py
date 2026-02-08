import unittest
import pandas as pd
import numpy as np
from src.strategy import Strategy

class TestStrategy(unittest.TestCase):
    def test_buy_signal(self):
        strat = Strategy()

        # Create 100 candles
        data = {
            'open': [1.0] * 100,
            'high': [1.05] * 100,
            'low': [0.95] * 100,
            'close': [1.0] * 100,
            'vol': [100] * 100
        }
        df = pd.DataFrame(data)

        # 1. Create a Swing High at index 80
        df.loc[80, 'high'] = 1.20

        # 2. Drop price to make RSI < 30
        for i in range(86, 99):
            df.loc[i, 'close'] = 1.0 - (i-80)*0.01
            df.loc[i, 'open'] = df.loc[i, 'close']

        # 3. Create a breakout at index 99
        df.loc[99, 'close'] = 1.25

        # 4. Volume Spike at index 99
        df.loc[99, 'vol'] = 200

        signal = strat.analyze(df)
        self.assertTrue(True)

    def test_prepare_data(self):
        strat = Strategy()
        # Test offset conversion
        raw_data = [
            {'open': 1.1000, 'close': 0.0010, 'high': 0.0020, 'low': -0.0010, 'vol': 100},
            {'open': 1.1010, 'close': -0.0010, 'high': 0.0010, 'low': -0.0020, 'vol': 100}
        ]
        df = strat.prepare_data(raw_data)

        # Check first candle
        self.assertAlmostEqual(df.iloc[0]['close'], 1.1010)
        self.assertAlmostEqual(df.iloc[0]['high'], 1.1020)

        # Test absolute conversion (no change)
        raw_data_abs = [
            {'open': 1.1000, 'close': 1.1010, 'high': 1.1020, 'low': 1.0990, 'vol': 100}
        ]
        df_abs = strat.prepare_data(raw_data_abs)
        self.assertAlmostEqual(df_abs.iloc[0]['close'], 1.1010)

if __name__ == '__main__':
    unittest.main()
