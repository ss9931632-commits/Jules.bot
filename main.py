import os
import time
import logging
import argparse
import sys
from src.xapi import XapiConnector
from src.mock_connector import MockConnector
from src.strategy import Strategy

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Bot")

def main():
    parser = argparse.ArgumentParser(description='XTB Trading Bot')
    parser.add_argument('--live', action='store_true', help='Use live XTB connection instead of Mock')
    parser.add_argument('--symbol', type=str, default='EURUSD', help='Symbol to trade')
    parser.add_argument('--period', type=int, default=1, help='Timeframe in minutes')
    parser.add_argument('--user', type=str, help='XTB User ID')
    parser.add_argument('--password', type=str, help='XTB Password')

    args = parser.parse_args()

    # Credentials
    user_id = args.user or os.environ.get("XTB_USER")
    password = args.password or os.environ.get("XTB_PASSWORD")

    if args.live and (not user_id or not password):
        logger.error("User ID and Password are required for live connection.")
        return

    if not args.live:
        logger.info("Starting in MOCK mode.")
        connector = MockConnector(user_id="mock", password="mock")
    else:
        logger.info("Starting in LIVE mode.")
        # Note: Port might need adjustment (5112 demo, 5124 real)
        connector = XapiConnector(user_id=user_id, password=password)

    strategy = Strategy()

    # Connect
    try:
        connector.connect()
        if not connector.login():
            logger.error("Login failed.")
            return
    except Exception as e:
        logger.error(f"Failed to connect: {e}")
        return

    logger.info(f"Bot started for {args.symbol}. Press Ctrl+C to stop.")

    last_trade_ts = 0

    try:
        while True:
            try:
                # 1. Get Data
                # Start time: last 1000 minutes
                start_ts = int(time.time() * 1000) - (1000 * 60 * 1000)

                response = connector.get_candles(args.symbol, args.period, start_ts)

                if response and response.get('status'):
                    candles = response['returnData']['rateInfos']
                    df = strategy.prepare_data(candles)

                    if not df.empty:
                        # Get current candle timestamp (last closed or current open)
                        # XTB usually sends completed candles or current forming one as last.
                        current_candle_ts = df.iloc[-1]['ctm'] if 'ctm' in df else 0

                        # 2. Analyze
                        signal = strategy.analyze(df)

                        if signal:
                            logger.info(f"Signal Detected: {signal}")

                            # Check if we already traded this candle
                            if current_candle_ts > last_trade_ts:
                                # 3. Execute Trade
                                # cmd: 0=Buy, 1=Sell
                                cmd = 0 if signal == 'BUY' else 1
                                volume = 0.01 # Fixed lot size for demo

                                trade_resp = connector.open_trade(args.symbol, cmd, volume)
                                logger.info(f"Trade Response: {trade_resp}")

                                if trade_resp and trade_resp.get('status'):
                                    last_trade_ts = current_candle_ts
                            else:
                                logger.info(f"Skipping trade: Already traded at timestamp {last_trade_ts}")
                        else:
                            logger.info("No signal.")

                else:
                    logger.warning(f"Failed to get candles: {response}")

            except Exception as e:
                logger.error(f"Error in loop: {e}")

            # Sleep for some time (e.g. 10 seconds for testing, 60s for 1m candle)
            time.sleep(5)

    except KeyboardInterrupt:
        logger.info("Stopping bot...")
    finally:
        connector.disconnect()

if __name__ == "__main__":
    main()
