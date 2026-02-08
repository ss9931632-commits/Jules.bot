import logging
import pandas as pd
import numpy as np
import time

logger = logging.getLogger(__name__)

class MockConnector:
    """
    Mock connector for testing and simulation.
    Generates random price data.
    """
    def __init__(self, user_id, password):
        self.user_id = user_id
        self.connected = False
        self.current_price = 1.1000
        self.history = []
        self._generate_history()

    def _generate_history(self):
        # Generate 100 candles of history
        price = 1.1000
        ts = int(time.time() * 1000) - (100 * 60 * 1000)

        for _ in range(100):
            change = (np.random.random() - 0.5) * 0.0010
            price += change

            # Make a candle
            open_p = price
            high_p = price + abs(np.random.random() * 0.0005)
            low_p = price - abs(np.random.random() * 0.0005)
            close_p = price + (np.random.random() - 0.5) * 0.0005

            # Ensure logical consistency
            high_p = max(open_p, close_p, high_p)
            low_p = min(open_p, close_p, low_p)

            self.history.append({
                'timestamp': ts,
                'open': open_p,
                'high': high_p,
                'low': low_p,
                'close': close_p,
                'vol': np.random.randint(100, 1000)
            })
            ts += 60 * 1000 # 1 minute

    def connect(self):
        self.connected = True
        logger.info("Mock Connected")

    def disconnect(self):
        self.connected = False
        logger.info("Mock Disconnected")

    def login(self):
        if self.connected:
            return True
        return False

    def get_candles(self, symbol, period, start_timestamp):
        """
        Returns the mock history + one new candle simulating live feed.
        """
        # Add a new candle to history
        last_close = self.history[-1]['close']
        new_close = last_close + (np.random.random() - 0.5) * 0.0010
        ts = self.history[-1]['timestamp'] + (60 * 1000)

        new_candle = {
            'timestamp': ts,
            'open': last_close,
            'high': max(last_close, new_close) + 0.0001,
            'low': min(last_close, new_close) - 0.0001,
            'close': new_close,
            'vol': np.random.randint(100, 1000)
        }
        self.history.append(new_candle)
        if len(self.history) > 200:
            self.history.pop(0)

        # Filter by start_timestamp
        filtered_history = [c for c in self.history if c['timestamp'] >= start_timestamp]

        # Format response like XTB API
        # { "status": True, "returnData": { "rateInfos": [...] } }
        return {
            "status": True,
            "returnData": {
                "rateInfos": filtered_history
            }
        }

    def open_trade(self, symbol, cmd, volume):
        logger.info(f"MOCK TRADE EXECUTED: Symbol={symbol}, Cmd={cmd}, Volume={volume}")
        return {"status": True, "returnData": {"order": 12345}}
