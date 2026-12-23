# 持续积累的项目知识库

先确认项目和用户指定的库。默认使用项目下的 learning/taxonomy.json 和 learning/history.json，网页放在 outputs/。知识库属于用户项目，安装目录只放工具与通用说明。没有库时，只有在用户要求建库或持续归档时才初始化。普通问答不登记。

## 怎样分类

1. **界定范围**。根节点写明收录范围和分类依据。先写需要回答的问题，再看已有文章落在哪里。允许当前材料没覆盖的分支存在。标明是当前学习范围的划分，避免宣称唯一、穷尽所有学科。
2. **每层一个依据**。父项写一句为什么选这些子项，兄弟项使用同一个划分标准，粒度相近。按机制划分时不混入人物、案例和题型。按任务划分时说清每项负责什么。要能从子项沿父级复述归属原因。仅有一个孩子时，检查遗漏的并列项或合并无意义的中间层。
3. **明确留空**。给必要但没有专题文章的位置写出稳定名称和可回答的问题。例如按选择偏差的机制区分“对撞点偏差”和“效应异质性与外推偏差”。遇到不同学术口径，给出所用定义与真实来源。待补只描述材料覆盖，不能据此推断读者陌生；有文章也不意味着已掌握。不要为了看起来完整虚构正文、学习经历或来源。
4. **树负责归属，关联负责交叉**。文章按核心命题只归档一次。不同分类角度用 related 加一句具体关系，例如讲对撞点偏差时从因果图指向它，并与混杂偏差对照。不要为了跨学科复制节点或把前置关系当成上下位关系。具体材料的现象、解释、推导、自测沿用[文章问题树](tree.md)。
5. **增量扩展**。先检查已有名称、别名、问题与文章，再决定复用、补空或新增。新增主题时同时检查同级缺口、父级分类依据与相关节点。优先保留稳定 ID。移动分支或改名后重新生成受影响文章的知识路径及索引。补充一个主题后，可以再拆下一层，已有文章仍可作为该主题总览。

## 项目数据

最小 taxonomy.json 示意。home 是唯一根。每个节点有唯一小写英文 ID（允许数字和短横线）、parent、title、question。含子项的节点还需 basis。可选 aliases、related 和 source。文件顺序决定同级显示顺序。

```json
{
  "nodes": [
    {"id":"home","parent":null,"title":"知识库","question":"模型错在哪？","basis":"按预测输出的类型区分离散标签和连续值。"},
    {"id":"classification","parent":"home","title":"分类评估","question":"离散标签判断错在哪类样本？","aliases":["classification"],"related":{"regression":"连续误差的大小与类别判断对错有何区别？"}},
    {"id":"regression","parent":"home","title":"回归评估","question":"连续值偏离了多少？"}
  ],
  "placements": {}
}
```

- source 是可选的 HTTPS 链接对，如 `["选择偏差的两种机制","https://pmc.ncbi.nlm.nih.gov/articles/PMC9378569/"]`。先实际核实论据，保留定义边界。
- placements 将历史中的文章 ID 映射到一个节点 ID，优先于记录自身的 node。用于旧文归档或调整位置。历史中已有文件的直接复用；用户明确要收录的普通导读，可在 history.json 数组中追加含 id、title、field、concept、aliases、file、node 的记录，不能伪造日期或测验字段。file 只写同目录 HTML 文件名。纯空档不写历史。只有用户明确交回作答才登记反馈。

## 知识网络

以 taxonomy.json 为分类依据。父子关系和已有 related 文字会自动生成可双向浏览的网络。只要用户想看知识图谱或知识关系，就可以先查现有节点，返回本地 knowledge-network.html 的对应锚点，例如 knowledge-network.html#classification。没有相关数据时先说明当前范围，不编造学习经历。用户只要比较两个概念时应直接解释，按需附图。

当需要说明关系类型、方向、例子或给出候选关联时，在同一个项目库中维护可选的 relations.json。只改需要的条目，保留历史、已有分类和其他关系。下例沿用上方分类示意。

```json
{
  "start":"classification",
  "short":{"classification":"分类评估"},
  "links":[
    {
      "left":"classification","right":"regression","type":"对照",
      "question":"同样是预测错误，应该看错了几次还是偏了多少？",
      "why":"分类判断标签是否正确，回归还要衡量数值偏差的大小。",
      "examples":["预测类别时看误判率","预测温度时看绝对误差"]
    }
  ]
}
```

- start 是不带锚点打开时的起点，默认 home。short 只缩短图内标签，完整名称仍在路径和预览中显示。每对节点只写一条，端点必须存在。不要用概念连线重复直接的父子归属。
- type 用简短动词或关系名，最多四个字符，如对照、前置、应用、辨析、推导、迁移。若方向不同，reverse 写反向标签。例如从应用问题指向基础原理用“前置”，反向用“应用”。question 与 why 从任一端读都要成立。可选 examples 给一两项可对照的事实或示例。具体论断需有依据。
- 两边已有 related 时，links 提供更具体的图解。正式关联也会出现在目录中。跨学科类比或未确认的关系写 `"suggested":true` 并写明类比边界，仅在网络里显示为建议。不要将相似等同于因果，不要重复标记已有正式关联为建议。没有可靠联系时保留分类即可。
- 在局部视图点节点先看关系和分叉位置，再选择移动中心。超过五个邻居可分组切换。全库总览支持搜索和双路径高亮。探索足迹仅在当前页面保留，点击、预览和跳转都不视作掌握证据。

## 生成与检查

在项目根运行。SKILL 为本机安装目录。使用自定义路径时统一传 --library，目录页与文章放在同一目录。

```sh
python3 -B "$SKILL/scripts/catalog.py" --check
python3 -B "$SKILL/scripts/catalog.py" --directory outputs
python3 -B "$SKILL/scripts/render.py" work/topic.json outputs/topic.html --node classification
```

catalog.py 校验父子关系、同名兄弟、跨引用、分层依据、归档与文件，报告待补 ID。去掉 --check 同时刷新 knowledge.html 和 knowledge-network.html，这两个文件名保留给索引。普通文章完成归档后再运行一次生成命令。命令只做结构检查，语义需自行复核。文章生成时传 --node 会在本机副本顶部显示可返回各层的路径。未传入时保留独立网页形式。

认知拓展沿用[学习记录](learning.md)的查重、来源与自测流程。已有项目知识库时，先确认目标节点存在。用同一节点预览和正式登记，预览不写库。issue 成功时会按该节点自动重建同目录的分类页与知识网络。若登记后刷新失败，保留现有记录，检查文件后单独运行 catalog.py 重建。旧版未分配位置的文章先在 placements 中补齐。用户只要预览、明确不登记时不要 issue。

```sh
python3 -B "$SKILL/scripts/learn.py" preview work/lesson.json work/preview.html --node classification
python3 -B "$SKILL/scripts/learn.py" issue work/lesson.json outputs/new-lesson.html --node classification
```

交付前从文章或分类页进入知识网络，预览关联并检查移到目标、返回、搜索及总览。再从具体文章返回父分类，进入同级空档，确认其问题、归属与状态；检查有文章的入口能打开对应文件。目录只在本机浏览，点击待补可查看手动提示词。分享单篇时单独生成不带 --node 的版本，不带私人目录、笔记、答题或学习记录。不自动公开、不设置定时任务。
