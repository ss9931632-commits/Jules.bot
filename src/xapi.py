import socket
import ssl
import json
import logging
import time
import codecs
from datetime import datetime

logger = logging.getLogger(__name__)

class XapiConnector:
    """
    Connector for XTB xAPI.

    WARNING: As of March 2025, XTB has reportedly disabled access via xapi.xtb.com.
    Please verify the current API host address in your XTB Client Office.

    Standard xAPI protocol involves sending JSON commands over a TCP (SSL) socket.
    """
    def __init__(self, user_id, password, host='xapi.xtb.com', port=5124, demo=True):
        self.user_id = user_id
        self.password = password
        self.host = host
        self.port = port
        self.demo = demo
        self.socket = None
        self.stream_session_id = None

    def connect(self):
        """Establishes SSL connection to the server."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            context = ssl.create_default_context()
            self.socket = context.wrap_socket(sock, server_hostname=self.host)
            self.socket.connect((self.host, self.port))
            logger.info(f"Connected to {self.host}:{self.port}")
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            raise

    def disconnect(self):
        if self.socket:
            self.socket.close()
            self.socket = None
            logger.info("Disconnected")

    def _send_command(self, command_name, arguments=None):
        """Sends a JSON command and returns the response."""
        if not self.socket:
            raise ConnectionError("Not connected")

        msg = {"command": command_name}
        if arguments:
            msg["arguments"] = arguments

        # Optional: pretty print for debugging
        # logger.debug(f"Sending: {msg}")

        try:
            self.socket.sendall(json.dumps(msg).encode('utf-8'))

            # Read until valid JSON is received
            # Use incremental decoder to handle multi-byte characters split across chunks
            decoder = codecs.getincrementaldecoder("utf-8")(errors='strict')
            buffer = []

            while True:
                chunk = self.socket.recv(4096)
                if not chunk:
                    raise ConnectionError("Socket closed by server")

                decoded_chunk = decoder.decode(chunk, final=False)
                if decoded_chunk:
                    buffer.append(decoded_chunk)

                    # Optimization: Only attempt to parse if the chunk ends with a closing brace
                    # or bracket. We strip trailing whitespace for robustness.
                    stripped = decoded_chunk.strip()
                    if stripped and stripped[-1] in ('}', ']'):
                        try:
                            # Try to decode the accumulated buffer
                            # "".join is much faster than += in a loop
                            return json.loads("".join(buffer))
                        except json.JSONDecodeError:
                            # Incomplete JSON, continue reading
                            continue

        except Exception as e:
            logger.error(f"Error communicating with API: {e}")
            raise

    def login(self):
        """Logs in to the API."""
        resp = self._send_command("login", {
            "userId": self.user_id,
            "password": self.password
        })

        if resp.get("status") == True:
            self.stream_session_id = resp.get("streamSessionId")
            logger.info(f"Logged in successfully. Session ID: {self.stream_session_id}")
            return True
        else:
            logger.error(f"Login failed: {resp}")
            return False

    def get_candles(self, symbol, period, start_timestamp):
        """
        Fetches chart data.
        period: 1 (min), 5, 15, 30, 60, 240, 1440, 10080, 43200
        start_timestamp: Unix timestamp in ms
        """
        # Command 'getChartLastRequest' fetches the most recent candles
        # Or 'getChartRangeRequest'. Let's use getChartLastRequest for live trading.

        # Note: XAPI args structure might differ. This is the standard structure.
        args = {
            "info": {
                "period": period,
                "start": start_timestamp,
                "symbol": symbol
            }
        }

        return self._send_command("getChartLastRequest", args)

    def open_trade(self, symbol, cmd, volume):
        """
        Opens a trade.
        cmd: 0 (Buy), 1 (Sell)
        volume: Lots
        """
        # We need tradeTransInfo
        # This usually requires current price, etc.
        # For simplicity, we implement the structure.

        args = {
            "tradeTransInfo": {
                "cmd": cmd,
                "customComment": "BotTrade",
                "expiration": 0,
                "offset": 0,
                "order": 0,
                "price": 0.0, # Market order needs 0 or current price? Usually 0 for market if slippage allows, but XTB is strict.
                "sl": 0.0,
                "tp": 0.0,
                "symbol": symbol,
                "type": 0, # 0 = OPEN
                "volume": volume
            }
        }
        return self._send_command("tradeTransaction", args)
