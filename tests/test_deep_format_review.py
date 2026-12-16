import tempfile
import unittest
from pathlib import Path

from scripts.deep_format_review import inspect_onnx, read_varint


def varint(value):
    out = bytearray()
    while value > 0x7F:
        out.append((value & 0x7F) | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def field_bytes(number, value):
    return varint((number << 3) | 2) + varint(len(value)) + value


def field_varint(number, value):
    return varint(number << 3) + varint(value)


class DeepFormatTests(unittest.TestCase):
    def test_reads_varint(self):
        self.assertEqual(read_varint(b"\x96\x01", 0), (150, 2))

    def test_inspects_onnx_graph_metadata_without_loading_weights(self):
        node = field_bytes(4, b"Identity")
        graph = field_bytes(1, node) + field_bytes(2, b"test-graph")
        model = field_varint(1, 8) + field_bytes(7, graph)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "minimal.onnx"
            path.write_bytes(model)
            result = inspect_onnx(path)
        self.assertEqual(result["ir_version"], 8)
        self.assertEqual(result["graph_name"], "test-graph")
        self.assertEqual(result["node_count"], 1)
        self.assertEqual(result["operator_counts"], {"Identity": 1})
        self.assertFalse(result["tensor_weights_executed"])


if __name__ == "__main__":
    unittest.main()
