import sys
import os
import datetime as _dt

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        os.environ['PYTHONIOENCODING'] = 'utf-8'

from table_renderer import (
    TextTable, Column, Cell, Theme, RowLayout, LayoutPreview,
    Align, VAlign, BorderStyle, Overflow, RowType,
    ColumnFormat, Aggregator,
    get_char_width, get_text_width, pad_text, wrap_text, truncate_text, strip_ansi,
    get_terminal_width, get_terminal_height,
    apply_column_format,
)


class ANSI:
    RESET = '\x1b[0m'
    BOLD = '\x1b[1m'
    DIM = '\x1b[2m'
    UNDERLINE = '\x1b[4m'
    RED = '\x1b[31m'
    GREEN = '\x1b[32m'
    YELLOW = '\x1b[33m'
    BLUE = '\x1b[34m'
    MAGENTA = '\x1b[35m'
    CYAN = '\x1b[36m'
    WHITE = '\x1b[37m'
    BG_RED = '\x1b[41m'
    BG_GREEN = '\x1b[42m'
    BG_YELLOW = '\x1b[43m'
    BG_BLUE = '\x1b[44m'


def color(text: str, *codes: str) -> str:
    return ''.join(codes) + text + ANSI.RESET


def demo_basic():
    print("=" * 60)
    print("1. 基础表格 - 自动计算列宽")
    print("=" * 60)
    table = TextTable(columns=['姓名', '年龄', '职业', '城市'])
    table.add_row(['张三', 28, '软件工程师', '北京'])
    table.add_row(['李四', 35, '产品经理', '上海'])
    table.add_row(['王五', 24, '设计师', '广州'])
    print(table())
    print()


def demo_format_columns():
    print("=" * 60)
    print("20. 列格式化 - 数字/金额/百分比/日期/空值占位")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='员工ID', format=ColumnFormat.INTEGER),
            Column(header='姓名'),
            Column(header='入职日期', format=ColumnFormat.DATE),
            Column(header='月薪', format=ColumnFormat.CURRENCY, aggregate=Aggregator.SUM),
            Column(header='完成率', format=ColumnFormat.PERCENTAGE, aggregate=Aggregator.AVG),
            Column(header='项目数', format=ColumnFormat.INTEGER, aggregate=Aggregator.SUM),
        ],
        theme='dark',
    )

    data = [
        [1001, '张三', '2023-03-15', 12000, 0.92, 5],
        [1002, '李四', '2022-07-01', 15000, 0.88, 7],
        [1003, None, '2024-01-10', None, 1.0, None],
        [1004, '赵六', _dt.date(2024, 2, 29), 18000, 0.755, 3],
        [1005, '钱七', '2023/08/20', 13500, 0.95, 6],
    ]
    for row in data:
        table.add_row(row)

    print(table())

    print("\n--- 纯文本模式下验证对齐 ---")
    plain = table.render_plain()
    lines = plain.split('\n')
    widths = [get_text_width(l) for l in lines]
    print(f"  所有行宽度一致: {len(set(widths)) == 1} (宽度={widths[0]})")

    print("\n--- 空值占位符效果 ---")
    col = table.columns[3]
    print(f"  月薪列 null_placeholder='{col.null_placeholder}': None -> '{apply_column_format(col, None)}'")
    col2 = table.columns[5]
    print(f"  项目数列 null_placeholder='{col2.null_placeholder}': None -> '{apply_column_format(col2, None)}'")

    print("\n--- 数字格式: 千分位+右对齐 ---")
    col_m = table.columns[3]
    for val in [12000, 15000, 9999999]:
        formatted = apply_column_format(col_m, val)
        width = get_text_width(formatted)
        print(f"  {val:>8d} -> '{formatted:>15s}' (宽={width})")

    print("\n--- 日期格式自动识别 ---")
    col_d = table.columns[2]
    for val in ['2024-01-15', '2024/02/20', _dt.date(2024, 3, 25), '20240101']:
        print(f"  {str(val):>14s} -> '{apply_column_format(col_d, val)}'")
    print()


def demo_group_aggregation():
    print("=" * 60)
    print("21. 分组聚合与小计 - 按部门自动分组+小计+总计")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='部门'),
            Column(header='姓名'),
            Column(header='销售数量', format=ColumnFormat.INTEGER, aggregate=Aggregator.SUM),
            Column(header='销售金额', format=ColumnFormat.CURRENCY, aggregate=Aggregator.SUM),
            Column(header='完成率', format=ColumnFormat.PERCENTAGE, aggregate=Aggregator.AVG),
        ],
        theme='dark',
        auto_format_align=True,
    )

    raw_data = [
        ['销售一部', '张三', 25, 125000, 0.92],
        ['销售一部', '李四', 32, 160000, 0.88],
        ['销售一部', '王五', 18, 90000, 0.95],
        ['销售二部', '赵六', 28, 140000, 0.85],
        ['销售二部', '钱七', 22, 110000, 0.9],
        ['销售三部', '孙八', 35, 175000, 0.93],
        ['销售三部', '周九', 30, 150000, 0.89],
        ['销售三部', '吴十', 26, 130000, 0.91],
    ]

    table.build_from_rows(
        raw_data,
        group_by_column='部门',
        show_group_subtotal=True,
        show_grand_total=True,
        group_title_format='【{label}】 ({count}人)',
        subtotal_label='小计',
        grand_total_label='部门总计',
    )

    print(table())

    print("\n--- 验证 ---")
    output = strip_ansi(table())
    checks = [
        '销售一部', '销售二部', '销售三部',
        '小计', '部门总计',
        '125000', '175000', '130000',
    ]
    all_pass = True
    for c in checks:
        ok = c in output
        if not ok:
            all_pass = False
        print(f"  {'✅' if ok else '❌'} '{c}' {'存在' if ok else '缺失'}")
    print(f"\n  整体: {'全部通过 ✅' if all_pass else '存在问题 ❌'}")
    print()


def demo_layout_height_consistency():
    print("=" * 60)
    print("22. 布局预览高度严格一致验证")
    print("=" * 60)

    print("--- 测试场景1: 简单表格 ---")
    t1 = TextTable(columns=['A', 'B', 'C'])
    for i in range(5):
        t1.add_row([f'x{i}', f'y{i}', f'z{i}'])
    lp1 = t1.compute_layout()
    actual1 = len(t1().split('\n'))
    print(f"  预览高度: {lp1.total_height}")
    print(f"  实际高度: {actual1}")
    print(f"  匹配: {'✅' if lp1.total_height == actual1 else f'❌ 差 {lp1.total_height - actual1}'}")

    print("\n--- 测试场景2: 带分组/合计 ---")
    t2 = TextTable(columns=[
        Column(header='部门'), Column(header='姓名'),
        Column(header='数量', format=ColumnFormat.INTEGER, aggregate=Aggregator.SUM),
    ], theme='dark')
    data = [
        ['A', 'a1', 10], ['A', 'a2', 20],
        ['B', 'b1', 30], ['B', 'b2', 15], ['B', 'b3', 25],
    ]
    t2.build_from_rows(data, group_by_column='部门', show_group_subtotal=True, show_grand_total=True)
    lp2 = t2.compute_layout()
    actual2 = len(t2().split('\n'))
    print(f"  预览高度: {lp2.total_height}")
    print(f"  实际高度: {actual2}")
    print(f"  匹配: {'✅' if lp2.total_height == actual2 else f'❌ 差 {lp2.total_height - actual2}'}")

    print("\n--- 测试场景3: 带换行的高单元格 ---")
    t3 = TextTable(columns=[
        Column(header='短列', max_width=5),
        Column(header='长列', max_width=15),
    ])
    t3.add_row(['A', '这是一段需要被换行的长文本内容'])
    t3.add_row(['B', 'Short'])
    t3.add_row(['C', '另一段\n带原始\n换行符的文本'])
    lp3 = t3.compute_layout()
    actual3 = len(t3().split('\n'))
    print(f"  预览高度: {lp3.total_height} (has_wrap={lp3.has_wrap})")
    print(f"  实际高度: {actual3}")
    print(f"  匹配: {'✅' if lp3.total_height == actual3 else f'❌ 差 {lp3.total_height - actual3}'}")

    print("\n--- 测试场景4: 带row_separator行间分隔 ---")
    t4 = TextTable(columns=['A', 'B', 'C'], row_separator=True)
    for i in range(4):
        t4.add_row([i, f'v{i}', f'data{i}'])
    lp4 = t4.compute_layout()
    actual4 = len(t4().split('\n'))
    print(f"  预览高度: {lp4.total_height}")
    print(f"  实际高度: {actual4}")
    print(f"  匹配: {'✅' if lp4.total_height == actual4 else f'❌ 差 {lp4.total_height - actual4}'}")

    print("\n--- 调用方决策示例 ---")
    for limit in [15, 30, 60]:
        fits = lp2.fits_height(limit)
        print(f"  终端 {limit:>3d}行: {'✅ 刚好放下' if fits else '❌ 超出，需要分页'} (预览高={lp2.total_height})")
    print()


def demo_pagination_strict_bounds():
    print("=" * 60)
    print("23. 分页边界严格控制 - 每页高度不超出设定")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='序号', align=Align.CENTER),
            Column(header='部门'),
            Column(header='姓名'),
            Column(header='销售额', format=ColumnFormat.CURRENCY),
            Column(header='完成率', format=ColumnFormat.PERCENTAGE),
        ],
        theme='dark',
    )
    data = [
        ['01', '销售一部', '张三', 125000, 0.92],
        ['02', '销售一部', '李四', 160000, 0.88],
        ['03', '销售一部', '王五', 90000, 0.95],
        ['04', '销售二部', '赵六', 140000, 0.85],
        ['05', '销售二部', '钱七', 110000, 0.9],
        ['06', '销售三部', '孙八', 175000, 0.93],
        ['07', '销售三部', '周九', 150000, 0.89],
        ['08', '销售三部', '吴十', 130000, 0.91],
        ['09', '销售四部', '郑十一', 98000, 0.87],
        ['10', '销售四部', '王十二', 105000, 0.94],
        ['11', '销售四部', '冯十三', 132000, 0.9],
        ['12', '销售五部', '陈十四', 118000, 0.88],
        ['13', '销售五部', '褚十五', 125000, 0.91],
        ['14', '销售五部', '卫十六', 108000, 0.92],
        ['15', '销售五部', '蒋十七', 145000, 0.89],
    ]
    for row in data:
        table.add_row(row)

    page_h = 12
    pages = table.render_paginated(page_height=page_h, show_page_number=True)

    print(f"--- 设置每页 {page_h} 行, 共 {len(pages)} 页 ---")
    all_ok = True
    for i, p in enumerate(pages):
        lines = p.split('\n')
        h = len(lines)
        ok = h <= page_h
        if not ok:
            all_ok = False
        first_w = get_text_width(strip_ansi(lines[0]))
        print(f"  第{i+1:>2d}/{len(pages)}页: {h:>2d}行 (首行宽={first_w:>2d}) {'✅' if ok else f'❌ 超出{h-page_h}行'}")

        if h > page_h:
            for j, l in enumerate(lines):
                print(f"    [{j:>2d}] '{strip_ansi(l)[:50]}'")

    print(f"\n  所有页高度 <= {page_h}: {'✅ 全部通过' if all_ok else '❌ 存在溢出'}")

    print(f"\n--- 每页内容完整性验证 ---")
    for i, p in enumerate(pages):
        clean = strip_ansi(p)
        has_header = '序号' in clean and '部门' in clean
        has_border = clean and clean.strip()[0] in '┌├└+╔╠╚'
        has_pn = f'{i+1}/{len(pages)}' in clean
        print(f"  第{i+1:>2d}页: 表头{'✅' if has_header else '❌'} 边框{'✅' if has_border else '❌'} 页码{'✅' if has_pn else '❌'}")

    print(f"\n--- 分页模拟: 布局预览预测页数 ---")
    lp = table.compute_layout()
    predicted = lp.page_count(page_height=page_h, show_page_number=True)
    print(f"  布局预览预测页数: {predicted}")
    print(f"  实际渲染页数: {len(pages)}")
    print(f"  页数{'匹配' if predicted == len(pages) else '不匹配（布局预览保守估计）'}")
    print(f"  布局预览预估每页高度: {lp.page_heights(page_height=page_h, show_page_number=True)}")
    print()


def demo_align():
    print("=" * 60)
    print("2. 列对齐 (左/中/右)")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='产品名称', align=Align.LEFT),
        Column(header='单价', align=Align.RIGHT),
        Column(header='数量', align=Align.CENTER),
        Column(header='小计', align=Align.RIGHT),
    ])
    table.add_row(['笔记本电脑', 5999, 2, 11998])
    table.add_row(['无线鼠标', 199, 5, 995])
    print(table())
    print()


def demo_wide_chars():
    print("=" * 60)
    print("3. 宽字符处理")
    print("=" * 60)
    table = TextTable(columns=['英文', '中文', '日文', '韩文'])
    table.add_row(['Hello', '你好世界', 'こんにちは', '안녕하세요'])
    table.add_row(['Table', '表格渲染', 'テーブル', '테이블'])
    print(table())
    for s in ['Hello', '你好世界', 'こんにちは', '안녕하세요']:
        print(f"  '{s}' -> 字符数:{len(s)} 宽:{get_text_width(s)}")
    print()


def demo_wrap_and_truncate():
    print("=" * 60)
    print("4. 换行与截断")
    print("=" * 60)
    print("--- 换行 ---")
    t1 = TextTable(columns=[
        Column('ID', max_width=5, align=Align.CENTER),
        Column('描述', max_width=25, overflow=Overflow.WRAP),
    ])
    t1.add_row([1, '这是一段非常长的描述文本，需要在单元格内自动换行。'])
    t1.add_row([2, 'Short text'])
    print(t1())
    print("\n--- 截断 ---")
    t2 = TextTable(columns=[
        Column('ID', max_width=5, align=Align.CENTER),
        Column('描述', max_width=15, overflow=Overflow.TRUNCATE),
    ])
    t2.add_row([1, '这是一段需要被截断的长文本描述'])
    print(t2())
    print()


def demo_valign():
    print("=" * 60)
    print("5. 垂直对齐")
    print("=" * 60)
    table = TextTable(columns=[
        Column('TOP', valign=VAlign.TOP, max_width=12),
        Column('MIDDLE', valign=VAlign.MIDDLE, max_width=12),
        Column('BOTTOM', valign=VAlign.BOTTOM, max_width=12),
    ])
    table.add_row(['一\n二\n三\n四\n五', '一\n二\n三\n四\n五', '一\n二\n三\n四\n五'])
    print(table())
    print()


def demo_border_styles():
    print("=" * 60)
    print("6. 边框样式")
    print("=" * 60)
    for style, name in [(BorderStyle.ASCII, 'ASCII'), (BorderStyle.NORMAL, 'Unicode'), (BorderStyle.ROUND, '圆角'), (BorderStyle.DOUBLE, '双线')]:
        print(f"--- {name} ---")
        t = TextTable(['A', 'B', 'C'], border_style=style)
        t.add_row([1, 2, 3])
        t.add_row([4, 5, 6])
        print(t())
        print()


def demo_cell_span():
    print("=" * 60)
    print("7. 合并单元格")
    print("=" * 60)
    table = TextTable(columns=['季度', 'A', 'B', '合计'])
    table.add_row([Cell('Q1', align=Align.CENTER), Cell(100, align=Align.RIGHT), Cell(150, align=Align.RIGHT), Cell(250, align=Align.RIGHT)])
    table.add_summary_row([Cell('总', align=Align.CENTER), Cell('100', align=Align.RIGHT), Cell('150', align=Align.RIGHT), Cell('250', align=Align.RIGHT)])
    print(table())
    print()


def demo_merged_header():
    print("=" * 60)
    print("8. 多级表头")
    print("=" * 60)
    t = TextTable(border_style=BorderStyle.NORMAL, header=False)
    t.add_row([Cell('', col_span=1), Cell('2024销售数据', col_span=4, align=Align.CENTER)])
    t.add_row([Cell('类别', align=Align.CENTER), Cell('Q1', align=Align.CENTER), Cell('Q2', align=Align.CENTER), Cell('Q3', align=Align.CENTER), Cell('Q4', align=Align.CENTER)])
    t.add_row(['电子', '1,200', '1,350', '1,500', '1,800'])
    t.add_summary_row([Cell('总计', align=Align.CENTER), Cell('5,850', align=Align.RIGHT, col_span=4)])
    print(t())
    print()


def demo_multiline_content():
    print("=" * 60)
    print("9. 多行内容")
    print("=" * 60)
    table = TextTable(columns=[
        Column('项目', max_width=10),
        Column('说明', max_width=30, overflow=Overflow.WRAP),
        Column('状态', max_width=8, align=Align.CENTER),
    ], row_separator=True)
    table.add_row(['需求分析', '收集用户需求，竞品分析，输出文档和原型。', '已完成'])
    table.add_row(['系统设计', '架构设计、数据库、API、技术选型。\n需要考虑高并发和扩展性。', '进行中'])
    print(table())
    print()


def demo_options():
    print("=" * 60)
    print("10. 无分隔符/行间分隔")
    print("=" * 60)
    t1 = TextTable(['Name', 'Value'], column_separator=False)
    t1.add_row(['config1', 'true'])
    t1.add_row(['config2', 'false'])
    print(t1())
    print()


def demo_ansi_colors():
    print("=" * 60)
    print("11. ANSI颜色控制码")
    print("=" * 60)
    t = TextTable(columns=['状态', '服务', 'CPU', '内存'])
    t.add_row([color('运行中', ANSI.GREEN, ANSI.BOLD), color('web', ANSI.CYAN), '45%', '2.1GB'])
    t.add_row([color('警告', ANSI.YELLOW, ANSI.BOLD), color('cache', ANSI.CYAN), color('78%', ANSI.RED), color('4.5GB', ANSI.RED)])
    print(t())
    ct = color('警告', ANSI.RED, ANSI.BOLD)
    print(f"  '警告' 字符数={len(ct)} 宽={get_text_width(ct)}")
    print()


def demo_table_width_limit():
    print("=" * 60)
    print("12. 全局宽度控制(按权重压缩)")
    print("=" * 60)
    data = [['1001', '张三', '高级工程师', '核心模块开发架构设计评审', '研发部']]
    for mw in [80, 60, 50]:
        t = TextTable(columns=[
            Column('工号', weight=0, min_width=4, align=Align.CENTER),
            Column('姓名', weight=0, min_width=4),
            Column('职位', weight=1, min_width=6),
            Column('职责', weight=3, min_width=10),
            Column('部门', weight=1, min_width=4),
        ], max_table_width=mw)
        for row in data:
            t.add_row(row)
        out = t()
        print(f"--- {mw} 列 ---")
        print(out)
        fl = out.split('\n')[0]
        print(f"  实际宽={get_text_width(fl)} 限制={mw} {'✅' if get_text_width(fl) <= mw else '❌'}")
        print()


def demo_theme():
    print("=" * 60)
    print("13. 主题系统")
    print("=" * 60)
    for theme in ['default', 'dark', 'colorful']:
        print(f"--- {theme} ---")
        t = TextTable(columns=['A', 'B', 'C'], theme=theme)
        t.add_row([1, 2, 3])
        t.add_summary_row([Cell('Sum', align=Align.CENTER), Cell('5', align=Align.RIGHT), Cell('6', align=Align.RIGHT)])
        print(t())
        print()


def demo_plain_export():
    print("=" * 60)
    print("14. 纯文本导出")
    print("=" * 60)
    t = TextTable(columns=['状态', '服务', 'CPU'], theme='dark', max_table_width=45)
    t.add_row([color('运行中', ANSI.GREEN, ANSI.BOLD), color('web', ANSI.CYAN), '45%'])
    print("--- 彩色 ---")
    print(t())
    print("\n--- 纯文本 ---")
    print(t.render_plain())
    print()


def demo_narrow_column():
    print("=" * 60)
    print("15. 窄列宽字符修复")
    print("=" * 60)
    t = TextTable(columns=[
        Column('S', max_width=1, align=Align.CENTER),
        '说明',
    ])
    for v, d in [('✓', '复选框'), ('✅', '选中'), ('❌', '错误'), ('中', '汉字'), ('A', '字母')]:
        t.add_row([v, d])
    print(t())
    print()


def demo_layout_preview():
    print("=" * 60)
    print("16. 布局预览 compute_layout")
    print("=" * 60)
    t = TextTable(columns=[
        Column('ID', align=Align.CENTER, weight=0, min_width=4),
        Column('服务名', weight=0, min_width=8),
        Column('描述', weight=3, min_width=12),
        Column('状态', align=Align.CENTER, weight=0, min_width=6),
    ], max_table_width=60)
    rows = [
        ['001', 'user-svc', '用户注册登录，OAuth2集成，权限角色管理', '运行'],
        ['002', 'order-svc', '订单处理支付，库存联动，物流跟踪', '警告'],
        ['003', 'report-svc', '报表导出，定时任务，数据聚合分析', '错误'],
    ]
    for row in rows:
        t.add_row(row)
    lp = t.compute_layout()
    print(f"总宽: {lp.total_width} 总高: {lp.total_height} 列宽: {lp.column_widths}")
    print(f"换行: {lp.has_wrap} 截断: {lp.has_truncate}")
    print(f"当前终端适合: {lp.fits_terminal}")
    for i, rl in enumerate(lp.row_layouts):
        print(f"  行{i}: 类型={rl.row_type:>7s} 高={rl.height} {'换行' if rl.has_wrap else ''}{'截断' if rl.has_truncate else ''}")
    print(t())
    print()


def demo_pagination():
    print("=" * 60)
    print("17. 分页渲染(固定表头+页码)")
    print("=" * 60)
    t = TextTable(
        columns=[
            Column('序号', align=Align.CENTER),
            Column('服务名'),
            Column('状态', align=Align.CENTER),
        ],
        theme='dark',
        header=False,
    )
    t.add_row([Cell('', col_span=1), Cell('服务监控报表', col_span=2, align=Align.CENTER)])
    for i in range(1, 13):
        status = color('OK', ANSI.GREEN) if i % 3 != 0 else (color('WARN', ANSI.YELLOW) if i % 3 == 0 else color('ERR', ANSI.RED))
        t.add_row([f'{i:03d}', f'service-{i}', status])
    pages = t.render_paginated(page_height=8, show_page_number=True)
    for i, p in enumerate(pages):
        print(f">>> 第 {i+1}/{len(pages)} 页 <<<")
        print(p)
        print()


def demo_stable_span():
    print("=" * 60)
    print("18. 稳固跨列表头")
    print("=" * 60)
    t = TextTable(border_style=BorderStyle.NORMAL, header=False)
    t.add_row([Cell('部门', col_span=1, align=Align.CENTER), Cell('上半年', col_span=2, align=Align.CENTER), Cell('下半年', col_span=2, align=Align.CENTER)])
    t.add_row([Cell('', align=Align.CENTER), Cell('Q1', align=Align.CENTER), Cell('Q2', align=Align.CENTER), Cell('Q3', align=Align.CENTER), Cell('Q4', align=Align.CENTER)])
    t.add_group_row([Cell('研发中心', col_span=5, align=Align.LEFT)])
    t.add_row(['前端', '120', '135', '150', '180'])
    t.add_row(['后端', '200', '220', '250', '300'])
    t.add_group_row([Cell('产品中心', col_span=5, align=Align.LEFT)])
    t.add_row(['产品', '60', '65', '70', '90'])
    t.add_summary_row([Cell('上半年合计', align=Align.CENTER), Cell('820', align=Align.RIGHT, col_span=2), Cell('', align=Align.CENTER), Cell('', align=Align.CENTER)])
    t.add_summary_row([Cell('全年总计: 2,090 万元', col_span=5, align=Align.RIGHT)])
    out = t()
    print(out)
    clean = strip_ansi(out)
    checks = [('上半年', '上半年跨列'), ('下半年', '下半年跨列'), ('Q1', 'Q1'), ('Q2', 'Q2'), ('Q3', 'Q3'), ('Q4', 'Q4'), ('820', '合计'), ('2,090', '总计')]
    all_pass = True
    for c, desc in checks:
        ok = c in clean
        if not ok:
            all_pass = False
        print(f"  {'✅' if ok else '❌'} {desc}")
    print(f"  整体: {'全部通过 ✅' if all_pass else '问题 ❌'}")
    print()


def demo_color_isolation():
    print("=" * 60)
    print("19. 颜色隔离(截断后颜色只包住内容)")
    print("=" * 60)
    t = TextTable(columns=[
        Column('ID', align=Align.CENTER, max_width=4),
        Column('描述', max_width=10, overflow=Overflow.TRUNCATE),
        Column('状态', align=Align.CENTER, max_width=6),
    ])
    t.add_row(['001', color('红色长文本描述截断测试', ANSI.RED, ANSI.BOLD), color('OK', ANSI.GREEN)])
    t.add_row(['002', color('蓝色加粗文本', ANSI.BLUE, ANSI.BOLD), color('WARN', ANSI.YELLOW)])
    print(t())
    clean = strip_ansi(t())
    lines1 = t().split('\n')
    lines2 = clean.split('\n')
    consistent = all(get_text_width(a) == get_text_width(b) for a, b in zip(lines1, lines2))
    print(f"  彩色/纯文本宽度一致: {'✅' if consistent else '❌'}")
    print()


def main():
    print("\n" + "#" * 60)
    print("# 文本终端报表库 - 完整演示 (v5)")
    print("#" * 60 + "\n")

    demo_basic()
    demo_align()
    demo_wide_chars()
    demo_wrap_and_truncate()
    demo_valign()
    demo_border_styles()
    demo_cell_span()
    demo_merged_header()
    demo_multiline_content()
    demo_options()
    demo_ansi_colors()
    demo_table_width_limit()
    demo_theme()
    demo_plain_export()
    demo_narrow_column()
    demo_layout_preview()
    demo_pagination()
    demo_stable_span()
    demo_color_isolation()
    demo_format_columns()
    demo_group_aggregation()
    demo_layout_height_consistency()
    demo_pagination_strict_bounds()

    print("=" * 60)
    print("所有 23 个演示完成!")
    print("=" * 60)


if __name__ == '__main__':
    main()
