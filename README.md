# Answer Lens · 回答透镜

**把 Codex 的长回答变成一份可以动手探索的导读。** 先看结论和适用条件，再按需要查术语、展开推导或改变一个变量。支持在对话里直接解释，也能生成单文件离线网页。

A Codex skill for turning complex answers into interactive, offline explainers with adjustable detail, linked concepts and visual experiments.

[下载技能包](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/answer-lens.zip) · [下载离线示例](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/inspection.html) · [查看技能指令](skills/answer-lens/SKILL.md)

## 先试一个问题

> 为什么两个模型的准确率都是 95%，一个漏掉全部次品，另一个却能找出全部次品？

下载示例后用浏览器打开。切换 A、B 两种检测方案，观察 100 个光点中哪几件产品改变了去向。再把滑杆拖到 3，看看为什么拦住 3 件次品需要复检 6 件产品。这个假设实验的[完整输入](examples/inspection.json)也可以直接用来生成网页。

## 安装

在 Codex 中发送下面的指令。

```text
$skill-installer 请从 https://github.com/Peiyuan-Wang/answer-lens/tree/main/skills/answer-lens 安装 answer-lens
```

也可以下载上方技能包，将解压得到的 `answer-lens` 文件夹放入个人技能目录，例如 `~/.codex/skills/`。确认目录结构为 `~/.codex/skills/answer-lens/SKILL.md`。如果已有同名技能，更新前先备份本地修改。安装后重启 Codex，在新对话中输入 `$answer-lens`。

## 使用

**接着上一条回答讲**

```text
$answer-lens 帮我读懂上一条回答。先给宏观框架，用一个例子串起来，只在对话中回答。
```

**按已有知识做交互导读**

```text
$answer-lens 我已经懂准确率，但总混淆精确率和召回率。做一份深空风格的离线网页，让我调整漏检数量，看看两个指标怎样变化。
```

**审查实验结论**

```text
$answer-lens 把这份报告做成纸张风格的网页。区分实测数据、推断和仍待验证的问题，缺失的数字不要补造。
```

| 想做什么 | 页面里的操作 |
| --- | --- |
| 先读主线 | 切换速读和精读 |
| 跳过已知内容 | 点击术语，选择已掌握、按需查或讲一下 |
| 比较不同条件 | 切换方案或拖动滑杆，核对图注与单位 |
| 减少干扰 | 暂停星轨，或在生成时指定静态或纸张风格 |

## 本地生成示例

网页生成器只需要 Python 3.9+ 标准库。Codex 负责把回答组织成结构化数据，脚本负责渲染和检查。克隆仓库后，在仓库根目录运行以下命令。

```sh
python3 skills/answer-lens/scripts/render.py examples/inspection.json inspection.html
python3 skills/answer-lens/scripts/audit.py inspection.html
```

打开 `inspection.html` 即可离线阅读。可选参数包括 `--scene eclipse`、`--scene still` 和 `--theme paper`。更多图表、个人偏好和背景图选项见[输入格式与示例](skills/answer-lens/references/web.md)。

## 分享前检查

网页会嵌入提供的原文、插图和术语信息。分享前请检查这些内容是否适合公开。阅读偏好由读者自行导出和提供，页面不会自动上传。静态检查只核对页面结构，数据与结论仍需核实。
