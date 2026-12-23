# Answer Lens · 回答透镜

把复杂回答变成能动手探索的导读。先看结论和基本架构，再点进感兴趣的分支。遇到陌生概念可以就地查词，熟悉的基础解释可以跳过。想主动学点新东西时，输入 `$answer-lens 认知拓展`。

A Codex skill for interactive explanations and guided learning. Explore one branch at a time, adjust explanations by concept, and test your understanding in a self-contained HTML file.

[下载技能安装包](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/answer-lens.zip) · [查看版本更新](https://github.com/Peiyuan-Wang/answer-lens/releases/latest) · [技能说明](skills/answer-lens/SKILL.md)

## 先体验

下载任一 HTML 文件，用浏览器打开。正文、图表和交互都可离线使用，打开外部参考文献需要联网。

| 示例 | 可以试什么 | 生成输入 |
| --- | --- | --- |
| [只看入围者，速度与精度就冲突了？](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/collider-selection.html) | 切换入围规则，观察相关性，再做三道自测题 | [认知拓展](examples/collider-selection.json) |
| [世界模型](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/world-models-tree.html) | 从知识树进入推块实验，改变桌面材质，比较预测与模拟落点 | [树状图解](examples/world-models-tree.json) |
| [准确率的陷阱](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/inspection-tree.html) | 点流程图进入分支，比较准确率同为 95% 的两套质检方案 | [树状对照](examples/inspection-tree.json) |
| [质检长文版](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/inspection.html) | 切换速读与精读，拖动滑杆，看漏检和误拦如何变化 | [连续阅读](examples/inspection.json) |

## 安装

在 Codex 中发送下面的指令。

```text
$skill-installer 请从 https://github.com/Peiyuan-Wang/answer-lens/tree/main/skills/answer-lens 安装 answer-lens
```

也可下载上方技能包，将解压得到的 `answer-lens` 文件夹放入个人技能目录，例如 `~/.codex/skills/`。确认存在 `~/.codex/skills/answer-lens/SKILL.md`。升级前先备份自己的修改，更新时替换整个技能文件夹。安装后重启 Codex，在新对话中输入 `$answer-lens`。

## 使用

**把现有回答讲清楚**

```text
$answer-lens 帮我读懂上一条回答。先给宏观框架，用一个例子串起来，只在对话中回答。
```

**用网页逐层探索**

```text
$answer-lens 我已经懂准确率，但总混淆精确率和召回率。做成树状交互网页，让我调整漏检数量，看看两个指标怎样变化。
```

**主动拓宽知识面**

```text
$answer-lens 认知拓展。结合我提供的学习笔记，选一个能联系到实验设计的新原理。
```

每次手动调用生成一篇，默认不开启定时任务。选题参考读者已有知识和本项目过去分享过的内容。文章用案例、反问与跨学科联系引导思考，关键观点附参考链接，最后用三道单选题检验原理、推演和迁移。

在自己生成并登记的文章中，答完可把结果短码交回 Codex，或在对话中直接答题。首次反馈用于建议同领域下一篇的难度，复练不会覆盖首次记录。下载的公开样例可独立评分，无需建立个人学习库。

## 本地生成

Python 3.9+ 标准库即可运行。克隆仓库后，在仓库根目录执行以下命令。

```sh
python3 -B skills/answer-lens/scripts/render.py examples/inspection.json inspection.html
python3 -B skills/answer-lens/scripts/render.py examples/inspection-tree.json inspection-tree.html
python3 -B skills/answer-lens/scripts/render.py examples/world-models-tree.json world-models-tree.html --design examples/world-models
python3 -B skills/answer-lens/scripts/learn.py preview examples/collider-selection.json collider-selection.html --design examples/collider-selection
python3 -B skills/answer-lens/scripts/audit.py inspection.html inspection-tree.html world-models-tree.html collider-selection.html
```

根据主题选择实验台、数据报告、长文或纸张版式，也可明确指定深空风格。可用流程图、思维导图、条件分支、时间线、表格、统计图、插图和自定义交互。树状导读把不同路径封装在一个 HTML 文件里，支持前进、后退和带位置的链接。

[网页输入格式](skills/answer-lens/references/web.md) · [树状导读](skills/answer-lens/references/tree.md) · [自定义设计](skills/answer-lens/references/design.md) · [学习记录与难度调整](skills/answer-lens/references/learning.md)

## 数据与分享

- `learn.py preview` 不登记文章。`issue` 默认在当前项目的 `learning/history.json` 记录选题、日期、来源和答案索引。`answer` 登记首次提交的答题结果。不同项目可通过 `--library` 指定同一个学习库。
- 内置网页不会自动上传答题结果或阅读偏好。分享之前检查网页内嵌的原文、插图和个性化信息。仅使用已审查的 `--design` 目录，其中的脚本会在浏览器里执行。
- 静态检查能发现部分结构和链接问题。文章论点与来源是否相符、实际数据是否准确，仍需逐项核对。
