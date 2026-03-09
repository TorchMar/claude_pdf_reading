## PDF 解析 Skill

当用户需要读取、解析、查看 PDF 文件（课件、论文、教材、讲义等）时，使用以下脚本来提取内容。

### 使用方式（在终端中运行）

**完整解析：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件绝对路径>"
```

**文档概览（推荐先用这个了解结构）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --summary
```

**分页读取（大文档分批处理）：**
```powershell
& "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\uv\Scripts\python.exe" "E:\Codes of Py\Codes of Py 3.13\claude_pdf_reading\pdf_reader.py" "<PDF文件路径>" --pages "1-10"
```

**其他参数：** `--no-tables`（跳过表格）、`--format json`（JSON输出）

### 工作流程
- 大型文档（>20页）：先 `--summary` 概览，再按章节 `--pages` 分段读取
- 课件/幻灯片：直接完整解析
- 论文/教材：先概览，重点读引言和结论，按需深入
