---
name: pdf-reader
description: "解析PDF文件（课件、论文、教材等），提取文字和表格内容，支持中英文，方便辅助学习。"
---

# PDF 解析器 Skill

## 何时使用

当用户需要以下操作时触发此 skill：
- 读取、解析或查看 PDF 文件内容
- 阅读课件、讲义、论文、教材等 PDF 文档
- 从 PDF 中提取文字或表格
- 基于 PDF 内容进行学习、总结、问答
- 提到了 `.pdf` 文件路径

## 使用方法

此 skill 的 PDF 解析脚本位于：
`E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py`

需要使用该目录下的虚拟环境来运行：
`E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe`

### 命令格式

**完整解析（获取全部页面的文字和表格）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件的绝对路径>"
```

**文档概览（快速查看每页字数和结构）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --summary
```

**指定页码范围（适合大文档分批阅读）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --pages "1-10"
```

**JSON 格式输出（用于程序化处理）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --format json
```

**不提取表格（加速解析）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --no-tables
```

**提取页面图片（用于识别课件中的图表、公式、示意图）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --extract-images
```

**提取图片并指定保存目录：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --extract-images --image-dir "<图片保存目录>"
```

**组合使用（分页+图片）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --pages "1-5" --extract-images
```

### 参数说明

| 参数 | 说明 |
|------|------|
| `file` | PDF 文件的绝对路径（必填） |
| `--pages`, `-p` | 页码范围，如 `1-5` 或 `1,3,5`，默认全部 |
| `--no-tables` | 跳过表格提取 |
| `--format`, `-f` | 输出格式：`markdown`（默认）或 `json` |
| `--summary`, `-s` | 仅输出文档结构概览（每页字数、是否有表格） |
| `--extract-images`, `-i` | 将页面渲染为 PNG 图片，用于识别图表、公式等视觉内容 |
| `--image-dir` | 图片保存目录（默认：PDF同目录下的 `pdf_images/`） |

## 推荐工作流程

### 对于大型PDF文档（超过20页）：
1. **先用 `--summary` 获取概览**，了解文档结构和每页内容量
2. **按章节分批解析**，使用 `--pages` 参数分段读取
3. 逐段理解、总结、回答问题

### 对于课件/幻灯片：
1. 加 `--extract-images` 渲染页面图片，图表/公式都能看到
2. 解析后按页整理知识点
3. 可以让我基于内容生成复习提纲、练习题

### 对于论文/教材：
1. 先用概览模式快速了解结构
2. 重点阅读引言和结论部分
3. 按需深入阅读具体章节

## 输出格式

解析结果以 Markdown 格式输出，包含：
- 文件名、总页数、元数据（标题、作者等）
- 每页的文字内容（保留段落结构）
- 表格内容（转换为 Markdown 表格）
- 页面图片路径（使用 `--extract-images` 时）

## 注意事项

- 支持中英文及混合语言 PDF
- 纯图片扫描件无法提取文字，但可以用 `--extract-images` 渲染为图片后用视觉能力查看
- PDF 文件路径中如有空格，需要用引号包裹
- 对于特别大的 PDF，建议分批处理避免输出过长
- 图片默认保存在 PDF 同目录下的 `pdf_images/` 文件夹
