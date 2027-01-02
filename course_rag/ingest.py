"""第一步只负责读取和定位原文，暂时不做检索或模型问答。"""

from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path


class DocumentReadError(ValueError):
    """可以展示给用户的文档读取错误。"""


@dataclass(frozen=True)
class Paragraph:
    paragraph_no: int
    text: str
    start_char: int
    end_char: int


@dataclass(frozen=True)
class TextDocument:
    source_name: str
    source_sha256: str
    encoding: str
    paragraphs: tuple[Paragraph, ...]

    def to_dict(self) -> dict:
        return {"schema_version": 1, **asdict(self)}


def split_paragraphs(text: str) -> tuple[Paragraph, ...]:
    """以空白行分段，保留解码后正文中的起止字符位置。

    start_char 包含在区间内，end_char 不包含在区间内。
    所以 text[start_char:end_char] 必须等于该段正文。
    """
    result: list[Paragraph] = []
    lines: list[str] = []
    offset = 0
    block_start = 0

    def flush() -> None:
        if not lines:
            return
        raw = "".join(lines)
        body = raw.strip()
        if body:
            leading = len(raw) - len(raw.lstrip())
            start = block_start + leading
            result.append(Paragraph(len(result) + 1, body, start, start + len(body)))
        lines.clear()

    for line in text.splitlines(keepends=True):
        if line.strip():
            if not lines:
                block_start = offset
            lines.append(line)
        else:
            flush()
        offset += len(line)
    flush()
    return tuple(result)


def read_txt(path: Path, encoding: str = "utf-8-sig") -> TextDocument:
    """UTF-8 默认兼容文件开头的 BOM。其他编码由调用者显式指定。"""
    if path.suffix.lower() != ".txt":
        raise DocumentReadError("第一版仅支持 .txt，请选择 TXT 课程资料。")
    try:
        content = path.read_bytes()
    except OSError as exc:
        raise DocumentReadError(f"无法读取文件 {path.name}，请检查路径和访问权限。") from exc
    try:
        text = content.decode(encoding)
    except (UnicodeDecodeError, LookupError) as exc:
        raise DocumentReadError(
            "无法按指定编码解码，请确认文件编码。旧中文文件可尝试 --encoding gb18030。"
        ) from exc
    paragraphs = split_paragraphs(text)
    if not paragraphs:
        raise DocumentReadError("文件为空或仅含空白，没有可导入的正文。")
    return TextDocument(path.name, sha256(content).hexdigest(), encoding, paragraphs)
