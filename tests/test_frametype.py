import os
import sys

myPath = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, myPath + '/../')

import unittest
import meterbus
from meterbus.exceptions import *


class TestSequenceFunctions(unittest.TestCase):
    def setUp(self):
        self.invalid_frame = b"\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00"
        self.ack_frame = b"\xE5"
        self.short_frame = b"\x10\x08\x0b\x13\x16"
        self.control_frame = b"\x68\x03\x03\x68\x08\x0b\x72\x85\x16"
        self.long_frame = (b"\x68\x3d\x3d\x68\x08\x0b\x72\x21\x00\x00\x00\xb0\x5c\x02"
                           b"\x1b\x12\x00\x00\x00\x0c\x78\x49\x04\x00\x64\x02\x75\x0a"
                           b"\x00\x01\xfd\x71\x1e\x2f\x2f\x0a\x66\x20\x02\x0a\xfb\x1a"
                           b"\x31\x05\x02\xfd\x97\x1d\x00\x00\x2f\x2f\x2f\x2f\x2f\x2f"
                           b"\x2f\x2f\x2f\x2f\x2f\x2f\x2f\x2f\x2f\xdd\x16")

    def test_ack_frame(self):
        tele = meterbus.load(self.ack_frame)
        self.assertIsInstance(tele, meterbus.TelegramACK)

    def test_short_frame(self):
        tele = meterbus.load(self.short_frame)
        self.assertIsInstance(tele, meterbus.TelegramShort)

    def test_control_frame(self):
        tele = meterbus.load(self.control_frame)
        self.assertIsInstance(tele, meterbus.TelegramControl)

    def test_long_frame(self):
        tele = meterbus.load(self.long_frame)
        self.assertIsInstance(tele, meterbus.TelegramLong)

    def test_long_frame_rejects_data_beyond_declared_length(self):
        declared_length = 240
        payload = bytes([0x01, 0x80, 0x00, 0xFF]) * 60
        header = bytes([
            0x68, declared_length, declared_length, 0x68,
            0x08, 0x01,
            0x72,
            0x00, 0x00, 0x00, 0x00,
            0x00, 0x00,
            0x00,
            0x00,
            0x00,
            0x00,
            0x00, 0x00,
        ])
        checksum = (sum(header[4:]) + sum(payload)) % 256
        frame = header + payload + bytes([checksum, 0x16])

        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramLong.parse(frame)

    def test_long_frame_truncated_body_header(self):
        # Valid length and checksum, but the fixed data header stops
        # after the access number
        frame = bytes.fromhex("680c0c680802727856341224f927ced97b16")
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.load(frame)

    def test_long_frame_truncated_record(self):
        # Valid length and checksum, last record uses a plain-text VIF
        # (0xFC) but its length byte is missing
        frame = bytes.fromhex(
            "681111680805723408005496153200f200000002fcdc16")
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.load(frame)

    def test_control_frame_wrong_length(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.load(bytes.fromhex("6803036808017b" + "00" * 9 + "8416"))

    def test_short_frame_wrong_length(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.load(bytes.fromhex("10129b680400"))

    def test_ack_parse_fail(self):
        with self.assertRaises(FrameMismatch):
            # Give it the wrong frame
            meterbus.TelegramACK.parse(list(self.invalid_frame))

    def test_short_parse_fail(self):
        with self.assertRaises(FrameMismatch):
            # Give it the wrong frame
            meterbus.TelegramShort.parse(list(self.invalid_frame))

    def test_control_parse_fail(self):
        with self.assertRaises(FrameMismatch):
            # Give it the wrong frame
            meterbus.TelegramControl.parse(list(self.invalid_frame))

    def test_long_parse_fail(self):
        with self.assertRaises(FrameMismatch):
            # Give it the wrong frame
            meterbus.TelegramLong.parse(list(self.invalid_frame))

    def test_ack_parse_empty(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramACK.parse([])

    def test_short_parse_empty(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramShort.parse([])

    def test_control_parse_empty(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramControl.parse([])

    def test_long_parse_empty(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramLong.parse([])

    def test_ack_parse_none(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramACK.parse(None)

    def test_short_parse_none(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramShort.parse(None)

    def test_control_parse_none(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramControl.parse(None)

    def test_long_parse_none(self):
        with self.assertRaises(MBusFrameDecodeError):
            meterbus.TelegramLong.parse(None)

if __name__ == '__main__':
    unittest.main()
