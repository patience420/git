# 面向课程资料的本地检索增强问答系统

系统面向高校师生，以学生自主学习和课程复习为主，兼顾教师备课查阅。用户在自己的电脑导入资料，检索原文，再由本地模型根据证据组织回答。

当前完成第一天的 TXT 导入模块。它能按空白行分段、记录来源和原文字符位置，并输出 JSON。后续将逐步加入 PDF、分片、BM25、BGE、FAISS、本地量化模型和 Streamlit。

## 从这里运行

在 VS Code 打开桌面 Git 文件夹，选择 Python 3.12，在终端确认当前目录是项目根目录。

```powershell
python --version
python -m course_rag ingest "examples/数据结构-示例.txt"
python -m course_rag ingest "examples/数据结构-示例.txt" --output "data/processed/demo.json"
python -m unittest discover -s tests -v
```

示例资料应导入为 3 段。JSON 中包含原文件名、文件内容指纹、编码、段落编号和正文位置。生成的 data 目录不纳入 Git。

当前代码只用 Python 标准库，可以直接运行。也可先使用已准备的项目虚拟环境，无需激活脚本。

```powershell
.\.venv\Scripts\python.exe -m course_rag ingest "examples/数据结构-示例.txt"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

如果尚未创建环境，可以运行 `python -m venv .venv`。第一天没有需要安装的第三方依赖。

## 项目文件

| 路径 | 用途 |
| --- | --- |
| course_rag/ingest.py | 读取 TXT、按空白行分段、保留字符位置 |
| course_rag/__main__.py | 命令行参数、错误提示与 JSON 输出 |
| examples/数据结构-示例.txt | 自编课程示例，含 3 段正文 |
| tests/test_ingest.py | 检查编码、位置映射、错误输入与命令行行为 |
| docs/ROADMAP.md | 一个月的开发、学习和验收计划 |
| docs/DAY01.md | 第一天的代码讲解、练习与口头问答 |
| docs/PROGRESS.md | 当前进展与个人复述记录 |

## 每次学习的做法

先运行一个小功能，观察输入和输出。再阅读对应函数，自己改一个例子并预测变化。最后用一分钟说明原理，把不理解的地方记入进展文件。实际完成实验后再填写准确率、耗时和内存数据。

目前还没有语义检索、模型问答或网页界面。运行结果中的段落属于原文整理结果，不能当作模型生成答案。
