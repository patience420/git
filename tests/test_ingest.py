import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from course_rag.ingest import DocumentReadError, read_txt, split_paragraphs


class IngestTests(unittest.TestCase):
    def test_blank_lines_split_but_single_newline_stays_inside_paragraph(self):
        text = "  栈是线性表。\n采用后进先出。 \n\n\t\n示例\n"
        parts = split_paragraphs(text)
        self.assertEqual([p.text for p in parts], ["栈是线性表。\n采用后进先出。", "示例"])
        self.assertEqual([p.paragraph_no for p in parts], [1, 2])
        for part in parts:
            self.assertEqual(text[part.start_char:part.end_char], part.text)

    def test_crlf_and_no_final_newline_keep_exact_positions(self):
        text = "\r\n第一段\r\n续行\r\n \r\n第二段"
        parts = split_paragraphs(text)
        self.assertEqual(len(parts), 2)
        for part in parts:
            self.assertEqual(text[part.start_char:part.end_char], part.text)

    def test_empty_and_whitespace(self):
        for text in ("", " \t\n\r\n"):
            self.assertEqual(split_paragraphs(text), ())

    def test_utf8_bom_and_version_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "课程.txt"
            path.write_bytes(b"\xef\xbb\xbf" + "栈\n\n例题".encode())
            first = read_txt(path)
            self.assertEqual(first.paragraphs[0].text, "栈")
            self.assertEqual(first.source_name, "课程.txt")
            self.assertEqual(first.source_sha256, read_txt(path).source_sha256)
            path.write_text("队列", encoding="utf-8")
            self.assertNotEqual(first.source_sha256, read_txt(path).source_sha256)

    def test_missing_unsupported_and_empty_files(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for path in (base / "missing.txt", base / "scan.pdf"):
                with self.assertRaises(DocumentReadError):
                    read_txt(path)
            empty = base / "empty.txt"
            empty.write_text("\n\t", encoding="utf-8")
            with self.assertRaises(DocumentReadError):
                read_txt(empty)

    def test_explicit_gb18030_and_invalid_encoding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "old.txt"
            path.write_bytes("课程资料".encode("gb18030"))
            with self.assertRaises(DocumentReadError):
                read_txt(path)
            self.assertEqual(read_txt(path, "gb18030").paragraphs[0].text, "课程资料")
            with self.assertRaises(DocumentReadError):
                read_txt(path, "unknown-encoding")

    def test_cli_creates_parent_and_writes_roundtrippable_json(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test.txt"
            output = Path(folder) / "processed" / "document.json"
            source.write_text("栈\n\n出栈", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "course_rag", "ingest", str(source), "--output", str(output)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            body = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(body["schema_version"], 1)
            self.assertEqual(body["paragraphs"][1]["paragraph_no"], 2)

    def test_cli_rejects_txt_output_and_leaves_source_intact(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "test.txt"
            source.write_text("不能覆盖的原文", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-m", "course_rag", "ingest", str(source), "--output", str(source)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(source.read_text(encoding="utf-8"), "不能覆盖的原文")


if __name__ == "__main__":
    unittest.main()
