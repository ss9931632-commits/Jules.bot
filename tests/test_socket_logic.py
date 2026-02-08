import unittest
import json
from unittest.mock import MagicMock
from src.xapi import XapiConnector

class TestSocketLogic(unittest.TestCase):
    def test_chunked_json_reading(self):
        connector = XapiConnector(user_id="test", password="test")

        # Mock socket
        mock_socket = MagicMock()
        connector.socket = mock_socket

        # The data we want to receive: {"status": true}
        # Split into chunks: '{"sta', 'tus": ', 'true}'
        chunks = [b'{"sta', b'tus": ', b'true}']

        # Configure recv to return these chunks then simulate waiting/stop
        mock_socket.recv.side_effect = chunks

        response = connector._send_command("ping")

        self.assertEqual(response, {"status": True})
        self.assertEqual(mock_socket.recv.call_count, 3)

if __name__ == '__main__':
    unittest.main()
