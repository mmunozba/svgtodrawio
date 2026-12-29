import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from svgcolorreplacer import read_svg, search_and_replace


class SvgTest(unittest.TestCase):
    def test_windows_export_with_existing_class(self):
        svg = ('<?xml version="1.0" encoding="UTF-8"?>'
               '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 4 9">'
               '<title>général</title><path class="st1" d="M0 0"/></svg>')
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "icon.svg"
            filename.write_bytes(svg.encode("cp1252"))
            with self.assertWarns(UserWarning):
                result = search_and_replace(read_svg(filename), "#123456")

        root = ElementTree.fromstring(result)
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(root.find(ns + "title").text, "général")
        self.assertEqual(root.find(ns + "path").get("class"), "st1 iconincolor")
        self.assertIn("#123456", root.find(ns + "style").text)

    def test_utf8_input(self):
        with TemporaryDirectory() as directory:
            filename = Path(directory) / "icon.svg"
            svg = "<svg><title>café 猫</title><path/></svg>"
            filename.write_bytes(svg.encode("utf-8"))
            self.assertEqual(read_svg(filename), svg)
