# PDF 导出

在项目根目录运行：

```bash
bash report/export.sh
```

脚本将当前 `README.md` 通过 Pandoc 转为 Typst，再生成根目录下的 `report.pdf`。从其他目录运行脚本同样有效。中间文件保存在已忽略的 `build/` 目录。

## 环境要求

- Pandoc 3.10.2、Typst 0.14.2（本次使用版本）。
- 字体：Songti SC（中文正文）、PingFang SC（标题）、Libertinus Serif（西文）、New Computer Modern Math（公式）、JetBrainsMono NF（代码）。
- 运行实验生成 `results/network_comparison.png` 和 `results/degree_distribution.png`。

字体选择针对当前 macOS 环境。其他机器可在 `template.typ.template` 中替换为已安装字体；通过 `typst fonts` 查看可用字体。

## 排版配置

- A4 纵向页面，左右边距 22 mm，正文 10.5 pt。
- 标题使用黑体风格，正文使用宋体风格，数学公式保持矢量排版。
- 代码使用 8 pt 等宽字体和浅灰色背景，长行自动折行，代码块允许跨页。
- 表格使用浅色表头；图片按正文宽度等比例缩放。
- 结果章节、附录、完整源码部分及后续各源文件从新页开始。
- 页面顶部为简洁页眉，底部为连续页码。
- 只使用 README 中已有的图注，避免生成重复图注。

修改报告内容请编辑 `README.md`；调整视觉样式请编辑 `template.typ.template`，分页和作者行规则在 `layout.lua` 中。导出脚本不会修改报告源文档或实验代码。
