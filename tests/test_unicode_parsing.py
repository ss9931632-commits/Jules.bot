import unittest
import json
from unittest.mock import MagicMock
from src.xapi import XapiConnector

class TestUnicodeError(unittest.TestCase):
    def test_unicode_split_error(self):
        connector = XapiConnector(user_id="test", password="test")

        # Mock socket
        mock_socket = MagicMock()
        connector.socket = mock_socket

        # ensure_ascii=False to get raw UTF-8 bytes for €
        full_json = json.dumps({"currency": "€"}, ensure_ascii=False).encode('utf-8')

        # Split specifically to break the euro sign (b'\xe2\x82\xac')
        euro_start = full_json.find(b'\xe2')
        if euro_start == -1:
            self.fail("Could not find euro byte sequence")

        # Split after the first byte of the euro sign
        # chunk1 ends with \xe2
        chunk1 = full_json[:euro_start+1]
        # chunk2 starts with \x82\xac
        chunk2 = full_json[euro_start+1:]

        chunks = [chunk1, chunk2]

        mock_socket.recv.side_effect = chunks

        try:
            result = connector._send_command("test_unicode")
            self.assertEqual(result, {"currency": "€"})
            print("Successfully decoded split multi-byte character!")
        except Exception as e:
            self.fail(f"Caught unexpected exception: {type(e).__name__}: {e}")

if __name__ == '__main__':
    unittest.main()
