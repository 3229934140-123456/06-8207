from table_renderer import (
    TextTable, Column, Cell,
    Align, VAlign, BorderStyle, Overflow,
    get_char_width, get_text_width, pad_text, wrap_text, truncate_text
)


def demo_basic():
    print("=" * 60)
    print("1. 基础表格 - 自动计算列宽")
    print("=" * 60)
    table = TextTable(
        columns=['姓名', '年龄', '职业', '城市'],
        border_style=BorderStyle.NORMAL
    )
    table.add_row(['张三', 28, '软件工程师', '北京'])
    table.add_row(['李四', 35, '产品经理', '上海'])
    table.add_row(['王五', 24, '设计师', '广州'])
    table.add_row(['赵六', 42, '数据科学家', '深圳'])
    print(table())
    print()


def demo_align():
    print("=" * 60)
    print("2. 列对齐 (左/中/右)")
    print("=" * 60)
    table = TextTable(
        columns=[
            Column(header='产品名称', align=Align.LEFT),
            Column(header='单价', align=Align.RIGHT),
            Column(header='数量', align=Align.CENTER),
            Column(header='小计', align=Align.RIGHT),
        ],
        border_style=BorderStyle.NORMAL
    )
    table.add_row(['笔记本电脑', 5999, 2, 11998])
    table.add_row(['无线鼠标', 199, 5, 995])
    table.add_row(['机械键盘', 499, 1, 499])
    table.add_row(['显示器', 2999, 2, 5998])
    print(table())
    print()


def demo_wide_chars():
    print("=" * 60)
    print("3. 宽字符处理 (中日韩字符宽度正确计算)")
    print("=" * 60)
    table = TextTable(
        columns=['英文', '中文', '日文', '韩文'],
        border_style=BorderStyle.NORMAL
    )
    table.add_row(['Hello', '你好世界', 'こんにちは', '안녕하세요'])
    table.add_row(['Table', '表格渲染', 'テーブル', '테이블'])
    table.add_row(['ABC', '测试数据', 'テスト', '테스트'])
    print(table())

    print("\n验证字符宽度计算:")
    test_strs = ['Hello', '你好世界', 'こんにちは', '안녕하세요']
    for s in test_strs:
        print(f"  '{s}' -> 字符数: {len(s)}, 显示宽度: {get_text_width(s)}")
    print()


def demo_wrap_and_truncate():
    print("=" * 60)
    print("4. 文本换行与截断")
    print("=" * 60)

    print("--- 自动换行 (Wrap) ---")
    table1 = TextTable(
        columns=[
            Column(header='ID', max_width=5, align=Align.CENTER),
            Column(header='描述', max_width=30, overflow=Overflow.WRAP),
            Column(header='备注', max_width=20, overflow=Overflow.WRAP),
        ],
        border_style=BorderStyle.NORMAL
    )
    table1.add_row([1, '这是一段非常长的描述文本，需要在单元格内自动换行显示才能完整展示所有内容。', '常规项目'])
    table1.add_row([2, 'Short text', 'Another long text that needs wrapping here'])
    table1.add_row([3, '包含\n换行符\n的文本', '支持原始换行'])
    print(table1())

    print("\n--- 截断显示 (Truncate) ---")
    table2 = TextTable(
        columns=[
            Column(header='ID', max_width=5, align=Align.CENTER),
            Column(header='描述', max_width=20, overflow=Overflow.TRUNCATE),
            Column(header='备注', max_width=15, overflow=Overflow.TRUNCATE),
        ],
        border_style=BorderStyle.NORMAL
    )
    table2.add_row([1, '这是一段非常长的描述文本，需要被截断显示。', '这也是一段很长的备注'])
    table2.add_row([2, 'Short text', 'Short note'])
    print(table2())
    print()


def demo_valign():
    print("=" * 60)
    print("5. 垂直对齐 (上/中/下)")
    print("=" * 60)
    table = TextTable(
        columns=[
            Column(header='顶部对齐', valign=VAlign.TOP, max_width=15),
            Column(header='居中对齐', valign=VAlign.MIDDLE, max_width=15),
            Column(header='底部对齐', valign=VAlign.BOTTOM, max_width=15),
        ],
        border_style=BorderStyle.NORMAL,
        padding=1
    )
    table.add_row([
        '第一行\n第二行\n第三行\n第四行\n第五行',
        '第一行\n第二行\n第三行\n第四行\n第五行',
        '第一行\n第二行\n第三行\n第四行\n第五行',
    ])
    print(table())
    print()


def demo_border_styles():
    print("=" * 60)
    print("6. 边框样式")
    print("=" * 60)

    styles = [
        (BorderStyle.ASCII, 'ASCII 风格'),
        (BorderStyle.NORMAL, '常规 Unicode'),
        (BorderStyle.THICK, '粗线'),
        (BorderStyle.DOUBLE, '双线'),
        (BorderStyle.ROUND, '圆角'),
    ]

    for style, name in styles:
        print(f"--- {name} ---")
        table = TextTable(
            columns=['A', 'B', 'C'],
            border_style=style
        )
        table.add_row([1, 2, 3])
        table.add_row([4, 5, 6])
        print(table())
        print()


def demo_cell_span():
    print("=" * 60)
    print("7. 合并单元格 (col_span)")
    print("=" * 60)
    table = TextTable(
        columns=['季度', '产品A', '产品B', '产品C', '合计'],
        border_style=BorderStyle.NORMAL
    )
    table.add_row([
        Cell(content='Q1 2024', align=Align.CENTER),
        Cell(content=100, align=Align.RIGHT),
        Cell(content=150, align=Align.RIGHT),
        Cell(content=80, align=Align.RIGHT),
        Cell(content=330, align=Align.RIGHT),
    ])
    table.add_row([
        Cell(content='Q2 2024', align=Align.CENTER),
        Cell(content=120, align=Align.RIGHT),
        Cell(content=180, align=Align.RIGHT),
        Cell(content=90, align=Align.RIGHT),
        Cell(content=390, align=Align.RIGHT),
    ])
    table.add_row([
        Cell(content='上半年总结', col_span=1, align=Align.CENTER),
        Cell(content='220', align=Align.RIGHT),
        Cell(content='330', align=Align.RIGHT),
        Cell(content='170', align=Align.RIGHT),
        Cell(content='720', align=Align.RIGHT),
    ])
    table.add_row([
        Cell(content='合并表头示例 - 跨多列的标题单元格', col_span=5, align=Align.CENTER),
    ])
    print(table())
    print()


def demo_merged_header():
    print("=" * 60)
    print("8. 复杂合并表头")
    print("=" * 60)
    table = TextTable(border_style=BorderStyle.NORMAL, header=False)
    table.add_row([
        Cell(content='', col_span=1),
        Cell(content='2024年度销售数据', col_span=4, align=Align.CENTER),
    ])
    table.add_row([
        Cell(content='产品类别', align=Align.CENTER),
        Cell(content='Q1', align=Align.CENTER),
        Cell(content='Q2', align=Align.CENTER),
        Cell(content='Q3', align=Align.CENTER),
        Cell(content='Q4', align=Align.CENTER),
    ])
    table.add_row(['电子产品', '1,200', '1,350', '1,500', '1,800'])
    table.add_row(['服装鞋帽', '800', '950', '1,100', '1,400'])
    table.add_row(['食品饮料', '600', '650', '700', '900'])
    table.add_row([
        Cell(content='总计', align=Align.CENTER),
        Cell(content='2,600', align=Align.RIGHT, col_span=4),
    ])
    print(table())
    print()


def demo_multiline_content():
    print("=" * 60)
    print("9. 多行内容与各种配置组合")
    print("=" * 60)
    table = TextTable(
        columns=[
            Column(header='项目', align=Align.LEFT, max_width=12),
            Column(header='详细说明', align=Align.LEFT, max_width=35, overflow=Overflow.WRAP),
            Column(header='状态', align=Align.CENTER, max_width=10),
            Column(header='进度', align=Align.RIGHT, max_width=8),
        ],
        border_style=BorderStyle.NORMAL,
        row_separator=True
    )
    table.add_row([
        '需求分析',
        '收集用户需求，进行竞品分析，输出需求文档和原型设计。',
        '已完成',
        '100%'
    ])
    table.add_row([
        '系统设计',
        '架构设计、数据库设计、API接口设计、技术选型。\n需要考虑高并发和可扩展性。',
        '进行中',
        '65%'
    ])
    table.add_row([
        '开发实现',
        '前后端开发、单元测试、集成测试、代码审查。这个阶段时间最长，任务最多。',
        '待开始',
        '0%'
    ])
    print(table())
    print()


def demo_options():
    print("=" * 60)
    print("10. 其他选项 (无分隔符、无边框样式组合)")
    print("=" * 60)

    print("--- 无列分隔符 ---")
    table1 = TextTable(
        columns=['Name', 'Value', 'Note'],
        border_style=BorderStyle.NORMAL,
        column_separator=False
    )
    table1.add_row(['config1', 'true', 'enabled'])
    table1.add_row(['config2', 'false', 'disabled'])
    table1.add_row(['config3', '42', 'default'])
    print(table1())
    print()

    print("--- 行间分隔符 ---")
    table2 = TextTable(
        columns=['步骤', '操作', '说明'],
        border_style=BorderStyle.ASCII,
        row_separator=True
    )
    table2.add_row(['1', '安装依赖', 'pip install -r requirements.txt'])
    table2.add_row(['2', '配置环境', '复制 .env.example 为 .env 并修改'])
    table2.add_row(['3', '启动服务', 'python app.py'])
    print(table2())
    print()

    print("--- 无表头 ---")
    table3 = TextTable(
        columns=['Key', 'Value'],
        border_style=BorderStyle.ROUND,
        header=False
    )
    table3.add_row(['host', 'localhost'])
    table3.add_row(['port', '8080'])
    table3.add_row(['debug', 'True'])
    print(table3())
    print()


def demo_per_cell_config():
    print("=" * 60)
    print("11. 单元格级别配置")
    print("=" * 60)
    table = TextTable(
        columns=['字段', '值', '说明'],
        border_style=BorderStyle.NORMAL
    )
    table.add_row([
        Cell(content='username', align=Align.LEFT),
        Cell(content='admin', align=Align.CENTER),
        Cell(content='管理员账户，拥有所有权限', align=Align.LEFT),
    ])
    table.add_row([
        Cell(content='password', align=Align.LEFT),
        Cell(content='********', align=Align.RIGHT),
        Cell(content='已加密存储，不可见明文', align=Align.LEFT),
    ])
    table.add_row([
        Cell(content='email', align=Align.LEFT),
        Cell(content='admin@example.com', align=Align.LEFT),
        Cell(content='用于接收系统通知和密码重置邮件', align=Align.LEFT, overflow=Overflow.TRUNCATE, max_width=25),
    ])
    print(table())
    print()


def demo_util_functions():
    print("=" * 60)
    print("12. 工具函数演示")
    print("=" * 60)

    print("--- pad_text 对齐填充 ---")
    texts = ['Hello', '你好', 'World', '世界']
    for t in texts:
        left = pad_text(t, 10, Align.LEFT)
        center = pad_text(t, 10, Align.CENTER)
        right = pad_text(t, 10, Align.RIGHT)
        print(f"  [{left}] [{center}] [{right}]")

    print("\n--- wrap_text 文本换行 ---")
    long_text = "这是一段需要被换行的长文本内容，包含中英文混合English text"
    wrapped = wrap_text(long_text, 15)
    for i, line in enumerate(wrapped, 1):
        print(f"  行{i}: '{line}' (宽度: {get_text_width(line)})")

    print("\n--- truncate_text 文本截断 ---")
    long_text = "这是一段需要被截断显示的长文本内容"
    for max_w in [20, 15, 10, 5]:
        truncated = truncate_text(long_text, max_w)
        print(f"  max_width={max_w}: '{truncated}' (实际宽度: {get_text_width(truncated)})")

    print()


def main():
    print("\n" + "#" * 60)
    print("# 文本表格渲染引擎 - 完整演示")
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
    demo_per_cell_config()
    demo_util_functions()

    print("=" * 60)
    print("所有演示完成!")
    print("=" * 60)


if __name__ == '__main__':
    main()
