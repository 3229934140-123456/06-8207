from __future__ import annotations

import sys
import unicodedata
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional


class Align(Enum):
    LEFT = 'left'
    CENTER = 'center'
    RIGHT = 'right'


class VAlign(Enum):
    TOP = 'top'
    MIDDLE = 'middle'
    BOTTOM = 'bottom'


class BorderStyle(Enum):
    ASCII = 'ascii'
    NORMAL = 'normal'
    THICK = 'thick'
    DOUBLE = 'double'
    ROUND = 'round'


class Overflow(Enum):
    TRUNCATE = 'truncate'
    WRAP = 'wrap'


BORDERS = {
    BorderStyle.ASCII: {
        'h': '-', 'v': '|',
        'tl': '+', 'tr': '+', 'bl': '+', 'br': '+',
        'lt': '+', 'rt': '+', 'tt': '+', 'bt': '+',
        'c': '+',
    },
    BorderStyle.NORMAL: {
        'h': '─', 'v': '│',
        'tl': '┌', 'tr': '┐', 'bl': '└', 'br': '┘',
        'lt': '├', 'rt': '┤', 'tt': '┬', 'bt': '┴',
        'c': '┼',
    },
    BorderStyle.THICK: {
        'h': '━', 'v': '┃',
        'tl': '┏', 'tr': '┓', 'bl': '┗', 'br': '┛',
        'lt': '┣', 'rt': '┫', 'tt': '┳', 'bt': '┻',
        'c': '╋',
    },
    BorderStyle.DOUBLE: {
        'h': '═', 'v': '║',
        'tl': '╔', 'tr': '╗', 'bl': '╚', 'br': '╝',
        'lt': '╠', 'rt': '╣', 'tt': '╦', 'bt': '╩',
        'c': '╬',
    },
    BorderStyle.ROUND: {
        'h': '─', 'v': '│',
        'tl': '╭', 'tr': '╮', 'bl': '╰', 'br': '╯',
        'lt': '├', 'rt': '┤', 'tt': '┬', 'bt': '┴',
        'c': '┼',
    },
}


def get_char_width(ch: str) -> int:
    if unicodedata.east_asian_width(ch) in ('W', 'F'):
        return 2
    if unicodedata.category(ch) == 'Cf':
        return 0
    return 1


def get_text_width(text: str) -> int:
    return sum(get_char_width(ch) for ch in text)


def pad_text(text: str, width: int, align: Align = Align.LEFT, fillchar: str = ' ') -> str:
    text_width = get_text_width(text)
    if text_width >= width:
        return text
    pad = width - text_width
    if align == Align.LEFT:
        return text + fillchar * pad
    elif align == Align.RIGHT:
        return fillchar * pad + text
    else:
        left = pad // 2
        right = pad - left
        return fillchar * left + text + fillchar * right


def wrap_text(text: str, max_width: int, tabsize: int = 8) -> list[str]:
    if max_width <= 0:
        raise ValueError("max_width must be positive")
    text = text.expandtabs(tabsize)
    lines = text.split('\n')
    result = []
    for line in lines:
        if not line:
            result.append('')
            continue
        current = ''
        current_width = 0
        for ch in line:
            ch_width = get_char_width(ch)
            if current_width + ch_width > max_width:
                if current:
                    result.append(current)
                    current = ch
                    current_width = ch_width
                else:
                    result.append(' ' * max_width)
                    current = ''
                    current_width = 0
            else:
                current += ch
                current_width += ch_width
        if current:
            result.append(current)
    return result


def truncate_text(text: str, max_width: int, ellipsis: str = '…') -> str:
    if max_width <= 0:
        raise ValueError("max_width must be positive")
    if '\n' in text:
        text = text.replace('\n', ' ')
    text_width = get_text_width(text)
    if text_width <= max_width:
        return text
    ellipsis_width = get_text_width(ellipsis)
    if ellipsis_width >= max_width:
        return ellipsis[:max_width] if max_width >= 1 else ''
    target_width = max_width - ellipsis_width
    result = ''
    current_width = 0
    for ch in text:
        ch_width = get_char_width(ch)
        if current_width + ch_width > target_width:
            break
        result += ch
        current_width += ch_width
    return result + ellipsis


@dataclass
class Cell:
    content: Any
    align: Optional[Align] = None
    valign: Optional[VAlign] = None
    overflow: Optional[Overflow] = None
    max_width: Optional[int] = None
    col_span: int = 1
    row_span: int = 1

    def __post_init__(self):
        if self.col_span < 1:
            self.col_span = 1
        if self.row_span < 1:
            self.row_span = 1

    @property
    def text(self) -> str:
        return str(self.content) if self.content is not None else ''


@dataclass
class Column:
    header: Optional[str] = None
    align: Align = Align.LEFT
    valign: VAlign = VAlign.TOP
    overflow: Overflow = Overflow.WRAP
    max_width: Optional[int] = None
    min_width: int = 0


class TextTable:
    def __init__(
        self,
        columns: Optional[list] = None,
        border_style: BorderStyle = BorderStyle.NORMAL,
        header: bool = True,
        padding: int = 1,
        column_separator: bool = True,
        row_separator: bool = False,
        default_align: Align = Align.LEFT,
        default_valign: VAlign = VAlign.TOP,
        default_overflow: Overflow = Overflow.WRAP,
        default_max_width: Optional[int] = None,
    ):
        self._columns: list[Column] = []
        self._rows: list[list[Cell]] = []
        self.border_style = border_style
        self.header = header
        self.padding = padding
        self.column_separator = column_separator
        self.row_separator = row_separator
        self.default_align = default_align
        self.default_valign = default_valign
        self.default_overflow = default_overflow
        self.default_max_width = default_max_width
        if columns:
            for col in columns:
                if isinstance(col, Column):
                    self._columns.append(col)
                else:
                    self._columns.append(Column(header=str(col)))
        self._col_widths: Optional[list[int]] = None

    @property
    def columns(self) -> list[Column]:
        return self._columns

    @property
    def num_columns(self) -> int:
        return len(self._columns)

    def add_column(self, column) -> 'TextTable':
        if isinstance(column, Column):
            self._columns.append(column)
        else:
            self._columns.append(Column(header=str(column)))
        self._col_widths = None
        return self

    def add_row(self, row: list) -> 'TextTable':
        cells = []
        for item in row:
            if isinstance(item, Cell):
                cells.append(item)
            else:
                cells.append(Cell(content=item))
        self._rows.append(cells)
        self._col_widths = None
        return self

    def __call__(self, *args, **kwargs) -> str:
        return self.render(*args, **kwargs)

    def render(self, border_style: Optional[BorderStyle] = None, header: Optional[bool] = None) -> str:
        bs = border_style or self.border_style
        show_header = header if header is not None else self.header
        if not self._columns and not self._rows:
            return ''
        border = BORDERS.get(bs, BORDERS[BorderStyle.NORMAL])
        col_widths = self._compute_column_widths()
        lines = []
        lines.append(self._render_hline(col_widths, border, 'top'))
        if show_header and any(col.header is not None for col in self._columns):
            header_cells = [Cell(content=col.header if col.header is not None else '') for col in self._columns]
            lines.extend(self._render_row(header_cells, col_widths, border, is_header=True))
            lines.append(self._render_hline(col_widths, border, 'header'))
        for i, row in enumerate(self._rows):
            lines.extend(self._render_row(row, col_widths, border, is_header=False))
            if self.row_separator and i < len(self._rows) - 1:
                lines.append(self._render_hline(col_widths, border, 'middle'))
        lines.append(self._render_hline(col_widths, border, 'bottom'))
        return '\n'.join(lines)

    def _compute_column_widths(self) -> list[int]:
        if self._col_widths is not None:
            return self._col_widths
        if not self._columns:
            max_cols = max((len(row) for row in self._rows), default=0)
            self._columns = [Column() for _ in range(max_cols)]
        num_cols = len(self._columns)
        widths = [0] * num_cols
        for i, col in enumerate(self._columns):
            if col.header is not None:
                widths[i] = max(widths[i], get_text_width(str(col.header)))
            if col.min_width:
                widths[i] = max(widths[i], col.min_width)
        for row in self._rows:
            offset = 0
            while offset < len(row):
                cell = row[offset]
                start_col = offset
                end_col = min(offset + cell.col_span - 1, num_cols - 1)
                effective_span = end_col - start_col + 1
                if effective_span == 1:
                    cell_max = self._get_cell_max_width(cell, start_col)
                    lines = self._get_cell_lines(cell, cell_max, start_col)
                    for line in lines:
                        line_width = get_text_width(line)
                        if line_width > widths[start_col]:
                            widths[start_col] = line_width
                else:
                    effective_width = sum(widths[start_col:end_col + 1]) + (effective_span - 1) * (1 + 2 * self.padding)
                    cell_max = self._get_cell_max_width(cell, start_col)
                    lines = self._get_cell_lines(cell, cell_max, start_col)
                    max_line_width = max((get_text_width(line) for line in lines), default=0)
                    needed = max_line_width
                    if needed > effective_width:
                        extra = needed - effective_width
                        per_col = extra // effective_span
                        remainder = extra % effective_span
                        for j in range(effective_span):
                            widths[start_col + j] += per_col
                            if j < remainder:
                                widths[start_col + j] += 1
                offset += cell.col_span
        for i, col in enumerate(self._columns):
            if col.max_width is not None and widths[i] > col.max_width:
                widths[i] = col.max_width
        self._col_widths = widths
        return widths

    def _get_cell_max_width(self, cell: Cell, col_idx: int) -> Optional[int]:
        if cell.max_width is not None:
            return cell.max_width
        if col_idx < len(self._columns) and self._columns[col_idx].max_width is not None:
            return self._columns[col_idx].max_width
        return self.default_max_width

    def _get_cell_overflow(self, cell: Cell, col_idx: int) -> Overflow:
        if cell.overflow is not None:
            return cell.overflow
        if col_idx < len(self._columns):
            return self._columns[col_idx].overflow
        return self.default_overflow

    def _get_cell_align(self, cell: Cell, col_idx: int) -> Align:
        if cell.align is not None:
            return cell.align
        if col_idx < len(self._columns):
            return self._columns[col_idx].align
        return self.default_align

    def _get_cell_valign(self, cell: Cell, col_idx: int) -> VAlign:
        if cell.valign is not None:
            return cell.valign
        if col_idx < len(self._columns):
            return self._columns[col_idx].valign
        return self.default_valign

    def _get_cell_lines(self, cell: Cell, max_width: Optional[int], col_idx: int = 0) -> list[str]:
        text = cell.text
        overflow = self._get_cell_overflow(cell, col_idx)
        if max_width is None:
            lines = text.split('\n')
            if overflow == Overflow.TRUNCATE:
                return [lines[0]] if lines else ['']
            return lines
        if overflow == Overflow.TRUNCATE:
            return [truncate_text(text, max_width)]
        else:
            return wrap_text(text, max_width)

    def _render_hline(self, widths: list[int], border: dict, position: str) -> str:
        parts = []
        if position == 'top':
            left = border['tl']
            mid = border['tt']
            right = border['tr']
        elif position == 'bottom':
            left = border['bl']
            mid = border['bt']
            right = border['br']
        elif position == 'header':
            left = border['lt']
            mid = border['c']
            right = border['rt']
        else:
            left = border['lt']
            mid = border['c']
            right = border['rt']
        for i, w in enumerate(widths):
            parts.append(border['h'] * (w + 2 * self.padding))
        if self.column_separator:
            return left + mid.join(parts) + right
        else:
            return left + ''.join(parts) + right

    def _render_row(
        self,
        row: list[Cell],
        col_widths: list[int],
        border: dict,
        is_header: bool = False,
    ) -> list[str]:
        num_cols = len(col_widths)
        cell_lines_map: dict = {}
        cell_height_map: dict = {}
        cell_align_map: dict = {}
        cell_valign_map: dict = {}
        cell_span_map: dict = {}
        offset = 0
        while offset < len(row):
            cell = row[offset]
            start_col = offset
            end_col = min(offset + cell.col_span - 1, num_cols - 1)
            effective_span = end_col - start_col + 1
            if effective_span == 1:
                total_width = col_widths[start_col]
            else:
                total_width = sum(col_widths[start_col:end_col + 1]) + (effective_span - 1) * (1 + 2 * self.padding)
            cell_max = self._get_cell_max_width(cell, start_col)
            if effective_span > 1 and cell_max is None:
                cell_max = total_width
            lines = self._get_cell_lines(cell, cell_max, start_col)
            if is_header:
                align = Align.CENTER
            else:
                align = self._get_cell_align(cell, start_col)
            valign = self._get_cell_valign(cell, start_col)
            for c in range(start_col, end_col + 1):
                cell_lines_map[c] = lines
                cell_height_map[c] = len(lines)
                cell_align_map[c] = align
                cell_valign_map[c] = valign
                cell_span_map[c] = (start_col, end_col)
            offset += cell.col_span
        for c in range(offset, num_cols):
            cell_lines_map[c] = ['']
            cell_height_map[c] = 1
            if is_header:
                cell_align_map[c] = Align.CENTER
            else:
                cell_align_map[c] = self.default_align
            cell_valign_map[c] = self.default_valign
            cell_span_map[c] = (c, c)
        max_height = max(cell_height_map.values(), default=1)
        result_lines = []
        for line_idx in range(max_height):
            parts = []
            c = 0
            while c < num_cols:
                start_col, end_col = cell_span_map[c]
                if start_col != c:
                    c += 1
                    continue
                lines = cell_lines_map.get(c, [''])
                valign = cell_valign_map.get(c, VAlign.TOP)
                align = cell_align_map.get(c, Align.LEFT)
                num_lines = len(lines)
                if valign == VAlign.TOP:
                    line_content_idx = line_idx
                elif valign == VAlign.BOTTOM:
                    line_content_idx = line_idx - (max_height - num_lines)
                else:
                    line_content_idx = line_idx - (max_height - num_lines) // 2
                if 0 <= line_content_idx < num_lines:
                    line_content = lines[line_content_idx]
                else:
                    line_content = ''
                effective_span = end_col - start_col + 1
                if effective_span == 1:
                    total_width = col_widths[start_col]
                else:
                    total_width = sum(col_widths[start_col:end_col + 1]) + (effective_span - 1) * (1 + 2 * self.padding)
                padded = pad_text(line_content, total_width, align)
                padded = ' ' * self.padding + padded + ' ' * self.padding
                parts.append(padded)
                c = end_col + 1
            v = border['v'] if self.column_separator else ''
            result_lines.append(border['v'] + v.join(parts) + border['v'])
        return result_lines
