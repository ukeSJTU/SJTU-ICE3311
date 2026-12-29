# ICE3311 智能物联网

上海交通大学 · 2026 年秋季学期

## 作业

| 编号 | 主题 | 截止日期 | 材料 |
| --- | --- | --- | --- |
| 01 | 网络结构指标与中心性分析 | 2026-10-08 | [题目](assignments/01-network-analysis/requirements.png) · [报告](assignments/01-network-analysis/report.pdf) |
| 02 | ER 随机网络与 BA 无标度网络 | 2026-11-20 | [题目](assignments/02-network-models/requirements.png) · [报告](assignments/02-network-models/report.pdf) · [源码](assignments/02-network-models/src/er_ba_models/) · [实验说明](assignments/02-network-models/README.md) |
| 03 | 课程论文（占总评 40%） | 2027-01-15 | [题目](assignments/03-final-essay/requirements.png) · [Word 模板](assignments/03-final-essay/template.docx) · [论文目录](assignments/03-final-essay/) |

课程论文可围绕任一课程主题展开，需涵盖问题背景、解决方案和未来展望，至少 1000 字，含至少 1 幅图，提交 PDF。写作时可将参考资料放入 [references/](assignments/03-final-essay/references/)，插图放入 [figures/](assignments/03-final-essay/figures/)，正文和提交稿分别命名为 `paper.md` 和 `paper.pdf`。

## 课件

| 讲次 | 主题 |
| --- | --- |
| 01 | [网络科学发展简史和理论基础](lectures/01-网络科学发展简史和理论基础.pdf) |
| 02 | [网络搜索算法](lectures/02-网络搜索算法.pdf) |
| 03 | [网络模型](lectures/03-网络模型.pdf) |
| 04 | [网络渗流](lectures/04-网络渗流.pdf) |
| 05 | [网络传播](lectures/05-网络传播.pdf) |
| 06 | [网络博弈](lectures/06-网络博弈.pdf) |
| 07 | [网络同步](lectures/07-网络同步.pdf) |
| 08 | [物联网感知识别与网络构建](lectures/08-物联网感知识别与网络构建.pdf) |
| 09 | [物联网安全与隐私](lectures/09-物联网安全与隐私.pdf) |
| 10 | [物联网综合应用与前沿专题](lectures/10-物联网综合应用与前沿专题.pdf) |

## 复现作业二

直接查看[报告 PDF](assignments/02-network-models/report.pdf) 即可阅读完整图表。实验输出保存在本地的 `results/` 中，未纳入 Git。要重新生成图表和数据，请安装 uv 后从课程仓库根目录运行以下命令。

```bash
cd assignments/02-network-models
uv sync --frozen
uv run --frozen er-ba-models --output results
```

如需重新排版，请先阅读 [PDF 导出说明](assignments/02-network-models/report/README.md)。导出脚本会覆盖作业二目录下的 `report.pdf`。
