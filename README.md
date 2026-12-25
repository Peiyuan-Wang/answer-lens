# Answer Lens · 回答透镜

把复杂回答变成能动手探索的导读。先看结论和基本架构，再点进感兴趣的分支。遇到陌生概念可以就地查词，熟悉的基础解释可以跳过。想主动学点新东西时，输入 `$answer-lens 认知拓展`。

A Codex skill for interactive explanations and guided learning. Import selected materials, explore your knowledge base in 2D or 3D, and test your understanding in offline HTML.

[下载技能安装包](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/answer-lens.zip) · [查看版本更新](https://github.com/Peiyuan-Wang/answer-lens/releases/latest) · [技能说明](skills/answer-lens/SKILL.md)

## 先体验

**[下载离线知识网络示例](https://github.com/Peiyuan-Wang/answer-lens/releases/latest/download/network-demo.zip)** · [查看分类依据](examples/network/taxonomy.json) · [查看关联说明](examples/network/relations.json)

完整解压后，选择一个入口。请保留文件夹结构，方便在分类目录、关系图和文章之间跳转。

| 打开文件 | 可以试什么 |
| --- | --- |
| `network-demo/knowledge-3d.html` | 点「决策理论」展开下一级，再点「信息价值」，查看它与世界模型、分类指标和规划的联系。 |
| `network-demo/six-groups/knowledge-3d.html` | 用[软件工程模拟数据](examples/six-groups/taxonomy.json)体验 6 个一级群落、102 个节点。点「测试与验证」进入二级分类。 |
| `network-demo/knowledge-network.html` | 从「信息价值」预览「分类指标」，对比分类路径，再打开巡检车选路实验。 |

**3D 图怎样读？** 同屏的群落代表同一级分类，节点越小，细分越深。点类名展开下一层，点具体知识点看直接关联。拖动空白处旋转，滚轮或双指缩放。用 `Aa` 调整文字密度，右上角可以切换深色和纸白。图中位置只用于排版。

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

**建立项目知识库**

```text
$answer-lens 按要解决的问题整理本项目的文章。每层说明分类依据，保留待补主题。画出知识网络，解释跨分支关联，再让我从任一节点跳到相关文章。
```

已有知识库时，可以继续输入 `$answer-lens 结合已有知识库给我拓展一个新知识，展示它在整个体系中的位置及与其他知识的关联。` 分类树记录文章的主要位置，网络补充有理由的跨分支联系。待补标记只说明还没有专题文章。

**同步资料和浏览知识网**

```text
$answer-lens 同步知识库
```

随后上传论文、笔记、作品或对话导出。Codex 从指定材料中提取有出处的摘记，校验后更新项目知识库。需要先检查时可加「只预览」，不希望更新画像时可加「只入库」。收藏或上传资料本身不能证明已经掌握其中的知识。

```text
$answer-lens 打开 3D 知识网，从一级分类开始。让我逐级进入分支，再查看某个知识点的跨领域关联。
```

## 本地生成

Python 3.9+ 标准库即可运行。克隆仓库后，在仓库根目录执行以下命令。

```sh
# 生成两套公开示例，打开 outputs/network-demo/knowledge-3d.html
python3 -B examples/build_network.py

# 生成同页表格、框架图和流程图示例
python3 -B skills/answer-lens/scripts/logic_demo.py outputs/logic-demo

# 生成四篇独立网页
python3 -B skills/answer-lens/scripts/render.py examples/inspection.json inspection.html
python3 -B skills/answer-lens/scripts/render.py examples/inspection-tree.json inspection-tree.html
python3 -B skills/answer-lens/scripts/render.py examples/world-models-tree.json world-models-tree.html --design examples/world-models
python3 -B skills/answer-lens/scripts/learn.py preview examples/collider-selection.json collider-selection.html --design examples/collider-selection
python3 -B skills/answer-lens/scripts/audit.py inspection.html inspection-tree.html world-models-tree.html collider-selection.html
```

根据主题选择实验台、数据报告、长文或纸张版式，也可明确指定深空风格。可用流程图、思维导图、条件分支、时间线、表格、统计图、插图和自定义交互。树状导读把不同路径封装在一个 HTML 文件里，支持前进、后退和带位置的链接。

[资料同步](skills/answer-lens/references/sync.md) · [分类、归档与知识网络](skills/answer-lens/references/catalog.md) · [同页图表](skills/answer-lens/references/board.md) · [网页输入格式](skills/answer-lens/references/web.md) · [树状导读](skills/answer-lens/references/tree.md) · [自定义设计](skills/answer-lens/references/design.md) · [学习记录与难度调整](skills/answer-lens/references/learning.md)

## 数据与分享

- 同步时，项目下的 `learning/sources.json` 可包含资料摘记和读者画像证据。分类目录也可能展示摘记。请将个人学习库和索引留在本机，公开演示可用仓库内的示例重新生成。
- 项目的分类依据和关联说明分别保存在 `learning/taxonomy.json` 和可选的 `learning/relations.json`。目录与网络会显示库中的主题、问题、关系和文章标题。分享前检查这些内容。只分享单篇时，省略 `--node` 重新生成，并检查自定义设计是否仍引用其他页面。
- `examples/build_network.py` 只使用仓库中的示例输入，不读取个人学习记录。示例输出目录专用于演示，重复运行会更新其中的同名网页。
- `learn.py preview` 不登记文章。`issue` 默认在当前项目的 `learning/history.json` 记录选题、日期、来源和答案索引。`answer` 登记首次提交的答题结果。不同项目可通过 `--library` 指定同一个学习库。
- 内置网页不会自动上传答题结果或阅读偏好。分享之前检查网页内嵌的原文、插图和个性化信息。仅使用已审查的 `--design` 目录，其中的脚本会在浏览器里执行。
- 静态检查能发现部分结构和链接问题。文章论点与来源是否相符、实际数据是否准确，仍需逐项核对。
