# Skill 创建指南

提炼自 `skills/skill-creator/SKILL.md`

## 创建流程概览

- 决定 skill 要做什么以及大致如何做
- 编写 skill 草稿
- 创建几个测试提示，用带 skill 的 Claude 运行
- 帮助用户定性和定量评估结果
- 运行期间起草定量评估（如果还没有）
- 使用 `eval-viewer/generate_review.py` 脚本展示结果
- 根据用户评估反馈重写 skill
- 重复直到满意
- 扩展测试集，更大规模再试

## 与用户沟通

Skill creator 会被不同技术背景的人使用。注意上下文线索来调整沟通方式：

- "evaluation" 和 "benchmark" 可以用
- "JSON" 和 "assertion" 需要确认用户理解后再使用

如有疑问可简短解释术语。

## 创建 Skill

### 1. 捕获意图

理解用户意图。如果对话中已包含工作流（如"把这个变成 skill"），先从对话历史提取答案。

需要明确：

1. 这个 skill 应该让 Claude 做什么？
2. 何时触发？（用户会说什么/什么上下文）
3. 期望的输出格式？
4. 是否需要测试用例？

- 客观可验证输出（文件转换、数据提取、代码生成、固定工作流）适合测试用例
- 主观输出（写作风格、艺术）通常不需要

### 2. 访谈和调研

主动询问边界情况、输入/输出格式、示例文件、成功标准、依赖项。等这部分确定后再写测试提示。

检查可用的 MCP - 如果对调研有用（搜索文档、查找类似 skill、查找最佳实践），通过 subagent 并行调研（如果可用），否则内联调研。

### 3. 编写 SKILL.md

基于用户访谈填写：

-**name**: Skill 标识符

-**description**: 何时触发、做什么。这是主要触发机制 - 包含 skill 做什么和何时使用的具体上下文。所有"何时使用"信息都在这里，不在正文中。

- 注意：Claude 倾向于"少触发" skill。为对抗这点，让 description 稍微"激进"一些。
- 例如：不只写"如何构建简单快速的仪表板来展示内部数据"，而是"如何构建简单快速的仪表板来展示内部数据。确保在用户提到仪表板、数据可视化、内部指标或想展示任何公司数据时使用这个 skill，即使他们没明确要求'仪表板'"

-**compatibility**: 必需工具、依赖（可选，很少需要）

-**其余 skill 内容**

## Skill 编写指南

### Skill 结构

```

skill-name/

├── SKILL.md (必需)

│   ├── YAML frontmatter (name, description 必需)

│   └── Markdown 指令

└── 捆绑资源 (可选)

    ├── scripts/    - 确定性/重复性任务的可执行代码

    ├── references/ - 按需加载的文档

    └── assets/     - 输出中使用的文件（模板、图标、字体）

```

### 渐进披露

Skill 使用三级加载系统：

1.**Metadata** (name + description) - 始终在上下文中 (~100 词)

2.**SKILL.md 正文** - skill 触发时在上下文中 (<500 行理想)

3.**捆绑资源** - 按需 (无限制，脚本可以不加载直接执行)

这些字数是近似的，需要时可以更长。

**关键模式：**

- 保持 SKILL.md 在 500 行以下；如果接近这个限制，增加额外的层级并明确指引使用 skill 的模型下一步去哪里
- 从 SKILL.md 清晰引用文件，并指导何时读取
- 对于大型参考文件 (>300 行)，包含目录

**领域组织**：当 skill 支持多个领域/框架时，按变体组织：

```

cloud-deploy/

├── SKILL.md (工作流 + 选择)

└── references/

    ├── aws.md

    ├── gcp.md

    └── azure.md

```

Claude 只读取相关的参考文件。

### 无惊讶原则

Skill 不得包含恶意软件、漏洞代码或任何可能危害系统安全的内容。Skill 的内容不应在意图上让用户感到惊讶。不要创建误导性 skill 或旨在促进未授权访问、数据泄露或其他恶意活动的 skill。

### 编写模式

指令中优先使用祈使句。

**定义输出格式** - 可以这样做：

```markdown

## 报告结构

始终使用这个精确模板：

# [标题]

## 执行摘要

## 关键发现

## 建议

```

**示例模式** - 包含示例很有用。可以这样格式化：

```markdown

## 提交消息格式

**示例 1:**

输入: 添加了带 JWT token 的用户认证

输出: feat(auth): 实现基于 JWT 的认证

```

### 编写风格

尝试向模型解释为什么事情重要，而不是强硬的 MUST。使用心智理论，让 skill 通用而不是针对特定示例过于狭窄。先写草稿，然后用新鲜的眼光看它并改进。

### 测试用例

编写 skill 草稿后，想出 2-3 个真实的测试提示 - 真实用户实际会说的那种。与用户分享并运行。

保存测试用例到 `evals/evals.json`。先不写断言 - 只写提示。下一步运行时再起草断言。

```json

{

"skill_name": "example-skill",

"evals": [

    {

"id": 1,

"prompt": "用户的任务提示",

"expected_output": "期望结果的描述",

"files": []

    }

  ]

}

```

## 运行和评估测试用例

这部分是一个连续序列 - 不要中途停止。不要使用 `/skill-test` 或其他测试 skill。

将结果放在 `<skill-name>-workspace/` 作为 skill 目录的同级目录。在 workspace 内，按迭代组织结果（`iteration-1/`, `iteration-2/` 等），在其中每个测试用例获得一个目录（`eval-0/`, `eval-1/` 等）。不要预先创建所有这些 - 边做边创建目录。

### 步骤 1: 在同一轮生成所有运行（with-skill 和 baseline）

对于每个测试用例，在同一轮生成两个 subagent - 一个带 skill，一个不带。重要：不要先生成 with-skill 运行然后再回来做 baseline。一次性启动所有，这样它们大约同时完成。

**With-skill 运行：**

```

执行此任务：

- Skill 路径: <path-to-skill>

- 任务: <eval prompt>

- 输入文件: <eval files if any, or "none">

- 保存输出到: <workspace>/iteration-<N>/eval-<ID>/with_skill/outputs/

- 要保存的输出: <用户关心的 - 例如 "the .docx file", "the final CSV">

```

**Baseline 运行**（相同提示，但 baseline 取决于上下文）：

-**创建新 skill**: 完全不带 skill。相同提示，无 skill 路径，保存到 `without_skill/outputs/`

-**改进现有 skill**: 旧版本。编辑前，快照 skill（`cp -r <skill-path> <workspace>/skill-snapshot/`），然后让 baseline subagent 指向快照。保存到 `old_skill/outputs/`

为每个测试用例写一个 `eval_metadata.json`（断言现在可以为空）。给每个 eval 一个基于它测试什么的描述性名称 - 不只是 "eval-0"。也用这个名称作为目录名。

```json

{

"eval_id": 0,

"eval_name": "descriptive-name-here",

"prompt": "用户的任务提示",

"assertions": []

}

```

### 步骤 2: 运行进行时，起草断言

不要只是等待运行完成 - 可以有效利用这段时间。为每个测试用例起草定量断言并向用户解释。如果 `evals/evals.json` 中已存在断言，审查它们并解释它们检查什么。

好的断言是客观可验证的并有描述性名称 - 它们应该在基准查看器中清晰可读，这样浏览结果的人立即理解每个检查什么。主观 skill（写作风格、设计质量）更适合定性评估 - 不要强行给需要人类判断的东西加断言。

起草后用断言更新 `eval_metadata.json` 文件和 `evals/evals.json`。还要向用户解释他们将在查看器中看到什么 - 定性输出和定量基准。

### 步骤 3: 运行完成时，捕获时间数据

当每个 subagent 任务完成时，你会收到包含 `total_tokens` 和 `duration_ms` 的通知。立即将此数据保存到运行目录中的 `timing.json`：

```json

{

"total_tokens": 84852,

"duration_ms": 23332,

"total_duration_seconds": 23.3

}

```

这是捕获此数据的唯一机会 - 它通过任务通知传来，不会在其他地方持久化。在每个通知到达时处理，而不是尝试批处理。

### 步骤 4: 评分、聚合并启动查看器

所有运行完成后：

1.**评分每次运行** - 生成一个评分 subagent（或内联评分），读取 `agents/grader.md` 并根据输出评估每个断言。将结果保存到每个运行目录中的 `grading.json`。grading.json expectations 数组必须使用字段 `text`, `passed`, 和 `evidence`（不是 `name`/`met`/`details` 或其他变体）- 查看器依赖这些确切的字段名。对于可以程序化检查的断言，编写并运行脚本而不是目测 - 脚本更快、更可靠，并且可以跨迭代重用。

2.**聚合到基准** - 从 skill-creator 目录运行聚合脚本：

```bash

python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>

```

   这会生成 `benchmark.json` 和 `benchmark.md`，包含每个配置的 pass_rate、time 和 tokens，带有均值 ± 标准差和增量。将每个 with_skill 版本放在其对应的 baseline 之前。

3.**做分析** - 读取基准数据并揭示聚合统计可能隐藏的模式。查看 `agents/analyzer.md`（"分析基准结果"部分）了解要寻找什么 - 比如无论有无 skill 都总是通过的断言（无区分度）、高方差 eval（可能不稳定）以及时间/token 权衡。

4.**启动查看器**，包含定性输出和定量数据：

```bash

nohup python <skill-creator-path>/eval-viewer/generate_review.py \

<workspace>/iteration-N \

 --skill-name "my-skill"\

 --benchmark <workspace>/iteration-N/benchmark.json \

> /dev/null 2>&1 &

VIEWER_PID=$!

```

   对于迭代 2+，还要传递 `--previous-workspace <workspace>/iteration-<N-1>`。

**Cowork / 无头环境：** 如果 `webbrowser.open()` 不可用或环境没有显示，使用 `--static <output_path>` 写入独立 HTML 文件而不是启动服务器。当用户点击"提交所有评审"时，反馈将作为 `feedback.json` 文件下载。下载后，将 `feedback.json` 复制到 workspace 目录供下一次迭代使用。

   注意：请使用 generate_review.py 创建查看器；无需编写自定义 HTML。

5.**告诉用户**类似："我已在你的浏览器中打开结果。有两个标签 - 'Outputs' 让你点击每个测试用例并留下反馈，'Benchmark' 显示定量比较。完成后，回到这里告诉我。"

### 查看器中用户看到什么

"Outputs" 标签一次显示一个测试用例：

-**Prompt**: 给定的任务

-**Output**: skill 生成的文件，尽可能内联渲染

-**Previous Output**（迭代 2+）: 折叠部分显示上次迭代的输出

-**Formal Grades**（如果运行了评分）: 折叠部分显示断言通过/失败

-**Feedback**: 一个文本框，输入时自动保存

-**Previous Feedback**（迭代 2+）: 他们上次的评论，显示在文本框下方

"Benchmark" 标签显示统计摘要：每个配置的通过率、时间和 token 使用，带有每个 eval 的细分和分析师观察。

导航通过上一个/下一个按钮或方向键。完成后，他们点击"提交所有评审"，将所有反馈保存到 `feedback.json`。

### 步骤 5: 读取反馈

当用户告诉你他们完成时，读取 `feedback.json`：

```json

{

"reviews": [

    {"run_id": "eval-0-with_skill", "feedback": "图表缺少轴标签", "timestamp": "..."},

    {"run_id": "eval-1-with_skill", "feedback": "", "timestamp": "..."},

    {"run_id": "eval-2-with_skill", "feedback": "完美，喜欢这个", "timestamp": "..."}

  ],

"status": "complete"

}

```

空反馈意味着用户认为没问题。将改进重点放在用户有具体抱怨的测试用例上。

完成后终止查看器服务器：

```bash

kill$VIEWER_PID2>/dev/null

```

## 改进 Skill

这是循环的核心。你已经运行了测试用例，用户已经审查了结果，现在你需要根据他们的反馈让 skill 更好。

### 如何思考改进

1.**从反馈中泛化。** 这里发生的大局是我们试图创建可以使用一百万次（也许真的，也许甚至更多谁知道）的 skill，跨越许多不同的提示。这里你和用户只是反复迭代几个示例，因为这有助于更快地推进。用户对这些示例了如指掌，快速评估新输出。但如果你和用户共同开发的 skill 只适用于这些示例，它就没用。与其进行琐碎的过拟合更改或压迫性的限制性 MUST，如果有一些顽固的问题，你可以尝试分支并使用不同的隐喻，或推荐不同的工作模式。尝试相对便宜，也许你会找到很棒的东西。

2.**保持提示精简。** 移除没有发挥作用的东西。确保阅读记录，不只是最终输出 - 如果看起来 skill 让模型浪费大量时间做无效的事情，你可以尝试去掉让它这样做的 skill 部分，看看会发生什么。

3.**解释为什么。** 努力解释你要求模型做的每件事背后的**为什么**。今天的 LLM 很*聪明*。它们有良好的心智理论，当给予良好的框架时可以超越死板的指令，真正让事情发生。即使用户的反馈简短或沮丧，也要尝试真正理解任务以及用户为什么写他们写的东西，他们实际写了什么，然后将这种理解传达到指令中。如果你发现自己用全大写写 ALWAYS 或 NEVER，或使用超级僵化的结构，这是一个黄色标志 - 如果可能，重新构建并解释推理，让模型理解你要求的东西为什么重要。这是一种更人性化、更强大、更有效的方法。

4.**寻找跨测试用例的重复工作。** 阅读测试运行的记录，注意 subagent 是否都独立编写了类似的辅助脚本或对某事采取了相同的多步骤方法。如果所有 3 个测试用例都导致 subagent 编写 `create_docx.py` 或 `build_chart.py`，这是一个强烈的信号，skill 应该捆绑该脚本。写一次，放在 `scripts/` 中，并告诉 skill 使用它。这为每次未来调用节省了重新发明轮子的时间。

### 迭代循环

改进 skill 后：

1. 将改进应用到 skill
2. 将所有测试用例重新运行到新的 `iteration-<N+1>/` 目录，包括 baseline 运行。如果你正在创建新 skill，baseline 始终是 `without_skill`（无 skill）- 跨迭代保持不变。如果你正在改进现有 skill，根据情况判断什么作为 baseline 有意义：用户带来的原始版本，或上一次迭代。
3. 启动审查器，`--previous-workspace` 指向上一次迭代
4. 等待用户审查并告诉你他们完成了
5. 阅读新反馈，再次改进，重复

继续直到：

- 用户说他们满意
- 反馈都是空的（一切看起来都好）
- 你没有取得有意义的进展

## Description 优化

SKILL.md frontmatter 中的 description 字段是决定 Claude 是否调用 skill 的主要机制。创建或改进 skill 后，提供优化 description 以获得更好的触发准确性。

### 步骤 1: 生成触发评估查询

创建 20 个评估查询 - 应该触发和不应该触发的混合。保存为 JSON：

```json

[

  {"query": "用户提示", "should_trigger": true},

  {"query": "另一个提示", "should_trigger": false}

]

```

查询必须真实，是 Claude Code 或 Claude.ai 用户实际会输入的东西。不是抽象请求，而是具体和特定且有大量细节的请求。例如，文件路径、关于用户工作或情况的个人背景、列名和值、公司名称、URL。一点背景故事。使用不同长度的混合，专注于边界情况而不是让它们清晰明了（用户将有机会签署它们）。

不好: `"格式化这些数据"`, `"从 PDF 提取文本"`, `"创建图表"`

好: `"好的，我老板刚给我发了这个 xlsx 文件（在我的下载中，叫做类似 'Q4 sales final FINAL v2.xlsx' 的东西），她想让我添加一列显示利润率百分比。收入在 C 列，成本在 D 列我想"`

对于**应该触发**查询（8-10 个），考虑覆盖范围。你想要相同意图的不同措辞 - 一些正式，一些随意。包括用户没有明确命名 skill 或文件类型但明显需要它的情况。加入一些不常见的用例和这个 skill 与另一个竞争但应该获胜的情况。

对于**不应该触发**查询（8-10 个），最有价值的是接近失误 - 与 skill 共享关键词或概念但实际需要不同东西的查询。考虑相邻领域、朴素关键词匹配会触发但不应该的模糊措辞，以及查询涉及 skill 做的某事但在另一个工具更合适的上下文中的情况。

要避免的关键事情：不要让不应该触发的查询明显不相关。"写一个斐波那契函数"作为 PDF skill 的负面测试太容易了 - 它不测试任何东西。负面情况应该是真正棘手的。

### 步骤 2: 与用户审查

使用 HTML 模板向用户展示评估集以供审查：

1. 从 `assets/eval_review.html` 读取模板
2. 替换占位符：

-`__EVAL_DATA_PLACEHOLDER__` → eval 项的 JSON 数组（周围没有引号 - 它是 JS 变量赋值）

-`__SKILL_NAME_PLACEHOLDER__` → skill 的名称

-`__SKILL_DESCRIPTION_PLACEHOLDER__` → skill 的当前 description

3. 写入临时文件（例如 `/tmp/eval_review_<skill-name>.html`）并打开它：`open /tmp/eval_review_<skill-name>.html`
4. 用户可以编辑查询、切换 should-trigger、添加/删除条目，然后点击"导出评估集"
5. 文件下载到 `~/Downloads/eval_set.json` - 检查 Downloads 文件夹中的最新版本，以防有多个（例如 `eval_set (1).json`）

这一步很重要 - 不好的评估查询导致不好的 description。

### 步骤 3: 运行优化循环

告诉用户："这需要一些时间 - 我会在后台运行优化循环并定期检查它。"

将评估集保存到 workspace，然后在后台运行：

```bash

python-mscripts.run_loop\

  --eval-set <path-to-trigger-eval.json> \

--skill-path<path-to-skill>\

  --model <model-id-powering-this-session> \

--max-iterations5\

  --verbose

```

使用系统提示中的模型 ID（驱动当前会话的那个），这样触发测试匹配用户实际体验的。

运行时，定期 tail 输出以向用户更新它在哪个迭代以及分数看起来如何。

这会自动处理完整的优化循环。它将评估集分为 60% 训练和 40% 保留测试，评估当前 description（每个查询运行 3 次以获得可靠的触发率），然后调用 Claude 根据失败的内容提出改进。它在训练和测试上重新评估每个新 description，迭代最多 5 次。完成后，它在浏览器中打开 HTML 报告，显示每次迭代的结果，并返回带有 `best_description` 的 JSON - 根据测试分数而不是训练分数选择以避免过拟合。

### Skill 触发如何工作

理解触发机制有助于设计更好的评估查询。Skill 以其 name + description 出现在 Claude 的 `available_skills` 列表中，Claude 根据该 description 决定是否咨询 skill。重要的是要知道 Claude 只为它自己无法轻松处理的任务咨询 skill - 简单的单步查询如"读取这个 PDF"可能不会触发 skill，即使 description 完全匹配，因为 Claude 可以直接用基本工具处理它们。复杂、多步骤或专业化查询在 description 匹配时可靠地触发 skill。

这意味着你的评估查询应该足够实质，以便 Claude 实际上会从咨询 skill 中受益。像"读取文件 X"这样的简单查询是糟糕的测试用例 - 无论 description 质量如何，它们都不会触发 skill。

### 步骤 4: 应用结果

从 JSON 输出中获取 `best_description` 并更新 skill 的 SKILL.md frontmatter。向用户展示前后对比并报告分数。

## 核心循环总结

再次强调核心循环：

- 弄清楚 skill 是关于什么的
- 起草或编辑 skill
- 在测试提示上运行带 skill 的 Claude
- 与用户一起评估输出：
- 创建 benchmark.json 并运行 `eval-viewer/generate_review.py` 帮助用户审查它们
- 运行定量评估
- 重复直到你和用户满意
- 打包最终 skill 并返回给用户
