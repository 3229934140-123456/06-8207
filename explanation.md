# 文本表格渲染引擎 - 技术说明

## 一、整体架构

本引擎由以下核心部分组成：

- **枚举类**：`Align`（水平对齐）、`VAlign`（垂直对齐）、`BorderStyle`（边框样式）、`Overflow`（溢出处理）
- **数据类**：`Cell`（单元格）、`Column`（列配置）
- **工具函数**：字符宽度计算、文本填充、文本换行、文本截断
- **主类 `TextTable`**：表格渲染核心

---

## 二、核心算法详解

### 1. 列宽自动计算原理

**核心方法**：`TextTable._compute_column_widths()` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L375-L428)

**算法流程**：

```
初始化 widths 数组为全 0

步骤1: 处理表头
  对每一列：
    如果列有 header，取 header 文本宽度与当前 widths[i] 取较大值
    如果列设置了 min_width，与当前 widths[i] 取较大值

步骤2: 遍历所有数据行
  对每一行：
    使用 offset 指针遍历单元格（处理 col_span）
    情况 A：单元格不跨列（col_span=1）
      获取该单元格的最大宽度限制（cell_max）
      将文本按 cell_max 处理成多行
      对每行计算显示宽度，更新 widths[start_col] 为最大值
    情况 B：单元格跨多列（col_span>1）
      计算当前跨列区域的有效显示宽度 effective_width
        = sum(widths[start_col..end_col] + (span-1) * (1 + 2*padding)
      获取单元格最大宽度限制
      将文本处理成多行，取最宽行的宽度 max_line_width
      如果 max_line_width > effective_width：
        计算需要增加的总宽度 extra
        将 extra 平均分配到各列，余数逐个分配
          per_col = extra // span
          remainder = extra % span
          每列增加 per_col，前 remainder 列各多 1

步骤3: 应用 max_width 上限约束
  对每一列：
    如果列设置了 max_width 且 widths[i] > max_width：
      widths[i] = max_width

最终返回 widths 数组
```

**关键设计**：

- 使用 `unicodedata.east_asian_width(ch)` 判断宽字符，确保中日韩字符按 2 个宽度计算
- 跨列单元格会迫使被平均分配额外宽度
- `min_width 保证最小宽度，`max_width` 限制最大宽度

---

### 2. 文本换行机制

当列设定了最大宽度时的换行处理

**核心函数**：`wrap_text(text, max_width)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L96-L124)

**算法**：

```
输入: text（原始文本, max_width（最大显示宽度）

1. 将制表符展开为空格（expandtabs）
2. 按原始换行符 \n 分割为逻辑行
3. 对每个逻辑行：
   current = ''
   current_width = 0
   对每个字符 ch：
     计算 ch_width = get_char_width(ch)
     如果 current_width + ch_width > max_width：
       如果 current 非空：
         将 current 作为一行输出
         current = ch, current_width = ch_width
       否则（单个字符就超过 max_width）：
         输出 max_width 个空格占位
         current = '', current_width = 0
     否则：
       current += ch
       current_width += ch_width
   将最后的 current 输出
```

**处理效果**：

- 换行后单元格会变成多行，所在行的整体高度由该行所有单元格的最大行数决定。

---

### 3. 多行单元格垂直对齐

**核心方法**：`TextTable._render_row()` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L373-L456)

**算法**：

```
步骤1: 收集每个单元格的多行内容

步骤2: 确定行高 max_height = max(所有单元格的行数)

步骤3: 对每一行 line_idx in range(max_height)：
  对每个单元格：
    num_lines = 该单元格的实际行数
    根据 valign 计算 line_content_idx：
      TOP:    line_content_idx = line_idx
      MIDDLE: line_content_idx = line_idx - (max_height - num_lines) // 2
      BOTTOM: line_content_idx = line_idx - (max_height - num_lines)
    如果 0 <= line_content_idx < num_lines：
      取 lines[line_content_idx] 作为内容
    否则：
      用空字符串填充
```

**示例**：

```
单元格A(5行)  单元格B(2行)  单元格C(3行)  MIDDLE对齐
─────────    ────────    ─────────
行1        (空)         (空)
行2        行1         (空)
行3        行2         行1
行4        (空)         行2
行5        (空)         行3
```

---

### 4. 宽字符宽度计算

**核心函数**：`get_char_width(ch)` 和 `get_text_width(text)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L69-L78)

**Unicode 判定标准**：

使用 Python 标准库 `unicodedata.east_asian_width(ch) 返回值：

| 返回值 | 含义 | 宽度 |
|--------|------|------|
| `W` (Wide) | 宽字符（中日韩汉字、全角字符等） | 2 |
| `F` (Fullwidth) | 全角字符 | 2 |
| `Na` (Narrow) | 窄字符 | 1 |
| `H` (Halfwidth) | 半角字符 | 1 |
| `A` (Ambiguous) | 歧义字符 | 1 |
| `N` (Neutral) | 非东亚字符 | 1 |

此外还处理不可见格式字符（`unicodedata.category(ch) == 'Cf'`，宽度为 0。

**示例**：

```python
get_text_width('Hello')     # 5 (5个英文字符，每个宽度1)
get_text_width('你好世界')  # 8 (4个汉字，每个宽度2)
get_text_width('こんにちは') # 10 (5个日文假名，每个宽度2)
```

---

### 5. 边框样式选择机制

**核心数据**：`BORDERS` 字典 [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L35-L66)

**边框字符映射表：

```
每种样式定义了以下位置的字符：
  h  - 水平线
  v  - 垂直线
  tl - 左上角
  tr - 右上角
  bl - 左下角
  br - 右下角
  lt - 左 T 型
  rt - 右 T 型
  tt - 上 T 型
  bt - 下 T 型
  c  - 十字交叉

渲染横线 _render_hline()：
  根据 position (top/bottom/header/middle) 选择不同的边角字符
  每个列宽 + 2*padding 绘制 h 字符
  有列分隔符时使用中间用 T 型字符连接各段
  无列分隔符时直接拼接
```

**五种内置样式**：

| 样式 | 横线 | 竖线 | 特点 |
|--------|------|------|------|
| ASCII | `-` | `|` | 纯 ASCII 兼容 |
| NORMAL | `─` | `│` | 常规 Unicode 制表符 |
| THICK | `━` | `┃` | 粗线 |
| DOUBLE | `═` | `║` | 双线 |
| ROUND | `─` | `│` | 圆角边角 |

---

### 6. 对齐填充实现

**核心函数**：`pad_text(text, width, align, fillchar)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L81-L93)

**算法**：

```
输入: text, width（目标显示宽度), align, fillchar
text_width = get_text_width(text)

如果 text_width >= width：直接返回 text

pad = width - text_width

LEFT 对齐（Align.LEFT:
  return text + fillchar * pad

RIGHT 对齐（Align.RIGHT):
  return fillchar * pad + text

CENTER 对齐（Align.CENTER):
  left = pad // 2
  right = pad - left
  return fillchar * left + text + fillchar * right
```

**关键点**：

- 使用显示宽度而非字符数计算填充量，确保宽字符对齐
- 居中对齐时，左边少的填充字符，右边补 remainder（奇数时右边多一个字符）

**最终单元格渲染流程**：

```
渲染单元格内填充完成后，再加左右 padding（默认各 padding 空格：
  padded = ' ' * padding + pad_text(...) + ' ' * padding
```

---

## 三、使用示例

### 基础用法

```python
from table_renderer import TextTable, Column, Align, VAlign, BorderStyle

table = TextTable(
    columns=['姓名', '年龄', '城市'])
table.add_row(['张三', 28, '北京'])
table.add_row(['李四', 35, '上海'])
print(table())
```

### 高级配置

```python
table = TextTable(
    columns=[
        Column(header='产品', align=Align.LEFT, max_width=20),
        Column(header='价格', align=Align.RIGHT, overflow=Overflow.TRUNCATE),
    ],
    border_style=BorderStyle.THICK,
    row_separator=True
)
```

### 合并单元格

```python
table.add_row([
    Cell(content='标题', col_span=3, align=Align.CENTER)
])
```

---

## 四、新增功能详解（增强版）

### 7. ANSI 控制码处理

**问题**：终端中使用彩色文本时，ANSI 转义序列（如 `\x1b[31m`红色）会占用字符位置但不占用显示宽度，导致列宽计算错误、边框错位。

**解决方案**：

**核心函数**：`strip_ansi(text)` 和 `get_text_width(text)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L11-L87)

```python
ANSI_PATTERN = re.compile(r'\x1b\[[0-9;]*[A-Za-z]')

def strip_ansi(text: str) -> str:
    return ANSI_PATTERN.sub('', text)

def get_text_width(text: str) -> int:
    clean = strip_ansi(text)
    return sum(get_char_width(ch) for ch in clean)
```

**处理流程**：

1. **计算宽度时**：先调用 `strip_ansi()` 剥离所有 ANSI 控制码，再计算显示宽度
2. **文本换行时**：`wrap_text()` 逐字符处理，遇到 `\x1b` 开头的控制码时，完整保留但不计入宽度
3. **文本截断时**：`truncate_text()` 同理，保留控制码序列但不计入宽度
4. **渲染输出时**：控制码完整保留，终端会正确解析颜色/加粗效果

**关键实现细节**：

```
在 wrap_text 和 truncate_text 中：
  当遇到字符 ch == '\x1b' 时：
    向后查找直到找到命令结束字符（A-Z, a-z）
    将整个序列（如 '\x1b[31;1m'）完整添加到结果中
    不增加 current_width 计数
    继续处理后续普通字符
```

**使用示例**：

```python
RED = '\x1b[31m'
BOLD = '\x1b[1m'
RESET = '\x1b[0m'
text = RED + BOLD + '错误' + RESET
print(f"字符数: {len(text)}")      # 15 (含控制码)
print(f"显示宽度: {get_text_width(text)}")  # 2 (仅'错误')
```

---

### 8. 全局表格宽度控制与按权重压缩

**问题**：终端宽度有限时，长表格会超出屏幕或自动换行导致错位。

**解决方案**：新增 `max_table_width` 参数和列 `weight` 属性。

**新增属性**：

| 位置 | 属性 | 类型 | 说明 |
|------|------|------|------|
| `TextTable` | `max_table_width` | int | 表格最大总宽度（字符数） |
| `Column` | `weight` | int | 压缩权重，越大越先被压缩 |
| `Column` | `min_width` | int | 列最小宽度，压缩时不会小于此值 |

**核心方法**：`TextTable._compress_widths(widths)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L430-L494)

**压缩算法**：

```
输入: widths（各列自然宽度）
输出: 压缩后的 widths

1. 计算当前总宽度 = sum(widths) + 边框和 padding
2. 如果总宽度 <= max_table_width，直接返回
3. 计算 need_to_reduce = 总宽度 - max_table_width
4. 按优先级对列排序：
   priority = weight * 1000 + 列宽
   按 priority 降序排列（权重高、宽度大的列先压缩）
5. 多轮压缩直到 need_to_reduce == 0：
   轮次1：只压缩 overflow=WRAP 且宽度 > min_width 的列
   轮次2：如果仍需压缩，压缩所有宽度 > min_width 的列
   轮次3：如果仍需压缩，逐列减 1 直到最小宽度 1
```

**压缩优先级策略**：

- `weight=0` 的列（如 ID、状态码）**永远不被压缩**
- `weight` 越大，优先级越高，越先被压缩
- 相同 `weight` 时，宽度越大的列越先被压缩
- 只压缩设置了 `overflow=WRAP` 的列（可换行），避免截断重要信息

**使用示例**：

```python
table = TextTable(
    columns=[
        Column(header='工号', weight=0, min_width=4),    # 不压缩
        Column(header='姓名', weight=0, min_width=4),    # 不压缩
        Column(header='职位', weight=1, min_width=8),    # 低优先级
        Column(header='描述', weight=3, min_width=10),   # 高优先级，先压缩
    ],
    max_table_width=80  # 最多 80 字符
)
```

---

### 9. 增强型合并单元格边框

**问题**：跨列标题的上下边框中间会出现多余的 T 型连接符，看起来不自然。

**之前的问题**：
```
┌──────┬──────────┬──────┬──────┐
│      │   销售数据       │      │  ← 中间有多余的 ─┬─
├──────┼──────────┼──────┼──────┤
```

**改进后**：
```
┌──────┬─────────────────────┐
│      │     销售数据        │  ← 中间是连续的 ──
├──────┼──────┬──────┬──────┤
```

**核心方法**：
- `TextTable._get_cell_spans()` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L537-L549)
- `TextTable._render_hline()` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L551-L592)
- `TextTable._render_row()` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L594-L693)

**处理逻辑**：

**横线渲染**（`_render_hline`）：
```
对每个列间位置 i：
  获取下一行中，列 i 和列 i+1 的 span 信息
  如果两列属于同一个 span（跨列单元格）：
    用横线字符 ─ 连接（不是 T 型）
  否则：
    用 T 型连接符
```

**竖线渲染**（`_render_row`）：
```
对每个列间位置：
  如果当前单元格的 end_col + 1 属于同一个 span：
    用空格 ' ' 代替竖线
  否则：
    用竖线字符 │
```

**效果对比**：

| 项目 | 之前 | 改进后 |
|------|------|--------|
| 跨列上边框 | `┌───┬───┬───┐` | `┌───────────┐` |
| 跨列内容行 | `│内容│内容│内容│` | `│    内容     │` |
| 跨列下边框 | `└───┴───┴───┘` | `└───────────┘` |

---

### 10. 窄列宽字符显示修复

**问题**：当列宽 < 2 时，中日韩字符（宽度=2）、Emoji（宽度=2）无法完整显示，可能出现空白或乱码。

**核心函数**：
- `wrap_text(text, max_width)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L105-L189)
- `truncate_text(text, max_width)` [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py#L192-L245)

**特殊处理逻辑**：

当 `max_width < 2` 时：
```
wrap_text:
  对每行文本：
    如果文本宽度 <= max_width：直接显示
    否则：
      如果 max_width >= 1：用省略号 '…' 占位
      否则：用 max_width 个 '.' 占位

truncate_text:
  如果 max_width < ellipsis_width（省略号宽度）：
    如果 max_width >= 1：返回省略号的前 max_width 个字符
    否则：返回空字符串
```

**处理示例**：

| 文本 | 宽度 | max_width | wrap 结果 | truncate 结果 |
|------|------|-----------|-----------|---------------|
| `'中'` | 2 | 1 | `['…']` | `'…'` |
| `'日'` | 2 | 1 | `['…']` | `'…'` |
| `'한'` | 2 | 1 | `['…']` | `'…'` |
| `'✅'` | 2 | 1 | `['…']` | `'…'` |
| `'A'` | 1 | 1 | `['A']` | `'A'` |
| `'AB'` | 2 | 1 | `['…']` | `'…'` |
| `'你好'` | 4 | 2 | `['你', '好']` | `'…'` |
| `'你好'` | 4 | 3 | `['你', '好']` | `'你…'` |

**改进效果**：
- ✅ 不再显示空白单元格
- ✅ 至少显示一个可理解的占位符
- ✅ 用户知道该单元格有内容但被折叠了
- ✅ 表格边框仍然对齐

---

## 五、完整使用示例

### ANSI 颜色表格

```python
from table_renderer import TextTable, Column, Cell, Align

RED = '\x1b[31m'
GREEN = '\x1b[32m'
BOLD = '\x1b[1m'
RESET = '\x1b[0m'

def c(text, *codes):
    return ''.join(codes) + text + RESET

table = TextTable(
    columns=['状态', '服务', 'CPU', '备注'],
    border_style=BorderStyle.NORMAL
)
table.add_row([
    c('运行中', GREEN, BOLD),
    c('web-server', '\x1b[36m'),
    '45%',
    '正常'
])
table.add_row([
    c('警告', '\x1b[33m', BOLD),
    c('cache-service', '\x1b[36m'),
    c('78%', '\x1b[33m'),
    c('接近上限', '\x1b[33m')
])
print(table())
```

### 全局宽度限制

```python
table = TextTable(
    columns=[
        Column(header='ID', weight=0, min_width=6),
        Column(header='名称', weight=1, min_width=8),
        Column(header='描述', weight=3, min_width=10),
    ],
    max_table_width=60
)
# 自动压缩描述列，保证总宽度不超过 60 字符
```

### 多级表头

```python
table = TextTable(
    columns=['', 'Q1', 'Q2', 'Q3', 'Q4'],
    header=False
)
table.add_row([
    Cell('', col_span=1),
    Cell('2024年度销售数据', col_span=4, align=Align.CENTER),
])
table.add_row(['产品', '100', '200', '300', '400'])
table.add_row([
    Cell('总计', align=Align.CENTER),
    Cell('1000', align=Align.RIGHT, col_span=4),
])
# 跨列区域边框自然，无多余分割线
```

---

## 六、文件结构

- [table_renderer.py](file:///d:/trae-bz/TraeProjects/8207/table_renderer.py) - 核心引擎（701行）
- [demo.py](file:///d:/trae-bz/TraeProjects/8207/demo.py) - 完整演示（16个场景）
- [explanation.md](file:///d:/trae-bz/TraeProjects/8207/explanation.md) - 技术说明文档
