"""从项目根目录运行 python -m course_rag --help。"""

import argparse
import json
from pathlib import Path

from .ingest import DocumentReadError, read_txt


def main() -> int:
    parser = argparse.ArgumentParser(description="课程资料导入工具（第一天版本）")
    subcommands = parser.add_subparsers(dest="command", required=True)
    ingest = subcommands.add_parser("ingest", help="读取 TXT，按空白行分段并保存出处")
    ingest.add_argument("source", type=Path, help="输入 TXT 路径")
    ingest.add_argument("--encoding", default="utf-8-sig", help="默认 utf-8-sig")
    ingest.add_argument("--output", type=Path, help="可选的 JSON 输出路径")
    args = parser.parse_args()
    if args.output and args.output.suffix.lower() != ".json":
        parser.error("输出文件请使用 .json 后缀，以免覆盖课程原文。")
    try:
        document = read_txt(args.source, args.encoding)
        result = json.dumps(document.to_dict(), ensure_ascii=False, indent=2)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(result + "\n", encoding="utf-8")
    except (DocumentReadError, OSError) as exc:
        parser.exit(1, f"导入失败：{exc}\n")
    print(f"导入成功，共 {len(document.paragraphs)} 段。")
    print(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
