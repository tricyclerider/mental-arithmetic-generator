# 口算练习生成器

一个 Windows 桌面应用，面向小学 1-2 年级生成口算练习题，支持加减法和表内乘法，一键输出 A4 排版的 Word 文档或直接打印。

## 功能

- 难度预设（10以内 / 20以内）+ 完全自定义
- 加法、减法、表内乘法，自由组合
- 进退位可控
- A4 单页排版，5列 × 20行 = 100题
- 实时预览前10题
- 生成 .docx 文件 + 一键打印到 Windows 默认打印机
- 自动记录生成次数

## 运行

### 直接使用（无需 Python）

下载 `dist/口算练习生成器.exe`，双击运行。

### 开发模式

```bash
pip install -r requirements.txt
python main.py
```

## 打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "口算练习生成器" main.py
```

## 许可证

MIT
