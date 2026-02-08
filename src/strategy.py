import pandas as pd
import logging
from src.indicators import calculate_rsi, calculate_sma, get_last_swings

logger = logging.getLogger(__name__)

class Strategy:
    def __init__(self):
        pass

    def prepare_data(self, rate_infos):
        """
        Converts XTB API candle data to a DataFrame with absolute prices.
        XTB sends relative values for High, Low, Close (relative to Open).
        """
        df = pd.DataFrame(rate_infos)

        # Check if we need to convert relative prices
        # Usually XTB returns 'open', 'close', 'high', 'low' where c, h, l are offsets.
        # But sometimes (depending on mode/connector) they might be absolute.
        # Let's assume they are offsets as per standard XAPI.
        # However, our MockConnector returns absolute values.
        # We need to detect or assume.

        # Safe heuristic: If 'high' is very small (like 0.0005) while 'open' is large (1.1000), it's an offset.
        # If 'high' is ~ 'open', it's absolute.

        if not df.empty:
            sample_open = df['open'].iloc[0]
            sample_high = df['high'].iloc[0]

            # Simple heuristic check
            if abs(sample_high) < (sample_open * 0.5):
                # It's an offset
                df['close'] = df['open'] + df['close']
                df['high'] = df['open'] + df['high']
                df['low'] = df['open'] + df['low']
                # Normalize digits (floating point issues)
                df['close'] = df['close'].round(5)
                df['high'] = df['high'].round(5)
                df['low'] = df['low'].round(5)

        return df

    def analyze(self, df):
        """
        Runs indicators and checks for signals.
        Returns: 'BUY', 'SELL', or None
        """
        if len(df) < 50:
            return None # Not enough data

        # Indicators
        df['rsi'] = calculate_rsi(df['close'], period=14)
        df['vol_sma'] = calculate_sma(df['vol'], period=20)

        last_high, last_low = get_last_swings(df, window=5)

        current_candle = df.iloc[-1]
        prev_candle = df.iloc[-2] # Confirmation usually on close

        # Logic
        # RSI Condition
        rsi = current_candle['rsi']

        # Volume Condition
        vol = current_candle['vol']
        vol_sma = current_candle['vol_sma']
        vol_spike = vol > (vol_sma * 1.5)

        # Structure Condition
        # We look for a breakout of the *last confirmed* swing.

        signal = None

        # BUY Logic
        # 1. RSI Oversold (e.g., < 30) - Or maybe we want RSI divergence?
        # User said "using RSI". Often trend reversal = Oversold then Break of Structure.
        if rsi < 30 and vol_spike and last_high is not None:
             if current_candle['close'] > last_high:
                 # Break of Structure Up
                 signal = 'BUY'
                 logger.info(f"BUY SIGNAL: RSI={rsi:.2f}, Vol={vol}, Breakout > {last_high}")

        # SELL Logic
        if rsi > 70 and vol_spike and last_low is not None:
             if current_candle['close'] < last_low:
                 # Break of Structure Down
                 signal = 'SELL'
                 logger.info(f"SELL SIGNAL: RSI={rsi:.2f}, Vol={vol}, Breakout < {last_low}")

        return signal
