import sys
import os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        os.environ['PYTHONIOENCODING'] = 'utf-8'

from table_renderer import (
    TextTable, Column, Cell, Theme,
    Align, VAlign, BorderStyle, Overflow, RowType,
    get_char_width, get_text_width, pad_text, wrap_text, truncate_text, strip_ansi,
    get_terminal_width,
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
        (BorderStyle.NONE, '无边框'),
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
    table.add_summary_row([
        Cell(content='合计', align=Align.CENTER),
        Cell(content='220', align=Align.RIGHT),
        Cell(content='330', align=Align.RIGHT),
        Cell(content='170', align=Align.RIGHT),
        Cell(content='720', align=Align.RIGHT),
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
    table.add_summary_row([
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


def demo_ansi_colors():
    print("=" * 60)
    print("13. ANSI 颜色与终端控制码支持")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='状态', align=Align.CENTER, max_width=10),
            Column(header='服务名称', align=Align.LEFT),
            Column(header='CPU', align=Align.RIGHT, max_width=8),
            Column(header='内存', align=Align.RIGHT, max_width=8),
            Column(header='备注', align=Align.LEFT, max_width=20),
        ],
        border_style=BorderStyle.NORMAL
    )

    table.add_row([
        color('运行中', ANSI.GREEN, ANSI.BOLD),
        color('web-server', ANSI.CYAN),
        color('45%', ANSI.YELLOW),
        color('2.1GB', ANSI.YELLOW),
        '正常运行中'
    ])
    table.add_row([
        color('警告', ANSI.YELLOW, ANSI.BOLD),
        color('cache-service', ANSI.CYAN),
        color('78%', ANSI.RED),
        color('4.5GB', ANSI.RED),
        color('接近内存上限', ANSI.YELLOW)
    ])
    table.add_row([
        color('错误', ANSI.RED, ANSI.BOLD),
        color('db-primary', ANSI.CYAN),
        color('92%', ANSI.RED, ANSI.BOLD),
        color('7.8GB', ANSI.RED, ANSI.BOLD),
        color('需要立即扩容', ANSI.RED, ANSI.BOLD)
    ])
    table.add_row([
        color('已停止', ANSI.DIM),
        color('batch-worker', ANSI.DIM),
        color('0%', ANSI.DIM),
        color('0MB', ANSI.DIM),
        color('已下线维护', ANSI.DIM)
    ])

    print(table())
    print()

    print("验证: 控制码不影响列宽计算")
    colored_text = color('警告', ANSI.RED, ANSI.BOLD)
    print(f"  原始字符数: {len(colored_text)}")
    print(f"  剥离控制码后: '{strip_ansi(colored_text)}'")
    print(f"  显示宽度: {get_text_width(colored_text)} (正确应为 4，'警告'两个汉字各占2宽)")
    print()


def demo_table_width_limit():
    print("=" * 60)
    print("14. 全局表格宽度控制 (按权重压缩)")
    print("=" * 60)

    data = [
        ['1001', '张三', '高级软件工程师', '负责核心模块开发，系统架构设计，技术方案评审', '研发部', '已入职'],
        ['1002', '李四', '产品经理', '负责产品需求分析，用户调研，产品规划，项目管理', '产品部', '已入职'],
        ['1003', '王五', 'UI/UX 设计师', '负责产品界面设计，用户体验优化，视觉规范制定', '设计部', '休假中'],
    ]

    print("--- 不限宽度 (自然宽度) ---")
    table1 = TextTable(
        columns=[
            Column(header='工号', align=Align.CENTER, weight=0),
            Column(header='姓名', align=Align.CENTER, weight=0),
            Column(header='职位', align=Align.LEFT, weight=1),
            Column(header='职责描述', align=Align.LEFT, weight=3),
            Column(header='部门', align=Align.LEFT, weight=1),
            Column(header='状态', align=Align.CENTER, weight=0),
        ],
        border_style=BorderStyle.NORMAL
    )
    for row in data:
        table1.add_row(row)
    output1 = table1()
    print(output1)
    first_line = output1.split('\n')[0]
    print(f"表格宽度: {get_text_width(first_line)} 字符")
    print()

    for max_w in [80, 60, 50]:
        print(f"--- 限制最大 {max_w} 列 ---")
        table2 = TextTable(
            columns=[
                Column(header='工号', align=Align.CENTER, weight=0, min_width=4),
                Column(header='姓名', align=Align.CENTER, weight=0, min_width=4),
                Column(header='职位', align=Align.LEFT, weight=1, min_width=8),
                Column(header='职责描述', align=Align.LEFT, weight=3, min_width=10),
                Column(header='部门', align=Align.LEFT, weight=1, min_width=4),
                Column(header='状态', align=Align.CENTER, weight=0, min_width=4),
            ],
            border_style=BorderStyle.NORMAL,
            max_table_width=max_w
        )
        for row in data:
            table2.add_row(row)
        output2 = table2()
        print(output2)
        first_line = output2.split('\n')[0]
        print(f"表格宽度: {get_text_width(first_line)} 字符 (限制: {max_w})")
        print()

    print("说明: weight 越大的列被压缩的优先级越高")
    print("      weight=0 的列 (如工号、姓名) 保持原宽不被压缩")
    print()


def demo_improved_span_border():
    print("=" * 60)
    print("15. 增强型合并单元格边框 (多级表头)")
    print("=" * 60)

    table = TextTable(
        columns=['', 'Q1', 'Q2', 'Q3', 'Q4'],
        border_style=BorderStyle.NORMAL,
        header=False
    )

    table.add_row([
        Cell(content='', col_span=1),
        Cell(content='2024年度销售数据 (万元)', col_span=4, align=Align.CENTER),
    ])
    table.add_row([
        Cell(content='产品类别', align=Align.CENTER),
        Cell(content='线上', align=Align.CENTER),
        Cell(content='线下', align=Align.CENTER),
        Cell(content='线上', align=Align.CENTER),
        Cell(content='线下', align=Align.CENTER),
    ])
    table.add_row([
        '电子产品', '1,200', '1,350', '1,500', '1,800'
    ])
    table.add_row([
        '服装鞋帽', '800', '950', '1,100', '1,400'
    ])
    table.add_summary_row([
        Cell(content='总计', align=Align.CENTER),
        Cell(content='2,000', align=Align.RIGHT),
        Cell(content='2,300', align=Align.RIGHT),
        Cell(content='2,600', align=Align.RIGHT),
        Cell(content='3,200', align=Align.RIGHT),
    ])
    table.add_row([
        Cell(content='年度合计: 10,100 万元', col_span=5, align=Align.RIGHT),
    ])

    print(table())
    print()


def demo_narrow_column_fix():
    print("=" * 60)
    print("16. 窄列宽字符显示修复")
    print("=" * 60)

    print("--- max_width = 1 时的显示 ---")
    table1 = TextTable(
        columns=[
            Column(header='状态', max_width=1, align=Align.CENTER),
            Column(header='说明', align=Align.LEFT),
        ],
        border_style=BorderStyle.NORMAL
    )

    test_cases = [
        ('✓', '复选框 emoji'),
        ('✅', '选中 emoji'),
        ('❌', '错误 emoji'),
        ('中', '单个汉字'),
        ('日', '单个日文'),
        ('한', '单个韩文'),
        ('A', '单个英文字母'),
    ]

    for value, desc in test_cases:
        table1.add_row([value, desc])

    print(table1())
    print()

    print("--- max_width = 2 时的显示 ---")
    table2 = TextTable(
        columns=[
            Column(header='标识', max_width=2, align=Align.CENTER),
            Column(header='内容', align=Align.LEFT),
        ],
        border_style=BorderStyle.NORMAL
    )

    test_cases2 = [
        ('中文', '两个汉字'),
        ('日本', '两个日文'),
        ('한국', '两个韩文'),
        ('AB', '两个字母'),
        ('🔥🔥', '两个 emoji'),
        ('你好世界', '四个汉字 (被截断)'),
    ]

    for value, desc in test_cases2:
        table2.add_row([value, desc])

    print(table2())
    print()


def demo_theme():
    print("=" * 60)
    print("17. 表格主题系统")
    print("=" * 60)

    data = [
        ['1001', '张三', '高级工程师', '12,000'],
        ['1002', '李四', '产品经理', '10,000'],
        ['1003', '王五', '设计师', '9,500'],
    ]

    for theme_name in ['default', 'dark', 'light', 'colorful']:
        print(f"--- 主题: {theme_name} ---")
        table = TextTable(
            columns=[
                Column(header='工号', align=Align.CENTER, weight=0),
                Column(header='姓名', align=Align.CENTER, weight=0),
                Column(header='职位', align=Align.LEFT, weight=1),
                Column(header='月薪', align=Align.RIGHT, weight=0),
            ],
            border_style=BorderStyle.NORMAL,
            theme=theme_name,
        )
        for row in data:
            table.add_row(row)
        table.add_summary_row([
            Cell(content='合计', align=Align.CENTER),
            Cell(content='3人', align=Align.CENTER),
            Cell(content='--', align=Align.CENTER),
            Cell(content='31,500', align=Align.RIGHT),
        ])
        print(table())
        print()

    print("--- 自定义主题 (Cell/Column 级别样式) ---")
    table = TextTable(
        columns=[
            Column(header='状态', align=Align.CENTER, style='\x1b[1;36m'),
            Column(header='服务', align=Align.LEFT),
            Column(header='数值', align=Align.RIGHT, style='\x1b[33m'),
        ],
        border_style=BorderStyle.NORMAL,
        theme=Theme(
            header_style='\x1b[1;37;44m',
            summary_style='\x1b[1;33m',
            border_style='\x1b[90m',
        ),
    )
    table.add_row([
        Cell(content='OK', style='\x1b[32m'),
        'api-gateway',
        Cell(content='99.9%', style='\x1b[32m'),
    ])
    table.add_row([
        Cell(content='WARN', style='\x1b[33m'),
        'auth-service',
        Cell(content='85.2%', style='\x1b[33m'),
    ])
    table.add_row([
        Cell(content='ERR', style='\x1b[31m\x1b[1m'),
        'db-replica',
        Cell(content='12.3%', style='\x1b[31m\x1b[1m'),
    ])
    print(table())
    print()


def demo_auto_terminal_width():
    print("=" * 60)
    print("18. 终端宽度自适应")
    print("=" * 60)

    tw = get_terminal_width()
    print(f"当前终端宽度: {tw} 字符")
    print()

    table = TextTable(
        columns=[
            Column(header='ID', align=Align.CENTER, weight=0, min_width=4),
            Column(header='服务名', align=Align.LEFT, weight=0, min_width=6),
            Column(header='状态', align=Align.CENTER, weight=0, min_width=6),
            Column(header='描述', align=Align.LEFT, weight=3, min_width=10),
            Column(header='负责人', align=Align.CENTER, weight=0, min_width=6),
        ],
        border_style=BorderStyle.NORMAL,
        max_table_width=60,
    )

    rows = [
        ['001', 'user-service', color('正常', ANSI.GREEN), '用户注册登录管理，OAuth2认证集成，权限控制', '张三'],
        ['002', 'order-service', color('警告', ANSI.YELLOW), '订单处理与支付，库存联动，物流跟踪', '李四'],
        ['003', 'notify-service', color('正常', ANSI.GREEN), '消息推送服务，短信邮件站内信统一管理', '王五'],
        ['004', 'report-service', color('错误', ANSI.RED, ANSI.BOLD), '报表生成与导出，定时任务调度，数据聚合', '赵六'],
    ]
    for row in rows:
        table.add_row(row)

    output = table()
    print(output)
    first_line = output.split('\n')[0]
    print(f"\n表格实际宽度: {get_text_width(first_line)} 字符 (限制: 60)")
    print()

    print("--- 对比: 不同宽度限制下的效果 ---")
    for limit in [80, 60, 45]:
        table2 = TextTable(
            columns=[
                Column(header='ID', align=Align.CENTER, weight=0, min_width=3),
                Column(header='服务', align=Align.LEFT, weight=0, min_width=5),
                Column(header='状态', align=Align.CENTER, weight=0, min_width=4),
                Column(header='描述', align=Align.LEFT, weight=3, min_width=8),
                Column(header='人', align=Align.CENTER, weight=0, min_width=3),
            ],
            border_style=BorderStyle.NORMAL,
            max_table_width=limit,
        )
        for row in rows:
            table2.add_row(row)
        out = table2()
        fl = out.split('\n')[0]
        print(f"  限制 {limit} -> 实际 {get_text_width(fl)} 字符")
    print()


def demo_complex_span():
    print("=" * 60)
    print("19. 复杂合并单元格 (多级表头+分组+合计)")
    print("=" * 60)

    table = TextTable(
        border_style=BorderStyle.NORMAL,
        header=False,
    )

    table.add_row([
        Cell(content='', col_span=1),
        Cell(content='上半年', col_span=2, align=Align.CENTER),
        Cell(content='下半年', col_span=2, align=Align.CENTER),
    ])
    table.add_row([
        Cell(content='部门', align=Align.CENTER),
        Cell(content='Q1', align=Align.CENTER),
        Cell(content='Q2', align=Align.CENTER),
        Cell(content='Q3', align=Align.CENTER),
        Cell(content='Q4', align=Align.CENTER),
    ])

    table.add_group_row([
        Cell(content='技术部门', col_span=5, align=Align.LEFT),
    ])
    table.add_row(['研发组', '120', '135', '150', '180'])
    table.add_row(['测试组', '80', '95', '110', '140'])

    table.add_group_row([
        Cell(content='市场部门', col_span=5, align=Align.LEFT),
    ])
    table.add_row(['销售组', '200', '220', '250', '300'])
    table.add_row(['运营组', '60', '65', '70', '90'])

    table.add_summary_row([
        Cell(content='合计', align=Align.CENTER),
        Cell(content='460', align=Align.RIGHT, col_span=2),
        Cell(content='780', align=Align.RIGHT, col_span=2),
    ])
    table.add_summary_row([
        Cell(content='年度总计: 1,240 万元', col_span=5, align=Align.RIGHT),
    ])

    print(table())
    print("特点:")
    print("  - 多级表头: 上半年(Q1+Q2) / 下半年(Q3+Q4)")
    print("  - 分组行: 技术部门 / 市场部门 (加粗显示)")
    print("  - 合计行: 跨列汇总 (高亮显示)")
    print("  - 跨列边框自然，无多余分割线")
    print()


def demo_plain_export():
    print("=" * 60)
    print("20. 纯文本导出 (去除 ANSI 控制码)")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='状态', align=Align.CENTER),
            Column(header='服务', align=Align.LEFT),
            Column(header='CPU', align=Align.RIGHT),
            Column(header='备注', align=Align.LEFT, max_width=15),
        ],
        border_style=BorderStyle.NORMAL,
        theme='dark',
        max_table_width=55,
    )

    table.add_row([
        color('运行中', ANSI.GREEN, ANSI.BOLD),
        color('api-gateway', ANSI.CYAN),
        '45%',
        '正常运行中，无异常告警',
    ])
    table.add_row([
        color('警告', ANSI.YELLOW, ANSI.BOLD),
        color('cache-svc', ANSI.CYAN),
        color('78%', ANSI.RED),
        color('接近内存上限', ANSI.YELLOW),
    ])
    table.add_row([
        color('错误', ANSI.RED, ANSI.BOLD),
        color('db-primary', ANSI.CYAN),
        color('92%', ANSI.RED, ANSI.BOLD),
        '需要立即扩容处理',
    ])
    table.add_summary_row([
        Cell(content='3项', align=Align.CENTER),
        Cell(content='--', align=Align.CENTER),
        Cell(content='--', align=Align.CENTER),
        Cell(content='1正常 1警告 1错误', align=Align.LEFT),
    ])

    print("--- 彩色模式 (终端显示) ---")
    colored = table()
    print(colored)
    print()

    print("--- 纯文本模式 (去除所有 ANSI) ---")
    plain = table.render_plain()
    print(plain)
    print()

    print("--- 验证: 两种模式宽度一致 ---")
    c_lines = colored.split('\n')
    p_lines = plain.split('\n')
    all_match = True
    for i, (cl, pl) in enumerate(zip(c_lines, p_lines)):
        cw = get_text_width(cl)
        pw = get_text_width(pl)
        if cw != pw:
            all_match = False
            print(f"  行{i}: 彩色={cw}, 纯文本={pw} ❌")
    if all_match:
        print("  ✅ 所有行宽度一致!")
    print()

    print("--- plain=True 构造参数 ---")
    table_plain = TextTable(
        columns=['状态', '服务', 'CPU'],
        border_style=BorderStyle.NORMAL,
        plain=True,
    )
    table_plain.add_row([
        color('运行中', ANSI.GREEN, ANSI.BOLD),
        color('api', ANSI.CYAN),
        '45%',
    ])
    table_plain.add_row([
        color('错误', ANSI.RED),
        color('db', ANSI.CYAN),
        '92%',
    ])
    print(table_plain())
    print("说明: plain=True 时所有 ANSI 控制码被移除")
    print("      表格宽度、换行、省略号与彩色版完全一致")
    print()


def demo_color_truncate_safe():
    print("=" * 60)
    print("21. 彩色文本截断安全性")
    print("=" * 60)

    print("--- 截断带颜色的长文本 ---")
    table = TextTable(
        columns=[
            Column(header='ID', align=Align.CENTER, max_width=4),
            Column(header='描述 (max 12)', max_width=12, overflow=Overflow.TRUNCATE),
            Column(header='状态', align=Align.CENTER),
        ],
        border_style=BorderStyle.NORMAL,
    )
    table.add_row([
        '001',
        color('这是一段红色的长文本描述内容', ANSI.RED),
        color('正常', ANSI.GREEN),
    ])
    table.add_row([
        '002',
        color('蓝色加粗的重要通知消息', ANSI.BLUE, ANSI.BOLD),
        color('警告', ANSI.YELLOW),
    ])
    table.add_row([
        '003',
        color('绿色成功信息', ANSI.GREEN),
        color('错误', ANSI.RED),
    ])

    output = table()
    print(output)

    print("\n验证: 截断后颜色不会泄漏到边框")
    clean = strip_ansi(output)
    for i, (orig, cln) in enumerate(zip(output.split('\n'), clean.split('\n'))):
        print(f"  行{i}: 宽度={get_text_width(orig)} (纯净文本: '{cln[:40]}...')")
    print()


def main():
    print("\n" + "#" * 60)
    print("# 文本表格渲染引擎 - 完整演示 (v3)")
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
    demo_ansi_colors()
    demo_table_width_limit()
    demo_improved_span_border()
    demo_narrow_column_fix()
    demo_theme()
    demo_auto_terminal_width()
    demo_complex_span()
    demo_plain_export()
    demo_color_truncate_safe()

    print("=" * 60)
    print("所有演示完成!")
    print("=" * 60)


if __name__ == '__main__':
    main()
