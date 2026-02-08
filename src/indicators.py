import pandas as pd
import numpy as np

def calculate_rsi(series, period=14):
    """
    Calculates the Relative Strength Index (RSI).
    """
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)

    # Use Wilder's smoothing (EMA)
    avg_gain = gain.ewm(alpha=1/period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/period, min_periods=period, adjust=False).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_sma(series, period):
    """
    Calculates Simple Moving Average.
    """
    return series.rolling(window=period).mean()

def get_last_swings(df, window=2):
    """
    Identifies the last confirmed Swing High and Swing Low.
    A swing is defined as a point higher/lower than 'window' bars on both sides.
    Returns (last_swing_high, last_swing_low) values.
    """
    # We iterate backwards from the most recent completed bar
    # A swing at index i requires data up to i + window.
    # So we can only detect swings up to index (len(df) - 1 - window).

    last_high = None
    last_low = None

    # Check swings
    # We need to find the most recent one.
    # Vectorized approach to find all swings first

    highs = df['high']
    lows = df['low']

    # Find Swing Highs
    # A candle i is a swing high if it is the max of the window (i-window to i+window)
    # shifting:

    is_swing_high = pd.Series(True, index=df.index)
    is_swing_low = pd.Series(True, index=df.index)

    for i in range(1, window + 1):
        is_swing_high &= (highs > highs.shift(i)) & (highs > highs.shift(-i))
        is_swing_low &= (lows < lows.shift(i)) & (lows < lows.shift(-i))

    # Valid swings are only those where we have enough future data.
    # shift(-i) brings future data to current row.
    # If we are at the end of the dataframe, shift(-i) is NaN, so comparison is False.
    # That is correct, we can't confirm a swing at the very last candle.

    swing_highs = df[is_swing_high]
    swing_lows = df[is_swing_low]

    if not swing_highs.empty:
        last_high = swing_highs['high'].iloc[-1]

    if not swing_lows.empty:
        last_low = swing_lows['low'].iloc[-1]

    return last_high, last_low
