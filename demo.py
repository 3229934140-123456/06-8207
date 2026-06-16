import sys
import os

if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        os.environ['PYTHONIOENCODING'] = 'utf-8'

from table_renderer import (
    TextTable, Column, Cell, Theme, RowLayout, LayoutPreview,
    Align, VAlign, BorderStyle, Overflow, RowType,
    get_char_width, get_text_width, pad_text, wrap_text, truncate_text, strip_ansi,
    get_terminal_width, get_terminal_height,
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
    table.add_row(['赵六', 42, '数据科学家', '深圳'])
    print(table())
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
    table.add_row(['机械键盘', 499, 1, 499])
    table.add_row(['显示器', 2999, 2, 5998])
    print(table())
    print()


def demo_wide_chars():
    print("=" * 60)
    print("3. 宽字符处理 (中日韩字符宽度正确计算)")
    print("=" * 60)
    table = TextTable(columns=['英文', '中文', '日文', '韩文'])
    table.add_row(['Hello', '你好世界', 'こんにちは', '안녕하세요'])
    table.add_row(['Table', '表格渲染', 'テーブル', '테이블'])
    table.add_row(['ABC', '测试数据', 'テスト', '테스트'])
    print(table())
    print("\n验证字符宽度计算:")
    for s in ['Hello', '你好世界', 'こんにちは', '안녕하세요']:
        print(f"  '{s}' -> 字符数: {len(s)}, 显示宽度: {get_text_width(s)}")
    print()


def demo_wrap_and_truncate():
    print("=" * 60)
    print("4. 文本换行与截断")
    print("=" * 60)

    print("--- 自动换行 (Wrap) ---")
    table1 = TextTable(columns=[
        Column(header='ID', max_width=5, align=Align.CENTER),
        Column(header='描述', max_width=30, overflow=Overflow.WRAP),
        Column(header='备注', max_width=20, overflow=Overflow.WRAP),
    ])
    table1.add_row([1, '这是一段非常长的描述文本，需要在单元格内自动换行显示才能完整展示所有内容。', '常规项目'])
    table1.add_row([2, 'Short text', 'Another long text that needs wrapping here'])
    table1.add_row([3, '包含\n换行符\n的文本', '支持原始换行'])
    print(table1())

    print("\n--- 截断显示 (Truncate) ---")
    table2 = TextTable(columns=[
        Column(header='ID', max_width=5, align=Align.CENTER),
        Column(header='描述', max_width=20, overflow=Overflow.TRUNCATE),
        Column(header='备注', max_width=15, overflow=Overflow.TRUNCATE),
    ])
    table2.add_row([1, '这是一段非常长的描述文本，需要被截断显示。', '这也是一段很长的备注'])
    table2.add_row([2, 'Short text', 'Short note'])
    print(table2())
    print()


def demo_valign():
    print("=" * 60)
    print("5. 垂直对齐 (上/中/下)")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='顶部对齐', valign=VAlign.TOP, max_width=15),
        Column(header='居中对齐', valign=VAlign.MIDDLE, max_width=15),
        Column(header='底部对齐', valign=VAlign.BOTTOM, max_width=15),
    ], padding=1)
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
    for style, name in [(BorderStyle.ASCII, 'ASCII'), (BorderStyle.NORMAL, 'Unicode'), (BorderStyle.THICK, '粗线'), (BorderStyle.DOUBLE, '双线'), (BorderStyle.ROUND, '圆角'), (BorderStyle.NONE, '无边框')]:
        print(f"--- {name} ---")
        t = TextTable(columns=['A', 'B', 'C'], border_style=style)
        t.add_row([1, 2, 3])
        t.add_row([4, 5, 6])
        print(t())
        print()


def demo_cell_span():
    print("=" * 60)
    print("7. 合并单元格 (col_span)")
    print("=" * 60)
    table = TextTable(columns=['季度', '产品A', '产品B', '产品C', '合计'])
    table.add_row([Cell(content='Q1 2024', align=Align.CENTER), Cell(content=100, align=Align.RIGHT), Cell(content=150, align=Align.RIGHT), Cell(content=80, align=Align.RIGHT), Cell(content=330, align=Align.RIGHT)])
    table.add_row([Cell(content='Q2 2024', align=Align.CENTER), Cell(content=120, align=Align.RIGHT), Cell(content=180, align=Align.RIGHT), Cell(content=90, align=Align.RIGHT), Cell(content=390, align=Align.RIGHT)])
    table.add_summary_row([Cell(content='合计', align=Align.CENTER), Cell(content='220', align=Align.RIGHT), Cell(content='330', align=Align.RIGHT), Cell(content='170', align=Align.RIGHT), Cell(content='720', align=Align.RIGHT)])
    print(table())
    print()


def demo_merged_header():
    print("=" * 60)
    print("8. 复杂合并表头")
    print("=" * 60)
    table = TextTable(border_style=BorderStyle.NORMAL, header=False)
    table.add_row([Cell(content='', col_span=1), Cell(content='2024年度销售数据', col_span=4, align=Align.CENTER)])
    table.add_row([Cell(content='产品类别', align=Align.CENTER), Cell(content='Q1', align=Align.CENTER), Cell(content='Q2', align=Align.CENTER), Cell(content='Q3', align=Align.CENTER), Cell(content='Q4', align=Align.CENTER)])
    table.add_row(['电子产品', '1,200', '1,350', '1,500', '1,800'])
    table.add_row(['服装鞋帽', '800', '950', '1,100', '1,400'])
    table.add_row(['食品饮料', '600', '650', '700', '900'])
    table.add_summary_row([Cell(content='总计', align=Align.CENTER), Cell(content='2,600', align=Align.RIGHT, col_span=4)])
    print(table())
    print()


def demo_multiline_content():
    print("=" * 60)
    print("9. 多行内容与各种配置组合")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='项目', align=Align.LEFT, max_width=12),
        Column(header='详细说明', align=Align.LEFT, max_width=35, overflow=Overflow.WRAP),
        Column(header='状态', align=Align.CENTER, max_width=10),
        Column(header='进度', align=Align.RIGHT, max_width=8),
    ], row_separator=True)
    table.add_row(['需求分析', '收集用户需求，进行竞品分析，输出需求文档和原型设计。', '已完成', '100%'])
    table.add_row(['系统设计', '架构设计、数据库设计、API接口设计、技术选型。\n需要考虑高并发和可扩展性。', '进行中', '65%'])
    table.add_row(['开发实现', '前后端开发、单元测试、集成测试、代码审查。这个阶段时间最长，任务最多。', '待开始', '0%'])
    print(table())
    print()


def demo_options():
    print("=" * 60)
    print("10. 其他选项")
    print("=" * 60)
    print("--- 无列分隔符 ---")
    t1 = TextTable(columns=['Name', 'Value', 'Note'], column_separator=False)
    t1.add_row(['config1', 'true', 'enabled'])
    t1.add_row(['config2', 'false', 'disabled'])
    print(t1())
    print()
    print("--- 行间分隔符 ---")
    t2 = TextTable(columns=['步骤', '操作', '说明'], border_style=BorderStyle.ASCII, row_separator=True)
    t2.add_row(['1', '安装依赖', 'pip install -r requirements.txt'])
    t2.add_row(['2', '配置环境', '复制 .env.example 为 .env 并修改'])
    t2.add_row(['3', '启动服务', 'python app.py'])
    print(t2())
    print()


def demo_ansi_colors():
    print("=" * 60)
    print("11. ANSI 颜色与终端控制码支持")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='状态', align=Align.CENTER, max_width=10),
        Column(header='服务名称'),
        Column(header='CPU', align=Align.RIGHT, max_width=8),
        Column(header='内存', align=Align.RIGHT, max_width=8),
        Column(header='备注', max_width=20),
    ])
    table.add_row([color('运行中', ANSI.GREEN, ANSI.BOLD), color('web-server', ANSI.CYAN), color('45%', ANSI.YELLOW), color('2.1GB', ANSI.YELLOW), '正常运行中'])
    table.add_row([color('警告', ANSI.YELLOW, ANSI.BOLD), color('cache-service', ANSI.CYAN), color('78%', ANSI.RED), color('4.5GB', ANSI.RED), color('接近内存上限', ANSI.YELLOW)])
    table.add_row([color('错误', ANSI.RED, ANSI.BOLD), color('db-primary', ANSI.CYAN), color('92%', ANSI.RED, ANSI.BOLD), color('7.8GB', ANSI.RED, ANSI.BOLD), color('需要立即扩容', ANSI.RED, ANSI.BOLD)])
    table.add_row([color('已停止', ANSI.DIM), color('batch-worker', ANSI.DIM), color('0%', ANSI.DIM), color('0MB', ANSI.DIM), color('已下线维护', ANSI.DIM)])
    print(table())
    print()


def demo_table_width_limit():
    print("=" * 60)
    print("12. 全局表格宽度控制")
    print("=" * 60)
    data = [
        ['1001', '张三', '高级软件工程师', '负责核心模块开发，系统架构设计，技术方案评审', '研发部', '已入职'],
        ['1002', '李四', '产品经理', '负责产品需求分析，用户调研，产品规划，项目管理', '产品部', '已入职'],
        ['1003', '王五', 'UI/UX 设计师', '负责产品界面设计，用户体验优化，视觉规范制定', '设计部', '休假中'],
    ]
    for max_w in [80, 60, 50]:
        print(f"--- 限制最大 {max_w} 列 ---")
        table = TextTable(columns=[
            Column(header='工号', align=Align.CENTER, weight=0, min_width=4),
            Column(header='姓名', align=Align.CENTER, weight=0, min_width=4),
            Column(header='职位', weight=1, min_width=8),
            Column(header='职责描述', weight=3, min_width=10),
            Column(header='部门', weight=1, min_width=4),
            Column(header='状态', align=Align.CENTER, weight=0, min_width=4),
        ], max_table_width=max_w)
        for row in data:
            table.add_row(row)
        output = table()
        print(output)
        fl = output.split('\n')[0]
        print(f"实际宽度: {get_text_width(fl)} (限制: {max_w})")
        print()


def demo_theme():
    print("=" * 60)
    print("13. 表格主题系统")
    print("=" * 60)
    data = [['1001', '张三', '高级工程师', '12,000'], ['1002', '李四', '产品经理', '10,000'], ['1003', '王五', '设计师', '9,500']]
    for theme_name in ['default', 'dark', 'light', 'colorful']:
        print(f"--- 主题: {theme_name} ---")
        table = TextTable(columns=[
            Column(header='工号', align=Align.CENTER, weight=0),
            Column(header='姓名', align=Align.CENTER, weight=0),
            Column(header='职位', weight=1),
            Column(header='月薪', align=Align.RIGHT, weight=0),
        ], theme=theme_name)
        for row in data:
            table.add_row(row)
        table.add_summary_row([Cell(content='合计', align=Align.CENTER), Cell(content='3人', align=Align.CENTER), Cell(content='--', align=Align.CENTER), Cell(content='31,500', align=Align.RIGHT)])
        print(table())
        print()


def demo_plain_export():
    print("=" * 60)
    print("14. 纯文本导出")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='状态', align=Align.CENTER),
        Column(header='服务'),
        Column(header='CPU', align=Align.RIGHT),
        Column(header='备注', max_width=15),
    ], theme='dark', max_table_width=55)
    table.add_row([color('运行中', ANSI.GREEN, ANSI.BOLD), color('api-gateway', ANSI.CYAN), '45%', '正常运行中，无异常告警'])
    table.add_row([color('警告', ANSI.YELLOW, ANSI.BOLD), color('cache-svc', ANSI.CYAN), color('78%', ANSI.RED), color('接近内存上限', ANSI.YELLOW)])
    table.add_row([color('错误', ANSI.RED, ANSI.BOLD), color('db-primary', ANSI.CYAN), color('92%', ANSI.RED, ANSI.BOLD), '需要立即扩容处理'])
    print("--- 彩色模式 ---")
    colored = table()
    print(colored)
    print()
    print("--- 纯文本模式 ---")
    print(table.render_plain())
    print()


def demo_narrow_column():
    print("=" * 60)
    print("15. 窄列宽字符显示修复")
    print("=" * 60)
    table = TextTable(columns=[
        Column(header='状态', max_width=1, align=Align.CENTER),
        Column(header='说明'),
    ])
    for val, desc in [('✓', '复选框'), ('✅', '选中'), ('❌', '错误'), ('中', '汉字'), ('A', '字母')]:
        table.add_row([val, desc])
    print(table())
    print()


def demo_layout_preview():
    print("=" * 60)
    print("16. 布局预览 (compute_layout)")
    print("=" * 60)

    table = TextTable(columns=[
        Column(header='ID', align=Align.CENTER, weight=0, min_width=4),
        Column(header='服务名', weight=0, min_width=6),
        Column(header='描述', weight=3, min_width=10),
        Column(header='状态', align=Align.CENTER, weight=0, min_width=6),
    ], max_table_width=65)

    rows = [
        ['001', 'user-service', '用户注册登录管理，OAuth2认证集成，权限控制与角色管理', '运行中'],
        ['002', 'order-service', '订单处理与支付，库存联动，物流跟踪，退款售后', '警告'],
        ['003', 'notify-service', '消息推送服务，短信邮件站内信统一管理', '运行中'],
        ['004', 'report-service', '报表生成与导出，定时任务调度，数据聚合分析', '错误'],
    ]
    for row in rows:
        table.add_row(row)

    layout = table.compute_layout()

    print("--- 布局预览信息 ---")
    print(f"总宽度: {layout.total_width} 字符")
    print(f"总高度: {layout.total_height} 行")
    print(f"列宽:   {layout.column_widths}")
    print(f"是否换行: {layout.has_wrap}")
    print(f"是否截断: {layout.has_truncate}")
    print(f"是否适合当前终端: {layout.fits_terminal}")
    print(f"是否适合80列: {layout.fits_width(80)}")
    print(f"是否适合50列: {layout.fits_width(50)}")
    print(f"是否适合30行: {layout.fits_height(30)}")

    print("\n--- 逐行信息 ---")
    for i, rl in enumerate(layout.row_layouts):
        flags = []
        if rl.has_wrap:
            flags.append('换行')
        if rl.has_truncate:
            flags.append('截断')
        flag_str = ','.join(flags) if flags else '无溢出'
        print(f"  行{i}: 类型={rl.row_type:8s} 高度={rl.height} [{flag_str}]")

    print("\n--- 实际渲染 ---")
    print(table())

    print("\n--- 根据布局判断切换紧凑模式 ---")
    if not layout.fits_width(65):
        print("  表格超出65列，建议使用紧凑模式!")
    else:
        print("  ✅ 表格宽度在65列以内")
    if layout.has_wrap:
        print("  ⚠ 有列发生换行，可能影响阅读体验")
    if layout.has_truncate:
        print("  ⚠ 有列发生截断，内容可能丢失")
    print()


def demo_pagination():
    print("=" * 60)
    print("17. 分页渲染 (固定表头+页码)")
    print("=" * 60)

    table = TextTable(
        columns=[
            Column(header='序号', align=Align.CENTER, weight=0, min_width=4),
            Column(header='服务名称', weight=0, min_width=12),
            Column(header='状态', align=Align.CENTER, weight=0, min_width=8),
            Column(header='描述', weight=2, min_width=15),
        ],
        theme='dark',
        header=False,
    )

    table.add_row([Cell(content='', col_span=1), Cell(content='服务监控报表', col_span=3, align=Align.CENTER)])

    services = [
        ('001', 'user-service', color('正常', ANSI.GREEN), '用户注册登录管理，OAuth2认证集成'),
        ('002', 'order-service', color('正常', ANSI.GREEN), '订单处理与支付，库存联动管理'),
        ('003', 'notify-service', color('警告', ANSI.YELLOW), '消息推送服务，短信邮件站内信'),
        ('004', 'report-service', color('错误', ANSI.RED, ANSI.BOLD), '报表生成与导出，定时任务调度'),
        ('005', 'auth-service', color('正常', ANSI.GREEN), '认证授权服务，JWT令牌管理'),
        ('006', 'cache-service', color('警告', ANSI.YELLOW), '缓存服务，Redis集群管理'),
        ('007', 'search-service', color('正常', ANSI.GREEN), '全文检索服务，Elasticsearch'),
        ('008', 'mq-service', color('正常', ANSI.GREEN), '消息队列服务，异步任务处理'),
        ('009', 'file-service', color('正常', ANSI.GREEN), '文件存储服务，对象存储管理'),
        ('010', 'log-service', color('正常', ANSI.GREEN), '日志收集服务，ELK日志分析'),
        ('011', 'monitor-service', color('正常', ANSI.GREEN), '监控告警服务，指标采集与通知'),
        ('012', 'config-service', color('正常', ANSI.GREEN), '配置中心，动态配置管理'),
    ]
    for row in services:
        table.add_row(row)

    table.add_summary_row([
        Cell(content='合计', align=Align.CENTER),
        Cell(content='12项', align=Align.CENTER),
        Cell(content='--', align=Align.CENTER),
        Cell(content='8正常 2警告 1错误 1未知', align=Align.LEFT),
    ])

    print(f"--- 分页渲染 (每页8行) ---")
    pages = table.render_paginated(page_height=8, show_page_number=True)
    for i, page in enumerate(pages):
        print(f"\n>>> 第 {i+1}/{len(pages)} 页 <<<")
        print(page)
        print()

    print("--- 分页渲染 (每页15行，更多空间) ---")
    pages2 = table.render_paginated(page_height=15, show_page_number=True)
    print(f"共 {len(pages2)} 页")
    for i, page in enumerate(pages2):
        print(f"\n>>> 第 {i+1}/{len(pages2)} 页 <<<")
        print(page)
    print()


def demo_stable_span():
    print("=" * 60)
    print("18. 稳固跨列表头 (连续跨列+合计跨列)")
    print("=" * 60)

    table = TextTable(border_style=BorderStyle.NORMAL, header=False)

    table.add_row([
        Cell(content='部门', col_span=1, align=Align.CENTER),
        Cell(content='上半年', col_span=2, align=Align.CENTER),
        Cell(content='下半年', col_span=2, align=Align.CENTER),
    ])
    table.add_row([
        Cell(content='', align=Align.CENTER),
        Cell(content='Q1', align=Align.CENTER),
        Cell(content='Q2', align=Align.CENTER),
        Cell(content='Q3', align=Align.CENTER),
        Cell(content='Q4', align=Align.CENTER),
    ])

    table.add_group_row([Cell(content='研发中心', col_span=5, align=Align.LEFT)])
    table.add_row(['前端组', '120', '135', '150', '180'])
    table.add_row(['后端组', '200', '220', '250', '300'])
    table.add_row(['测试组', '80', '95', '110', '140'])

    table.add_group_row([Cell(content='产品中心', col_span=5, align=Align.LEFT)])
    table.add_row(['产品组', '60', '65', '70', '90'])
    table.add_row(['设计组', '50', '55', '60', '75'])

    table.add_summary_row([
        Cell(content='上半年合计', align=Align.CENTER),
        Cell(content='820', align=Align.RIGHT, col_span=2),
        Cell(content='', align=Align.CENTER),
        Cell(content='', align=Align.CENTER),
    ])
    table.add_summary_row([
        Cell(content='全年总计: 2,090 万元', col_span=5, align=Align.RIGHT),
    ])

    output = table()
    print(output)

    clean = strip_ansi(output)
    print("\n--- 验证跨列内容完整性 ---")
    checks = [
        ('上半年', '上半年跨列标题'),
        ('下半年', '下半年跨列标题'),
        ('Q1', 'Q1 季度列'),
        ('Q2', 'Q2 季度列'),
        ('Q3', 'Q3 季度列'),
        ('Q4', 'Q4 季度列'),
        ('820', '上半年合计'),
        ('2,090', '全年总计'),
    ]
    all_ok = True
    for text, desc in checks:
        ok = text in clean
        if not ok:
            all_ok = False
        print(f"  {'✅' if ok else '❌'} {desc}: '{text}' {'存在' if ok else '缺失!'}")

    print(f"\n  整体结果: {'全部通过 ✅' if all_ok else '存在问题 ❌'}")
    print()


def demo_color_isolation():
    print("=" * 60)
    print("19. 彩色文本颜色隔离")
    print("=" * 60)

    print("--- 截断场景: 红色长文本被截断后颜色不泄漏 ---")
    table = TextTable(columns=[
        Column(header='ID', align=Align.CENTER, max_width=4),
        Column(header='描述 (max 10)', max_width=10, overflow=Overflow.TRUNCATE),
        Column(header='状态', align=Align.CENTER, max_width=6),
    ], border_style=BorderStyle.NORMAL)

    table.add_row([
        '001',
        color('红色长文本描述内容截断测试', ANSI.RED, ANSI.BOLD),
        color('正常', ANSI.GREEN),
    ])
    table.add_row([
        '002',
        color('蓝色加粗文本截断', ANSI.BLUE, ANSI.BOLD),
        color('警告', ANSI.YELLOW),
    ])
    table.add_row([
        '003',
        color('绿色信息', ANSI.GREEN),
        color('错误', ANSI.RED),
    ])

    output = table()
    print(output)

    print("\n--- 验证颜色隔离 ---")
    clean = strip_ansi(output)
    lines = output.split('\n')
    clean_lines = clean.split('\n')
    all_consistent = True
    for i, (ol, cl) in enumerate(zip(lines, clean_lines)):
        ow = get_text_width(ol)
        cw = get_text_width(cl)
        if ow != cw:
            all_consistent = False
            print(f"  ❌ 行{i}: 有色宽度={ow}, 纯文本宽度={cw}")
    if all_consistent:
        print("  ✅ 所有行宽高一致，颜色不泄漏")

    print("\n--- 换行场景: 彩色文本换行后每段颜色独立 ---")
    table2 = TextTable(columns=[
        Column(header='ID', align=Align.CENTER, max_width=4),
        Column(header='描述 (max 10)', max_width=10, overflow=Overflow.WRAP),
        Column(header='状态', align=Align.CENTER, max_width=6),
    ])
    table2.add_row([
        '001',
        color('红色文本换行显示测试内容', ANSI.RED),
        color('OK', ANSI.GREEN),
    ])
    table2.add_row([
        '002',
        color('蓝色加粗换行文本', ANSI.BLUE, ANSI.BOLD),
        color('WARN', ANSI.YELLOW),
    ])
    output2 = table2()
    print(output2)

    clean2 = strip_ansi(output2)
    lines2 = output2.split('\n')
    clean_lines2 = clean2.split('\n')
    all_ok2 = True
    for i, (ol, cl) in enumerate(zip(lines2, clean_lines2)):
        if get_text_width(ol) != get_text_width(cl):
            all_ok2 = False
    if all_ok2:
        print("  ✅ 换行场景颜色隔离正常")
    print()


def main():
    print("\n" + "#" * 60)
    print("# 文本表格渲染引擎 - 完整演示 (v4)")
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

    print("=" * 60)
    print("所有演示完成!")
    print("=" * 60)


if __name__ == '__main__':
    main()
