"""Token-aware colours and source columns, including systemd units inside Butane."""

import re
from dataclasses import dataclass

from pygments.lexers import BashLexer, IniLexer, YamlLexer
from pygments.token import Comment, Keyword, Literal, Name, Operator, Punctuation


@dataclass(frozen=True)
class Span:
    start: int
    end: int
    color: str


@dataclass(frozen=True)
class CodeLine:
    text: str
    spans: tuple[Span, ...]


def token_color(token, value):
    if token in Comment:
        return "#9FAFC5"
    if token in Name.Tag or token in Name.Attribute or token in Name.Builtin:
        return "#09BAC8"
    if token in Keyword or token in Literal.Number:
        return "#FFB84D"
    if token in Literal.Scalar.Plain:
        if value.lower() in {"true", "false", "null", "~"} or re.fullmatch(
            r"[-+]?(?:[0-9][0-9_]*(?:\.[0-9_]*)?(?:[eE][-+]?[0-9]+)?|0[xX][0-9a-fA-F_]+)",
            value,
        ):
            return "#FFB84D"
        return "#B5E4B0"
    if token in Literal.String or token in Literal.Scalar:
        return "#B5E4B0"
    if token in Operator:
        return "#F6B73C"
    if token in Punctuation:
        return "#C9CEDD"
    return "#FFFFFF"


def lex_lines(source, lexer):
    result = []
    spans = []
    parts = []
    column = 0
    for _, token, value in lexer.get_tokens_unprocessed(source):
        pieces = value.split("\n")
        for index, piece in enumerate(pieces):
            if piece:
                parts.append(piece)
                spans.append(Span(column, column + len(piece), token_color(token, piece)))
                column += len(piece)
            if index < len(pieces) - 1:
                result.append(CodeLine("".join(parts), tuple(spans)))
                parts, spans, column = [], [], 0
    result.append(CodeLine("".join(parts), tuple(spans)))
    return result


def highlighted_lines(source, language):
    """Keep every source column while lexing embedded unit and ExecStart syntax."""
    if language not in {"yaml", "bash"}:
        raise ValueError(f"Unsupported video code language: {language}")
    lexer = YamlLexer() if language == "yaml" else BashLexer()
    result = lex_lines(source, lexer)
    if language == "bash":
        return result
    block_indent = None
    for index, line in enumerate(result):
        indent = len(line.text) - len(line.text.lstrip(" "))
        if block_indent is not None:
            if line.text.strip() and indent <= block_indent:
                block_indent = None
            else:
                embedded = lex_lines(line.text, IniLexer())[0]
                command = re.match(r"\s*Exec(?:Start|Stop|Reload)(?:Pre|Post)?=(.*)", line.text)
                if command:
                    start = command.start(1)
                    prefix = lex_lines(line.text[:start], IniLexer())[0]
                    shell = lex_lines(command.group(1), BashLexer())[0]
                    embedded = CodeLine(
                        line.text,
                        prefix.spans
                        + tuple(Span(s.start + start, s.end + start, s.color) for s in shell.spans),
                    )
                result[index] = embedded
        if re.match(r"^\s*contents:\s*[|>][-+]?\s*$", line.text):
            block_indent = indent
    return result
