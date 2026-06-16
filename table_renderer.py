from __future__ import annotations

import datetime as _dt
import os
import re
import struct
import sys
import unicodedata
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional


ANSI_RE = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')


def strip_ansi(text: str) -> str:
    return ANSI_RE.sub('', text)


def get_terminal_width(default: int = 80) -> int:
    try:
        if sys.platform == 'win32':
            h = os.environ.get('ANSICON')
            if h:
                return int(h.split('x')[0])
            csbi = struct.pack('hhhhH', 0, 0, 0, 0, 0)
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            res = kernel32.GetConsoleScreenBufferInfo(handle, ctypes.byref(ctypes.c_buffer(csbi)))
            if res:
                data = ctypes.c_buffer(csbi).raw
                return struct.unpack('hhhhHhhhhhh', data)[7] - struct.unpack('hhhhHhhhhhh', data)[5] + 1
        else:
            import fcntl
            import termios
            buf = fcntl.ioctl(0, termios.TIOCGWINSZ, struct.pack('HHHH', 0, 0, 0, 0))
            return struct.unpack('HHHH', buf)[1]
    except Exception:
        pass
    cols = os.environ.get('COLUMNS')
    if cols and cols.isdigit():
        return int(cols)
    return default


def get_terminal_height(default: int = 24) -> int:
    try:
        if sys.platform == 'win32':
            csbi = struct.pack('hhhhH', 0, 0, 0, 0, 0)
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            res = kernel32.GetConsoleScreenBufferInfo(handle, ctypes.byref(ctypes.c_buffer(csbi)))
            if res:
                data = ctypes.c_buffer(csbi).raw
                vals = struct.unpack('hhhhHhhhhhh', data)
                return vals[6] - vals[4] + 1
        else:
            import fcntl
            import termios
            buf = fcntl.ioctl(0, termios.TIOCGWINSZ, struct.pack('HHHH', 0, 0, 0, 0))
            return struct.unpack('HHHH', buf)[0]
    except Exception:
        pass
    rows = os.environ.get('LINES')
    if rows and rows.isdigit():
        return int(rows)
    return default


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
    NONE = 'none'


class Overflow(Enum):
    TRUNCATE = 'truncate'
    WRAP = 'wrap'


class RowType(Enum):
    DATA = 'data'
    HEADER = 'header'
    SUMMARY = 'summary'
    GROUP = 'group'


class ColumnFormat(Enum):
    TEXT = 'text'
    INTEGER = 'integer'
    FLOAT = 'float'
    CURRENCY = 'currency'
    PERCENTAGE = 'percentage'
    DATE = 'date'
    DATETIME = 'datetime'
    CUSTOM = 'custom'


class Aggregator(Enum):
    SUM = 'sum'
    AVG = 'avg'
    COUNT = 'count'
    MIN = 'min'
    MAX = 'max'
    FIRST = 'first'
    LAST = 'last'


BORDERS = {
    BorderStyle.ASCII: {'h': '-', 'v': '|', 'tl': '+', 'tr': '+', 'bl': '+', 'br': '+', 'lt': '+', 'rt': '+', 'tt': '+', 'bt': '+', 'c': '+'},
    BorderStyle.NORMAL: {'h': '\u2500', 'v': '\u2502', 'tl': '\u250c', 'tr': '\u2510', 'bl': '\u2514', 'br': '\u2518', 'lt': '\u251c', 'rt': '\u2524', 'tt': '\u252c', 'bt': '\u2534', 'c': '\u253c'},
    BorderStyle.THICK: {'h': '\u2501', 'v': '\u2503', 'tl': '\u250f', 'tr': '\u2513', 'bl': '\u2517', 'br': '\u251b', 'lt': '\u2523', 'rt': '\u252b', 'tt': '\u2533', 'bt': '\u253b', 'c': '\u254b'},
    BorderStyle.DOUBLE: {'h': '\u2550', 'v': '\u2551', 'tl': '\u2554', 'tr': '\u2557', 'bl': '\u255a', 'br': '\u255d', 'lt': '\u2560', 'rt': '\u2563', 'tt': '\u2566', 'bt': '\u2569', 'c': '\u256c'},
    BorderStyle.ROUND: {'h': '\u2500', 'v': '\u2502', 'tl': '\u256d', 'tr': '\u256e', 'bl': '\u2570', 'br': '\u256f', 'lt': '\u251c', 'rt': '\u2524', 'tt': '\u252c', 'bt': '\u2534', 'c': '\u253c'},
    BorderStyle.NONE: {'h': ' ', 'v': ' ', 'tl': ' ', 'tr': ' ', 'bl': ' ', 'br': ' ', 'lt': ' ', 'rt': ' ', 'tt': ' ', 'bt': ' ', 'c': ' '},
}


def get_char_width(ch: str) -> int:
    if unicodedata.east_asian_width(ch) in ('W', 'F'):
        return 2
    if unicodedata.category(ch) == 'Cf':
        return 0
    return 1


def get_text_width(text: str) -> int:
    clean = strip_ansi(text)
    return sum(get_char_width(ch) for ch in clean)


def _extract_last_colors(text: str) -> list[str]:
    colors = []
    i = 0
    while i < len(text):
        if text[i] == '\x1b':
            j = i + 1
            while j < len(text) and text[j] not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz':
                j += 1
            if j < len(text):
                seq = text[i:j+1]
                colors.append(seq)
                i = j + 1
            else:
                i += 1
        else:
            colors = []
            i += 1
    return colors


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


def _pad_cell_content(content: str, width: int, align: Align) -> str:
    clean = strip_ansi(content)
    cw = get_text_width(clean)
    if cw >= width:
        return content
    pad = width - cw
    if pad <= 0:
        return content
    active_colors = _extract_last_colors(content)
    color_prefix = ''.join(s for s in active_colors if s != '\x1b[0m')
    if not color_prefix:
        return pad_text(content, width, align)
    reset = '\x1b[0m'
    if align == Align.LEFT:
        return content + reset + ' ' * pad
    elif align == Align.RIGHT:
        return ' ' * pad + color_prefix + clean + reset
    else:
        lp = pad // 2
        rp = pad - lp
        return ' ' * lp + color_prefix + clean + reset + ' ' * rp


def wrap_text(text: str, max_width: int, tabsize: int = 8) -> list[str]:
    if max_width <= 0:
        raise ValueError("max_width must be positive")
    text = text.expandtabs(tabsize)
    lines = text.split('\n')
    result = []

    if max_width < 2:
        ellipsis = '\u2026'
        ellipsis_w = get_text_width(ellipsis)
        placeholder = ellipsis if max_width >= ellipsis_w else '.' * max_width
        for line in lines:
            if get_text_width(strip_ansi(line)) <= max_width:
                result.append(line)
            else:
                result.append(placeholder)
        return result

    for line in lines:
        if not line:
            result.append('')
            continue
        segs = []
        cur = ''
        cur_w = 0
        i = 0
        n = len(line)
        while i < n:
            if line[i] == '\x1b':
                j = i + 1
                while j < n and line[j] not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz':
                    j += 1
                if j < n:
                    cur += line[i:j+1]
                    i = j + 1
                else:
                    i += 1
                continue
            ch = line[i]
            cw = get_char_width(ch)
            if cur_w + cw > max_width:
                if cur and get_text_width(strip_ansi(cur)) > 0:
                    segs.append(cur + '\x1b[0m')
                    cur = ''
                    cur_w = 0
                    continue
                else:
                    segs.append('\u2026' if max_width >= 1 else '')
                    cur = ''
                    cur_w = 0
                    i += 1
                    continue
            cur += ch
            cur_w += cw
            i += 1
        if cur and get_text_width(strip_ansi(cur)) > 0:
            segs.append(cur + '\x1b[0m')
        result.extend(segs if segs else [''])
    return result


def truncate_text(text: str, max_width: int, ellipsis: str = '\u2026') -> str:
    if max_width <= 0:
        raise ValueError("max_width must be positive")
    if '\n' in text:
        text = text.replace('\n', ' ')
    clean = strip_ansi(text)
    tw = get_text_width(clean)
    if tw <= max_width:
        return text
    ew = get_text_width(ellipsis)
    if max_width < ew:
        return ellipsis[:max_width] if max_width >= 1 else ''
    if max_width == ew:
        return ellipsis
    target = max_width - ew
    result = ''
    cw = 0
    i = 0
    n = len(text)
    while i < n:
        if text[i] == '\x1b':
            j = i + 1
            while j < n and text[j] not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz':
                j += 1
            if j < n:
                result += text[i:j+1]
                i = j + 1
            else:
                i += 1
            continue
        ch = text[i]
        chw = get_char_width(ch)
        if cw + chw > target:
            break
        result += ch
        cw += chw
        i += 1
    result += '\x1b[0m' + ellipsis
    return result


def _format_integer(v: Any) -> str:
    if isinstance(v, bool):
        return str(int(v))
    if isinstance(v, int):
        return f"{v:,d}"
    if isinstance(v, float):
        if v.is_integer():
            return f"{int(v):,d}"
        return f"{v:,.0f}"
    try:
        return f"{int(float(v)):,d}"
    except (ValueError, TypeError):
        return str(v)


def _format_float(v: Any, decimals: int = 2) -> str:
    try:
        return f"{float(v):,.{decimals}f}"
    except (ValueError, TypeError):
        return str(v)


def _format_currency(v: Any, symbol: str = '\u00a5', decimals: int = 2) -> str:
    try:
        return f"{symbol}{float(v):,.{decimals}f}"
    except (ValueError, TypeError):
        return str(v)


def _format_percentage(v: Any, decimals: int = 2) -> str:
    try:
        return f"{float(v) * 100:,.{decimals}f}%"
    except (ValueError, TypeError):
        return str(v)


def _format_date(v: Any, fmt: str = '%Y-%m-%d') -> str:
    if isinstance(v, (_dt.date, _dt.datetime)):
        return v.strftime(fmt)
    try:
        s = str(v).strip()
        for f in ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d', '%d-%m-%Y', '%m/%d/%Y']:
            try:
                return _dt.datetime.strptime(s, f).strftime(fmt)
            except ValueError:
                continue
        return s
    except Exception:
        return str(v)


def _format_datetime(v: Any, fmt: str = '%Y-%m-%d %H:%M:%S') -> str:
    if isinstance(v, _dt.datetime):
        return v.strftime(fmt)
    if isinstance(v, _dt.date):
        return _dt.datetime(v.year, v.month, v.day).strftime(fmt)
    try:
        s = str(v).strip()
        for f in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%dT%H:%M:%S', '%Y/%m/%d %H:%M:%S']:
            try:
                return _dt.datetime.strptime(s, f).strftime(fmt)
            except ValueError:
                continue
        for f in ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d']:
            try:
                return _dt.datetime.strptime(s, f).strftime(fmt)
            except ValueError:
                continue
        return s
    except Exception:
        return str(v)


def _aggregate(values: list, agg: Aggregator) -> Any:
    vals = [v for v in values if v is not None and v != '']
    if not vals:
        return None
    if agg == Aggregator.COUNT:
        return len(vals)
    if agg == Aggregator.FIRST:
        return vals[0]
    if agg == Aggregator.LAST:
        return vals[-1]
    try:
        nums = [float(v) if not isinstance(v, (int, float, bool)) else (int(v) if isinstance(v, bool) else v) for v in vals]
        if agg == Aggregator.SUM:
            s = sum(nums)
            return int(s) if all(isinstance(v, int) or (isinstance(v, float) and v.is_integer()) for v in vals) else s
        if agg == Aggregator.AVG:
            return sum(nums) / len(nums)
        if agg == Aggregator.MIN:
            return min(nums)
        if agg == Aggregator.MAX:
            return max(nums)
    except (ValueError, TypeError):
        pass
    if agg == Aggregator.MIN:
        return min(vals, key=str)
    if agg == Aggregator.MAX:
        return max(vals, key=str)
    return None


@dataclass
class Cell:
    content: Any
    align: Optional[Align] = None
    valign: Optional[VAlign] = None
    overflow: Optional[Overflow] = None
    max_width: Optional[int] = None
    col_span: int = 1
    row_span: int = 1
    style: Optional[str] = None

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
    weight: int = 1
    style: Optional[str] = None
    format: Optional[ColumnFormat] = None
    null_placeholder: str = '-'
    decimals: int = 2
    currency_symbol: str = '\u00a5'
    date_format: str = '%Y-%m-%d'
    datetime_format: str = '%Y-%m-%d %H:%M:%S'
    custom_formatter: Optional[Callable[[Any], str]] = None
    aggregate: Optional[Aggregator] = None

    def auto_align(self):
        if self.format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE):
            self.align = Align.RIGHT
        return self


@dataclass
class Theme:
    header_style: Optional[str] = None
    summary_style: Optional[str] = None
    group_style: Optional[str] = None
    border_style: Optional[str] = None


BUILTIN_THEMES = {
    'default': Theme(),
    'dark': Theme(header_style='\x1b[1;36m', summary_style='\x1b[1;33m', group_style='\x1b[1;34m', border_style='\x1b[2;37m'),
    'light': Theme(header_style='\x1b[1;4m', summary_style='\x1b[1m', group_style='\x1b[4m'),
    'colorful': Theme(header_style='\x1b[1;37;44m', summary_style='\x1b[1;33;41m', group_style='\x1b[1;36;40m', border_style='\x1b[90m'),
}


@dataclass
class RowLayout:
    row_type: str
    height: int
    has_wrap: bool
    has_truncate: bool


@dataclass
class LayoutPreview:
    column_widths: list[int]
    row_layouts: list[RowLayout]
    total_width: int
    total_height: int
    has_wrap: bool
    has_truncate: bool

    @property
    def fits_terminal(self) -> bool:
        return self.total_width <= get_terminal_width()

    def fits_width(self, max_width: int) -> bool:
        return self.total_width <= max_width

    def fits_height(self, max_height: int) -> bool:
        return self.total_height <= max_height

    def page_count(self, page_height: int, show_page_number: bool = True) -> int:
        return len(self._simulate_pages(page_height, show_page_number))

    def _simulate_pages(self, page_height: int, show_page_number: bool) -> list[int]:
        num_header = sum(1 for r in self.row_layouts if r.row_type == 'header')
        header_rows = self.row_layouts[:num_header]
        data_rows = self.row_layouts[num_header:]
        header_lines = 1
        for i, rl in enumerate(header_rows):
            header_lines += rl.height
            if i < len(header_rows) - 1:
                header_lines += 1
        pn_lines = 1 if show_page_number else 0
        bottom_border = 1
        overhead = header_lines + bottom_border + pn_lines
        available = page_height - overhead
        if available < 1:
            available = 1

        sim_groups: list[list[RowLayout]] = []
        cur: list[RowLayout] = []
        for item in data_rows:
            if item.row_type == 'group':
                if cur:
                    sim_groups.append(cur)
                cur = [item]
            else:
                cur.append(item)
        if cur:
            sim_groups.append(cur)

        def _block_lines(items: list[RowLayout]) -> int:
            total = 0
            for j in range(len(items)):
                rl = items[j]
                total += rl.height
                if j < len(items) - 1:
                    next_rt = items[j + 1].row_type
                    if rl.row_type in ('group', 'summary'):
                        total += 1
            return total

        chunks_content = []
        cur_chunk_lines = 0
        cur_chunk: list[RowLayout] = []
        for grp_items in sim_groups:
            blk = _block_lines(grp_items)
            last_rt = grp_items[-1].row_type if grp_items else ''
            end_sep = 1 if last_rt in ('group', 'summary') else 0
            if cur_chunk_lines + blk + end_sep <= available:
                cur_chunk.extend(grp_items)
                cur_chunk_lines += blk + end_sep
            else:
                if cur_chunk:
                    chunks_content.append(cur_chunk_lines)
                    cur_chunk = []
                    cur_chunk_lines = 0
                if blk <= available:
                    cur_chunk.extend(grp_items)
                    cur_chunk_lines = blk + end_sep
                else:
                    tmp_lines = 0
                    for it in grp_items:
                        sep = 1 if (it.row_type in ('group', 'summary') or it != grp_items[-1]) else 0
                        need = it.height + sep
                        if tmp_lines and tmp_lines + need > available:
                            chunks_content.append(tmp_lines)
                            tmp_lines = 0
                        if it != grp_items[-1] and sep:
                            tmp_lines += it.height + 1
                        else:
                            tmp_lines += it.height + (sep if it != grp_items[-1] else 0)
                    if tmp_lines:
                        if cur_chunk and cur_chunk_lines + tmp_lines <= available:
                            cur_chunk_lines += tmp_lines
                        else:
                            if cur_chunk:
                                chunks_content.append(cur_chunk_lines)
                            cur_chunk_lines = tmp_lines
                            cur_chunk = grp_items

        if cur_chunk_lines:
            chunks_content.append(cur_chunk_lines)
        if not chunks_content:
            chunks_content.append(0)
        return chunks_content

    def page_heights(self, page_height: int, show_page_number: bool = True) -> list[int]:
        sim = self._simulate_pages(page_height, show_page_number)
        num_header = sum(1 for r in self.row_layouts if r.row_type == 'header')
        header_rows = self.row_layouts[:num_header]
        hl = 1 + sum(r.height for r in header_rows) + max(0, len(header_rows) - 1)
        pn = 1 if show_page_number else 0
        return [hl + content + 1 + pn for content in sim]


def apply_column_format(col: Column, value: Any) -> str:
    if value is None or value == '' or (isinstance(value, float) and value != value):
        return col.null_placeholder
    fmt = col.format
    if fmt is None:
        return str(value) if value is not None else ''
    if fmt == ColumnFormat.TEXT:
        return str(value) if value is not None else ''
    if fmt == ColumnFormat.INTEGER:
        return _format_integer(value)
    if fmt == ColumnFormat.FLOAT:
        return _format_float(value, decimals=col.decimals)
    if fmt == ColumnFormat.CURRENCY:
        return _format_currency(value, symbol=col.currency_symbol, decimals=col.decimals)
    if fmt == ColumnFormat.PERCENTAGE:
        return _format_percentage(value, decimals=col.decimals)
    if fmt == ColumnFormat.DATE:
        return _format_date(value, fmt=col.date_format)
    if fmt == ColumnFormat.DATETIME:
        return _format_datetime(value, fmt=col.datetime_format)
    if fmt == ColumnFormat.CUSTOM and col.custom_formatter:
        try:
            return col.custom_formatter(value)
        except Exception:
            return str(value)
    return str(value) if value is not None else ''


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
        max_table_width: Optional[int] = None,
        auto_terminal_width: bool = False,
        theme: Optional[str | Theme] = None,
        plain: bool = False,
        auto_format_align: bool = True,
    ):
        self._columns: list[Column] = []
        self._rows: list[tuple[RowType, list[Cell]]] = []
        self.border_style = border_style
        self.header = header
        self.padding = padding
        self.column_separator = column_separator
        self.row_separator = row_separator
        self.default_align = default_align
        self.default_valign = default_valign
        self.default_overflow = default_overflow
        self.default_max_width = default_max_width
        self.auto_terminal_width = auto_terminal_width
        self.plain = plain
        self.auto_format_align = auto_format_align
        if theme is None:
            self.theme = Theme()
        elif isinstance(theme, str):
            self.theme = BUILTIN_THEMES.get(theme, Theme())
        else:
            self.theme = theme
        if auto_terminal_width and max_table_width is None:
            self.max_table_width = get_terminal_width()
        else:
            self.max_table_width = max_table_width
        if columns:
            for col in columns:
                if isinstance(col, Column):
                    if self.auto_format_align:
                        col = col.auto_align()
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
            if self.auto_format_align:
                column = column.auto_align()
            self._columns.append(column)
        else:
            self._columns.append(Column(header=str(column)))
        self._col_widths = None
        return self

    def add_row(self, row: list, row_type: RowType = RowType.DATA) -> 'TextTable':
        cells = []
        for idx, item in enumerate(row):
            if isinstance(item, Cell):
                if item.content is None or item.content == '' and idx < len(self._columns):
                    item.content = self._columns[idx].null_placeholder
                cells.append(item)
            else:
                formatted = apply_column_format(self._columns[idx], item) if idx < len(self._columns) else (str(item) if item is not None else '')
                style = None
                align = None
                if idx < len(self._columns) and self._columns[idx].format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE):
                    align = Align.RIGHT
                cells.append(Cell(content=formatted, align=align))
        self._rows.append((row_type, cells))
        self._col_widths = None
        return self

    def add_summary_row(self, row: list) -> 'TextTable':
        return self.add_row(row, RowType.SUMMARY)

    def add_group_row(self, row: list) -> 'TextTable':
        return self.add_row(row, RowType.GROUP)

    def build_from_rows(
        self,
        data_rows: list[list[Any]],
        group_by_column: Optional[int | str] = None,
        show_group_subtotal: bool = True,
        show_grand_total: bool = True,
        group_title_format: str = '{label}: 共 {count} 条',
        subtotal_label: str = '小计',
        grand_total_label: str = '总计',
    ) -> 'TextTable':
        if not self._columns:
            ncols = max(len(r) for r in data_rows) if data_rows else 0
            self._columns = [Column() for _ in range(ncols)]
        num_cols = len(self._columns)

        group_col_idx = None
        if group_by_column is not None:
            if isinstance(group_by_column, int):
                group_col_idx = group_by_column
            elif isinstance(group_by_column, str):
                for i, c in enumerate(self._columns):
                    if c.header == group_by_column:
                        group_col_idx = i
                        break
                if group_col_idx is None:
                    group_col_idx = 0

        if group_col_idx is None:
            for row in data_rows:
                self.add_row(row)
            if show_grand_total:
                self._add_aggregate_row(data_rows, grand_total_label)
            return self

        groups: list[tuple[Any, list[list[Any]]]] = []
        current_label = object()
        current_group: list[list[Any]] = []
        for row in data_rows:
            label = row[group_col_idx] if group_col_idx < len(row) else None
            if label != current_label:
                if current_group:
                    groups.append((current_label, current_group))
                current_label = label
                current_group = [row]
            else:
                current_group.append(row)
        if current_group:
            groups.append((current_label, current_group))

        all_rows_for_total = []
        for idx, (label, grp_rows) in enumerate(groups):
            title = group_title_format.format(label=str(label if label is not None else '未知'), count=len(grp_rows))
            group_cells = [Cell(content=title, col_span=num_cols, align=Align.LEFT)]
            self._rows.append((RowType.GROUP, group_cells))

            for row in grp_rows:
                formatted = []
                for i, v in enumerate(row):
                    formatted.append(apply_column_format(self._columns[i], v) if i < num_cols else str(v))
                cells = []
                for i, fv in enumerate(formatted):
                    a = None
                    if i < len(self._columns) and self._columns[i].format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE):
                        a = Align.RIGHT
                    cells.append(Cell(content=fv, align=a))
                self._rows.append((RowType.DATA, cells))
                all_rows_for_total.append(row)

            if show_group_subtotal:
                sub_total_row = [subtotal_label] + [''] * (num_cols - 1)
                for i in range(1, num_cols):
                    if i < len(self._columns) and self._columns[i].aggregate is not None:
                        col_vals = [r[i] for r in grp_rows if i < len(r)]
                        agg = _aggregate(col_vals, self._columns[i].aggregate)
                        if agg is not None:
                            sub_total_row[i] = apply_column_format(self._columns[i], agg)
                        else:
                            sub_total_row[i] = ''
                formatted_st = []
                for i, v in enumerate(sub_total_row):
                    formatted_st.append(apply_column_format(self._columns[i], v) if i < num_cols and not isinstance(v, str) else (str(v) if v is not None else ''))
                cells_st = []
                for i, fv in enumerate(formatted_st):
                    a = Align.RIGHT if (i < len(self._columns) and self._columns[i].format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE)) else Align.LEFT
                    cells_st.append(Cell(content=fv, align=a))
                self._rows.append((RowType.SUMMARY, cells_st))

        if show_grand_total:
            grand_total_row = [grand_total_label] + [''] * (num_cols - 1)
            for i in range(1, num_cols):
                if i < len(self._columns) and self._columns[i].aggregate is not None:
                    col_vals = [r[i] for r in all_rows_for_total if i < len(r)]
                    agg = _aggregate(col_vals, self._columns[i].aggregate)
                    if agg is not None:
                        grand_total_row[i] = apply_column_format(self._columns[i], agg)
            formatted_gt = []
            for i, v in enumerate(grand_total_row):
                formatted_gt.append(apply_column_format(self._columns[i], v) if i < num_cols and not isinstance(v, str) else (str(v) if v is not None else ''))
            cells_gt = []
            for i, fv in enumerate(formatted_gt):
                a = Align.RIGHT if (i < len(self._columns) and self._columns[i].format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE)) else Align.LEFT
                cells_gt.append(Cell(content=fv, align=a))
            self._rows.append((RowType.SUMMARY, cells_gt))

        self._col_widths = None
        return self

    def _add_aggregate_row(self, data_rows: list[list[Any]], label: str):
        num_cols = len(self._columns)
        total_row = [label] + [''] * (num_cols - 1)
        for i in range(1, num_cols):
            if i < len(self._columns) and self._columns[i].aggregate is not None:
                col_vals = [r[i] for r in data_rows if i < len(r)]
                agg = _aggregate(col_vals, self._columns[i].aggregate)
                if agg is not None:
                    total_row[i] = agg
        formatted = []
        for i, v in enumerate(total_row):
            formatted.append(apply_column_format(self._columns[i], v) if i < num_cols else (str(v) if v is not None else ''))
        cells = []
        for i, fv in enumerate(formatted):
            a = Align.RIGHT if (i < len(self._columns) and self._columns[i].format in (ColumnFormat.INTEGER, ColumnFormat.FLOAT, ColumnFormat.CURRENCY, ColumnFormat.PERCENTAGE)) else Align.LEFT
            cells.append(Cell(content=fv, align=a))
        self._rows.append((RowType.SUMMARY, cells))
        self._col_widths = None

    def __call__(self, *args, **kwargs) -> str:
        return self.render(*args, **kwargs)

    def render_plain(self) -> str:
        old = self.plain
        self.plain = True
        result = self.render()
        self.plain = old
        return result

    def compute_layout(self, show_page_number: bool = True, page_height: Optional[int] = None) -> LayoutPreview:
        col_widths = self._compute_column_widths()
        nc = len(col_widths)
        bnp = 2 + (nc - 1) * (1 if self.column_separator else 0) + nc * 2 * self.padding
        total_width = sum(col_widths) + bnp

        all_rows = self._build_all_rows(self.header)
        row_layouts: list[RowLayout] = []
        total_height = 0
        has_wrap = False
        has_truncate = False

        total_height += 1
        for idx in range(len(all_rows)):
            rt_name, row = all_rows[idx]
            rh, hw, ht = self._compute_row_metrics(row, col_widths, rt_name == 'header')
            row_layouts.append(RowLayout(row_type=rt_name, height=rh, has_wrap=hw, has_truncate=ht))
            if hw:
                has_wrap = True
            if ht:
                has_truncate = True
            total_height += rh
            needs_sep = False
            if idx < len(all_rows) - 1:
                next_rt = all_rows[idx + 1][0]
                if rt_name == 'header':
                    needs_sep = True
                elif rt_name in ('group', 'summary'):
                    needs_sep = True
                elif self.row_separator:
                    needs_sep = True
            if needs_sep:
                total_height += 1
        total_height += 1

        self._col_widths = col_widths
        return LayoutPreview(
            column_widths=col_widths,
            row_layouts=row_layouts,
            total_width=total_width,
            total_height=total_height,
            has_wrap=has_wrap,
            has_truncate=has_truncate,
        )

    def _calc_page_overhead(self, header_line_count: int, show_page_number: bool) -> int:
        return header_line_count + 1 + (1 if show_page_number else 0)

    def render_paginated(
        self,
        page_height: Optional[int] = None,
        auto_height: bool = False,
        show_page_number: bool = True,
    ) -> list[str]:
        if auto_height and page_height is None:
            page_height = get_terminal_height()
        if page_height is None:
            page_height = 24
        if page_height < 5:
            page_height = 5

        col_widths = self._compute_column_widths()
        bs = self.border_style
        border = BORDERS.get(bs, BORDERS[BorderStyle.NORMAL])
        all_rows = self._build_all_rows(self.header)
        if not all_rows:
            return []

        header_rows: list[tuple[str, list[Cell]]] = []
        for rt_name, row in all_rows:
            if rt_name == 'header':
                header_rows.append((rt_name, row))
            else:
                break

        header_block: list[str] = []
        header_line_count = 0
        if header_rows:
            header_block.append(self._render_hline(col_widths, border, 'top', header_rows[0][1], all_rows))
            header_line_count += 1
            for i, (rt_name, row) in enumerate(header_rows):
                lines = self._render_row(row, col_widths, border, is_header=True, row_type_name=rt_name)
                header_block.extend(lines)
                header_line_count += len(lines)
                if i < len(header_rows) - 1:
                    next_row = header_rows[i + 1][1]
                    hline = self._render_hline(col_widths, border, 'header', next_row, all_rows)
                    header_block.append(hline)
                    header_line_count += 1

        data_rows = all_rows[len(header_rows):]

        groups: list[list[tuple[str, list[Cell]]]] = []
        current_group: list[tuple[str, list[Cell]]] = []
        for item in data_rows:
            rt = item[0]
            if rt == 'group':
                if current_group:
                    groups.append(current_group)
                current_group = [item]
            else:
                current_group.append(item)
        if current_group:
            groups.append(current_group)

        pn_lines = 1 if show_page_number else 0
        overhead = header_line_count + 1 + pn_lines
        available = page_height - overhead
        if available < 1:
            available = 1

        chunks: list[list[tuple[str, list[Cell]]]] = []
        current_chunk: list[tuple[str, list[Cell]]] = []
        current_lines = 0

        def _calc_block_lines(items: list[tuple[str, list[Cell]]]) -> int:
            total = 0
            for j in range(len(items)):
                rt_nm, rw = items[j]
                rh, _, _ = self._compute_row_metrics(rw, col_widths, False)
                total += rh
                if j < len(items) - 1:
                    next_rt = items[j + 1][0]
                    if rt_nm in ('group', 'summary'):
                        total += 1
                    elif self.row_separator:
                        total += 1
            return total

        for group_items in groups:
            group_block_lines = _calc_block_lines(group_items)
            last_rt = group_items[-1][0] if group_items else ''
            group_needs_end_sep = last_rt in ('group', 'summary')

            if current_lines + group_block_lines + (1 if group_needs_end_sep else 0) <= available:
                current_chunk.extend(group_items)
                current_lines += group_block_lines
                if group_needs_end_sep:
                    current_lines += 1
            else:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = []
                    current_lines = 0
                if group_block_lines <= available:
                    current_chunk.extend(group_items)
                    current_lines += group_block_lines
                    if group_needs_end_sep:
                        current_lines += 1
                else:
                    tmp = []
                    tmp_lines = 0
                    for it in group_items:
                        rt_nm, rw = it
                        rh, _, _ = self._compute_row_metrics(rw, col_widths, False)
                        sep_needed = rt_nm in ('group', 'summary') or it != group_items[-1]
                        sep_lines = 1 if sep_needed else 0
                        total_needed = rh + sep_lines
                        if tmp and tmp_lines + total_needed > available:
                            chunks.append(tmp)
                            tmp = []
                            tmp_lines = 0
                        tmp.append(it)
                        tmp_lines += rh
                        if sep_needed and it != group_items[-1]:
                            tmp_lines += sep_lines
                    if tmp:
                        if current_chunk and current_lines + tmp_lines <= available:
                            current_chunk.extend(tmp)
                            current_lines += tmp_lines
                        else:
                            if current_chunk:
                                chunks.append(current_chunk)
                            current_chunk = tmp
                            current_lines = tmp_lines

        if current_chunk:
            chunks.append(current_chunk)
        if not chunks:
            chunks.append([])

        pages: list[str] = []
        total_pages = len(chunks)
        for page_idx, chunk in enumerate(chunks):
            page_lines: list[str] = []
            if header_block:
                page_lines.extend(header_block)
                next_hline = 'header'
                first_chunk = chunk[0][1] if chunk else []
                if len(page_lines) > page_height - 1 - pn_lines:
                    page_lines = page_lines[:max(1, page_height - 2 - pn_lines)]
                page_lines.append(self._render_hline(col_widths, border, next_hline, first_chunk, all_rows))
            else:
                first_chunk = chunk[0][1] if chunk else []
                page_lines.append(self._render_hline(col_widths, border, 'top', first_chunk, all_rows))

            for i, (rt_name, row) in enumerate(chunk):
                row_lines = self._render_row(row, col_widths, border, is_header=False, row_type_name=rt_name)
                remaining = page_height - 1 - pn_lines - len(page_lines)
                if remaining <= 0:
                    break
                if len(row_lines) > remaining:
                    row_lines = row_lines[:remaining]
                page_lines.extend(row_lines)
                if i < len(chunk) - 1:
                    next_row = chunk[i + 1][1]
                    if rt_name == 'group' or rt_name == 'summary':
                        if len(page_lines) < page_height - 1 - pn_lines:
                            page_lines.append(self._render_hline(col_widths, border, 'middle', next_row, all_rows))
                    elif self.row_separator:
                        if len(page_lines) < page_height - 1 - pn_lines:
                            page_lines.append(self._render_hline(col_widths, border, 'middle', next_row, all_rows))

            if len(page_lines) < page_height - pn_lines:
                last_chunk = chunk[-1][1] if chunk else []
                page_lines.append(self._render_hline(col_widths, border, 'bottom', last_chunk, all_rows))
            else:
                last_chunk = chunk[-1][1] if chunk else []
                while len(page_lines) >= page_height - pn_lines:
                    page_lines.pop()
                page_lines.append(self._render_hline(col_widths, border, 'bottom', last_chunk, all_rows))

            if show_page_number and total_pages > 1:
                pn = f"第 {page_idx + 1}/{total_pages} 页"
                tw = sum(col_widths) + 2 + (len(col_widths) - 1) * (1 if self.column_separator else 0) + len(col_widths) * 2 * self.padding
                pn_w = get_text_width(pn)
                pn_pad = max(0, (tw - pn_w) // 2)
                page_lines.append(' ' * pn_pad + pn)

            while len(page_lines) > page_height:
                if show_page_number and total_pages > 1:
                    pn_line = page_lines.pop()
                    for _ in range(2):
                        if len(page_lines) > 1:
                            page_lines.pop()
                    page_lines.append(pn_line)
                else:
                    page_lines.pop()

            pages.append('\n'.join(page_lines))

        return pages

    def render(self, border_style: Optional[BorderStyle] = None, header: Optional[bool] = None) -> str:
        bs = border_style or self.border_style
        show_header = header if header is not None else self.header
        if not self._columns and not self._rows:
            return ''
        border = BORDERS.get(bs, BORDERS[BorderStyle.NORMAL])
        col_widths = self._compute_column_widths()

        all_rows = self._build_all_rows(show_header)
        if not all_rows:
            return ''

        lines: list[str] = []
        lines.append(self._render_hline(col_widths, border, 'top', all_rows[0][1], all_rows))

        for i, (rt_name, row) in enumerate(all_rows):
            is_header = (rt_name == 'header')
            lines.extend(self._render_row(row, col_widths, border, is_header=is_header, row_type_name=rt_name))
            if i < len(all_rows) - 1:
                next_row = all_rows[i + 1][1]
                if rt_name == 'header':
                    lines.append(self._render_hline(col_widths, border, 'header', next_row, all_rows))
                elif rt_name == 'group' or rt_name == 'summary':
                    lines.append(self._render_hline(col_widths, border, 'middle', next_row, all_rows))
                elif self.row_separator:
                    lines.append(self._render_hline(col_widths, border, 'middle', next_row, all_rows))

        lines.append(self._render_hline(col_widths, border, 'bottom', all_rows[-1][1], all_rows))
        return '\n'.join(lines)

    def _build_all_rows(self, show_header: bool) -> list[tuple[str, list[Cell]]]:
        all_rows: list[tuple[str, list[Cell]]] = []
        if show_header and any(col.header is not None for col in self._columns):
            header_cells = [Cell(content=col.header if col.header is not None else '', style=col.style) for col in self._columns]
            all_rows.append(('header', header_cells))
        for rt, cells in self._rows:
            all_rows.append((rt.value, cells))
        return all_rows

    def _compute_row_metrics(self, row: list[Cell], col_widths: list[int], is_header: bool) -> tuple[int, bool, bool]:
        num_cols = len(col_widths)
        max_h = 1
        has_wrap = False
        has_truncate = False
        cell_idx = 0
        col_pos = 0
        ncols_row = len(row)
        while cell_idx < ncols_row:
            if col_pos >= num_cols:
                break
            cell = row[cell_idx]
            cs = max(cell.col_span, 1)
            sc = col_pos
            ec = min(col_pos + cs - 1, num_cols - 1)
            span = ec - sc + 1
            if span <= 0:
                cell_idx += 1
                col_pos += cs
                continue
            tw = col_widths[sc] if span == 1 else sum(col_widths[sc:ec + 1]) + (span - 1) * (1 + 2 * self.padding)
            cm = self._get_cell_max_width(cell, sc)
            if span > 1 and cm is None:
                cm = tw
            text = cell.text
            if self.plain:
                text = strip_ansi(text)
            overflow = self._get_cell_overflow(cell, sc)
            if cm is not None:
                if overflow == Overflow.TRUNCATE:
                    has_truncate = has_truncate or get_text_width(text) > cm
                    max_h = max(max_h, 1)
                else:
                    lines = wrap_text(text, cm)
                    if len(lines) > 1:
                        has_wrap = True
                    max_h = max(max_h, len(lines))
            else:
                lines = text.split('\n')
                if overflow == Overflow.TRUNCATE:
                    has_truncate = has_truncate or len(lines) > 1
                    max_h = max(max_h, 1)
                else:
                    if len(lines) > 1:
                        has_wrap = True
                    max_h = max(max_h, len(lines))
            cell_idx += 1
            col_pos += cs
        for c in range(col_pos, num_cols):
            max_h = max(max_h, 1)
        return max_h, has_wrap, has_truncate

    def _apply_style(self, text: str, style: Optional[str]) -> str:
        if self.plain or not style:
            return text
        return style + text + '\x1b[0m'

    def _apply_border_style(self, text: str) -> str:
        if self.plain or not self.theme.border_style:
            return text
        return self.theme.border_style + text + '\x1b[0m'

    def _compute_column_widths(self) -> list[int]:
        if self._col_widths is not None:
            return self._col_widths
        if not self._columns:
            max_cols = 0
            for _, row in self._rows:
                mc = 0
                for cell in row:
                    mc += cell.col_span
                if mc > max_cols:
                    max_cols = mc
            self._columns = [Column() for _ in range(max_cols)]
        num_cols = len(self._columns)
        widths = [0] * num_cols

        for i, col in enumerate(self._columns):
            if col.header is not None:
                widths[i] = max(widths[i], get_text_width(str(col.header)))
            if col.min_width:
                widths[i] = max(widths[i], col.min_width)

        all_row_sources: list[list[Cell]] = []
        if any(col.header is not None for col in self._columns):
            all_row_sources.append([Cell(content=col.header if col.header is not None else '') for col in self._columns])
        for _, cells in self._rows:
            all_row_sources.append(cells)

        for row in all_row_sources:
            cell_idx = 0
            col_pos = 0
            ncols_row = len(row)
            while cell_idx < ncols_row:
                if col_pos >= num_cols:
                    break
                cell = row[cell_idx]
                sc = col_pos
                ec = min(col_pos + max(cell.col_span, 1) - 1, num_cols - 1)
                span = ec - sc + 1
                if span <= 0:
                    cell_idx += 1
                    col_pos += max(cell.col_span, 1)
                    continue
                if span == 1:
                    cell_max = self._get_cell_max_width(cell, sc)
                    lines = self._get_cell_lines(cell, cell_max, sc)
                    for line in lines:
                        lw = get_text_width(line)
                        if lw > widths[sc]:
                            widths[sc] = lw
                else:
                    ew = sum(widths[sc:ec + 1]) + (span - 1) * (1 + 2 * self.padding)
                    cell_max = self._get_cell_max_width(cell, sc)
                    lines = self._get_cell_lines(cell, cell_max, sc)
                    max_lw = max((get_text_width(line) for line in lines), default=0)
                    if max_lw > ew:
                        extra = max_lw - ew
                        per = extra // span
                        rem = extra % span
                        for j in range(span):
                            widths[sc + j] += per
                            if j < rem:
                                widths[sc + j] += 1
                cell_idx += 1
                col_pos += max(cell.col_span, 1)

        for i, col in enumerate(self._columns):
            if col.max_width is not None and widths[i] > col.max_width:
                widths[i] = col.max_width

        if self.max_table_width is not None and self.max_table_width > 0:
            widths = self._compress_widths(widths)

        self._col_widths = widths
        return widths

    def _compress_widths(self, widths: list[int]) -> list[int]:
        nc = len(widths)
        if nc == 0:
            return widths
        bnp = 2 + (nc - 1) * (1 if self.column_separator else 0) + nc * 2 * self.padding
        total = sum(widths) + bnp
        if total <= self.max_table_width:
            return widths
        need = total - self.max_table_width
        mins = [max(1, c.min_width) for c in self._columns]
        order = []
        for i in range(nc):
            c = self._columns[i]
            can = (widths[i] > mins[i]) and (c.overflow == Overflow.WRAP)
            order.append((-(c.weight * 1000 + widths[i]), i, can))
        order.sort()
        nw = widths[:]
        rem = need
        for _ in range(10):
            if rem <= 0:
                break
            reduced = 0
            for _, i, can in order:
                if rem <= 0:
                    break
                if can and nw[i] > mins[i]:
                    r = min(rem, nw[i] - mins[i])
                    nw[i] -= r
                    rem -= r
                    reduced += r
            if reduced:
                continue
            for _, i, can in order:
                if rem <= 0:
                    break
                if nw[i] > mins[i]:
                    r = min(rem, nw[i] - mins[i])
                    nw[i] -= r
                    rem -= r
                    reduced += r
            if reduced:
                continue
            for i in range(nc):
                if rem <= 0:
                    break
                if nw[i] > 1:
                    nw[i] -= 1
                    rem -= 1
                    reduced += 1
            if not reduced:
                break
        return nw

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
        if self.plain:
            text = strip_ansi(text)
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

    def _get_cell_spans(self, row: list[Cell], num_cols: int) -> dict[int, tuple[int, int]]:
        sm = {}
        cell_idx = 0
        col_pos = 0
        ncols_row = len(row)
        while cell_idx < ncols_row:
            if col_pos >= num_cols:
                break
            cell = row[cell_idx]
            cs = max(cell.col_span, 1)
            sc = col_pos
            ec = min(col_pos + cs - 1, num_cols - 1)
            if sc <= ec:
                for c in range(sc, ec + 1):
                    sm[c] = (sc, ec)
            cell_idx += 1
            col_pos += cs
        for c in range(col_pos, num_cols):
            sm[c] = (c, c)
        return sm

    def _get_row_style(self, row_type_name: str, cell: Cell, col_idx: int) -> Optional[str]:
        if cell.style is not None:
            return cell.style
        if col_idx < len(self._columns) and self._columns[col_idx].style is not None:
            return self._columns[col_idx].style
        if row_type_name == 'header' and self.theme.header_style:
            return self.theme.header_style
        if row_type_name == 'summary' and self.theme.summary_style:
            return self.theme.summary_style
        if row_type_name == 'group' and self.theme.group_style:
            return self.theme.group_style
        return None

    def _render_hline(self, widths: list[int], border: dict, position: str,
                      next_row: list[Cell], all_rows: list) -> str:
        if position == 'top':
            left, right = border['tl'], border['tr']
        elif position == 'bottom':
            left, right = border['bl'], border['br']
        else:
            left, right = border['lt'], border['rt']
        num_cols = len(widths)
        sm = self._get_cell_spans(next_row, num_cols) if next_row else {}
        parts = [border['h'] * (w + 2 * self.padding) for w in widths]
        if not self.column_separator:
            line = left + ''.join(parts) + right
            return self._apply_border_style(line) if not self.plain and self.theme.border_style else line
        result = left
        for i, part in enumerate(parts):
            result += part
            if i < len(parts) - 1:
                sc, ec = sm.get(i, (i, i))
                ns, ne = sm.get(i + 1, (i + 1, i + 1))
                if ns == sc or ec >= i + 1:
                    result += border['h']
                else:
                    if position == 'top':
                        result += border['tt']
                    elif position == 'bottom':
                        result += border['bt']
                    else:
                        result += border['c']
        result += right
        if not self.plain and self.theme.border_style:
            return self._apply_border_style(result)
        return result

    def _render_row(self, row: list[Cell], col_widths: list[int], border: dict,
                    is_header: bool = False, row_type_name: str = 'data') -> list[str]:
        num_cols = len(col_widths)
        clm: dict = {}
        chm: dict = {}
        cam: dict = {}
        cvm: dict = {}
        csm: dict = {}
        cym: dict = {}
        cell_idx = 0
        col_pos = 0
        ncols_row = len(row)
        while cell_idx < ncols_row:
            if col_pos >= num_cols:
                break
            cell = row[cell_idx]
            cs = max(cell.col_span, 1)
            sc = col_pos
            ec = min(col_pos + cs - 1, num_cols - 1)
            span = ec - sc + 1
            if span <= 0:
                cell_idx += 1
                col_pos += cs
                continue
            tw = col_widths[sc] if span == 1 else sum(col_widths[sc:ec + 1]) + (span - 1) * (1 + 2 * self.padding)
            cm = self._get_cell_max_width(cell, sc)
            if span > 1 and cm is None:
                cm = tw
            lines = self._get_cell_lines(cell, cm, sc)
            align = Align.CENTER if is_header else self._get_cell_align(cell, sc)
            valign = self._get_cell_valign(cell, sc)
            style = self._get_row_style(row_type_name, cell, sc)
            for c in range(sc, ec + 1):
                clm[c] = lines
                chm[c] = len(lines)
                cam[c] = align
                cvm[c] = valign
                csm[c] = (sc, ec)
                cym[c] = style
            cell_idx += 1
            col_pos += cs
        for c in range(col_pos, num_cols):
            clm[c] = ['']
            chm[c] = 1
            cam[c] = Align.CENTER if is_header else self.default_align
            cvm[c] = self.default_valign
            csm[c] = (c, c)
            cym[c] = None
        max_h = max(chm.values(), default=1)
        result_lines = []
        for li in range(max_h):
            parts: list[str] = []
            sep_flags: list[bool] = []
            c = 0
            while c < num_cols:
                sc, ec = csm[c]
                if sc != c:
                    c += 1
                    continue
                lines = clm.get(c, [''])
                valign = cvm.get(c, VAlign.TOP)
                align = cam.get(c, Align.LEFT)
                nl = len(lines)
                if valign == VAlign.TOP:
                    idx = li
                elif valign == VAlign.BOTTOM:
                    idx = li - (max_h - nl)
                else:
                    idx = li - (max_h - nl) // 2
                content = lines[idx] if 0 <= idx < nl else ''
                span = ec - sc + 1
                tw = col_widths[sc] if span == 1 else sum(col_widths[sc:ec + 1]) + (span - 1) * (1 + 2 * self.padding)
                padded = _pad_cell_content(content, tw, align)
                padded = ' ' * self.padding + padded + ' ' * self.padding
                style = cym.get(c)
                if style:
                    padded = self._apply_style(padded, style)
                parts.append(padded)
                if ec < num_cols - 1:
                    nc = ec + 1
                    ns, ne = csm.get(nc, (nc, nc))
                    sep_flags.append(ns == sc)
                c = ec + 1

            vl = self._apply_border_style(border['v']) if not self.plain and self.theme.border_style else border['v']
            result_line = vl
            for i, part in enumerate(parts):
                result_line += part
                if i < len(sep_flags):
                    if self.column_separator and not sep_flags[i]:
                        result_line += vl
                    else:
                        result_line += ' '
            result_line += vl
            result_lines.append(result_line)
        return result_lines
