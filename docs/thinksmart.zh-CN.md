# ThinkSmart Systems 生态总纲

[English manifesto](manifesto.md) · [产品原则](product-principles.md) · [架构分工](ecosystem-architecture.md) · [2026 年 12 月进展](progress/2026-12.md)

> 记住你在意的问题，提前做好可核验的工作，把好方法变成你自己的工具。

读年报的人想知道去年的判断还站不站得住。设计零件的人想知道换一个电机还能不能装上。两人今天都知道该问什么，困难在于几个月后材料变了，还得自己记起问题、找齐依据、再做一遍检查。

ThinkSmart Systems 要做一组安静、本地优先、可编程的个人工具。**人的理解可以积累，做事的方法也可以积累。** 每次使用，都应该让下一次判断或创造更容易。

## 我们希望增强人的哪些能力？

**Slowpage 帮人积累知识，M3 帮人形成和检验洞察，Cadio 帮人改变现实世界。** 从散落的批注到可重读的原文，从看似合理的解释到经得起反例的判断，从脑海里的构想到可以测量、测试并据以制作实物的设计，三个产品各有自己的价值。

**Alan 提供贯穿其中的可编程智能。** 阅读时帮人理解一段话，研究时找出一个反例，设计时写出一个检查工具。人可以从任何地方开始。一次装配失败、一份出乎意料的财报，也能让人带着更好的问题回去读原文。

## 四个产品，各自贡献一条原则

- **Slowpage 让人回到原文。** 一条批注要能把读者带回当时产生疑问的那一句。每个产品都应让人找得回依据。
- **M3 让判断经得起时间检验。** 保留当时知道什么、不同意见和改变看法的条件。每个产品都应区分事实、推断和人的选择。
- **Cadio 让方法成为工具。** 解开一次配合问题，可以顺手留下一个换参数就能再用的建模工具。每个产品都值得问，什么做法应该留下来？
- **Alan 让委托能跨时间继续。** 在约定范围内辨认变化、准备结果，到了真正需要取舍的时候再请人决定。每个产品都应珍惜人的注意力。

## 一条共同的产品验收标准

下次条件发生变化，用户能否少做一次查找、抄写或重算，同时更容易回答三个问题——**哪里变了？依据在哪？还需要我决定什么？** 如果什么都不用做，允许用户直接离开。

---

## 最近真正发生了什么

**主线快照　／　重点回看 12 月 9 日至 16 日　／　合入、提案和实机验收分开记录**

### Alan　从一次对话走向能继续的工作

命名工作可以从项目记录恢复或分叉。应用接入、按工作范围限制挂载、隔离检查及受审交接都有了主线实现。[工作连续性 #1339](https://github.com/thinksmart-systems/alan/pull/1339) · [应用 SDK #1333](https://github.com/thinksmart-systems/alan/pull/1333) · [交接 #1365](https://github.com/thinksmart-systems/alan/pull/1365)

[ADR-0070](https://github.com/thinksmart-systems/alan/pull/1370) 已接受主动计算方向。[首个观察提案](https://github.com/thinksmart-systems/alan/pull/1369) 只进入设计评审。跨仓自动观察、常驻服务和临时应用仍需独立验收。

### Cadio　几何变更可以审查，下一步让 Agent 造工具

Rust 设计源、语义选择器、模型版本、计划执行与按变体重放，让人可以核对改的是哪个特征、各个变体是否仍成立。[选择器 #161](https://github.com/thinksmart-systems/cadio/pull/161) · [命令栏 #173](https://github.com/thinksmart-systems/cadio/pull/173) · [变体评审 #200](https://github.com/thinksmart-systems/cadio/pull/200)

[核对时仍开放的 #190](https://github.com/thinksmart-systems/cadio/pull/190) 尝试让自定义特征展开为标准建模记录。由 Agent 独立写出新工具、通过验证、再由另一个项目复用，仍需单独证明。

### M3　从看财报走向跨期纠错

本人签字绑定当时的摘录和快照，疑点可以写成复查条件，Alan 的反例与本人意见并存。“今天”能区分查完无事、覆盖不足和待复查。[证据 #93](https://github.com/thinksmart-systems/m3/pull/93) · [条件 #94](https://github.com/thinksmart-systems/m3/pull/94) · [分歧 #96](https://github.com/thinksmart-systems/m3/pull/96)

[跨期无头测试 #99](https://github.com/thinksmart-systems/m3/pull/99) 已合入。[每股股东盈余复查](https://github.com/thinksmart-systems/m3/blob/f3e5e63619af8e17fc0690cbedcb617cc2924b3f/crates/m3-cli/src/monitor_cmd.rs#L100)可由 CLI 发起，尚未确认桌面自动触发。方法验证、资金比较和有限资金模拟以核心和 CLI 为主，桌面仍有缺口。[现行路线](https://github.com/thinksmart-systems/m3/blob/f3e5e63619af8e17fc0690cbedcb617cc2924b3f/ROADMAP.md)止于模拟。

### Slowpage　打开一本书，接着上次的问题读

启动可恢复阅读位置，从保存的段落继续。批注跟着原文走，读者按需在页边问 Alan。近期也改进了断行，并将应用接入迁到独立 Host。[阅读体验 #167](https://github.com/thinksmart-systems/slowpage/pull/167) · [排版 #166](https://github.com/thinksmart-systems/slowpage/pull/166) · [接入 #171](https://github.com/thinksmart-systems/slowpage/pull/171)

这条路径把提问留在阅读现场。把一段话交给另一款应用、日后再从那里精确返回，仍是待验证的体验。

---

## 两种能力，一起设计

**主动性决定何时做　／　可编程性决定下次还需不需要重做**

### 先拿 Cadio 做一次完整示范

> A programmable geometry system where agents can build the modeling tools themselves.

[现有电机板示例](https://github.com/thinksmart-systems/cadio/blob/a7f0189cb41f3e520d6544cfa6694c1f02df6255/website/film/tests/fit.rs)给出了起点。22 mm 的定位凸台放不进 21 mm 的孔。要求每侧留 0.20 mm，孔径就应为 22.4 mm。仓库已经用 16、22、30 mm 三种尺寸检验间隙，并对照实体体积。

1. **这次把零件做好。** 用户确认配合要求。Agent 给出源代码差异，Cadio 内核重建并给出测量值。用户在模型上审查结果。
2. **下次让别人也能做。** 让 Agent 把做法写成有参数、有适用范围、有失败用例的建模工具。换另一块板、输入新尺寸，使用者无需重新解释公式。缺少创作插件时，仍能审查已保存的几何记录。
3. **再下一次自动复查。** 若用户委托跟踪设计变更，Alan 在新版本出现后安排复查。Cadio 逐个验证受影响的变体。只把不合格或无法验证的那一个交给设计者，附尺寸、容差和对应特征。

第一步已有几何测试。Agent 创作与主动复查仍待验收。生成的代码要经过隔离测试与审查，工具作者无权自行放宽公差或把新工具装到其他项目。

### 如何决定一件工具该活多久

- **一次性结果**　输出一次测量、一份摘录或一个差异即可解决，直接回到原处。
- **临时工具**　需要反复改参数、比较几种方案时，再提供临时视图。关掉后，获准保留的结果回原应用，访问随任务结束。
- **长期工具**　第二个真实任务能复用，且有人维护输入、版本、测试和退出方式，才建议保存。安装、持续观察和扩大权限分别决定。

同样的原则可以用在 M3 的复查条件或 Slowpage 的对读方法。用户可以只留下方法，永远不安装新应用。

---

## 一条跨产品的用户旅程

**建议试点　／　Slowpage × M3 × Alan　／　用虚构的青禾会员店做离线样例**

> “会员费收入增加，真的说明老会员更愿意续费吗？”

### 今天，疑问只写一次

读者在 Slowpage 的年报里圈出会员费收入增长的句子，写下疑问，主动选择“交给 M3 复查”。预览列出将带走的摘录、来源版本、位置和本人问题。其他书籍、整本笔记和后续阅读记录留在 Slowpage。

M3 收到一条**待核材料**，核对公司、期间和原始披露。Alan 受托查找反例，比如新增门店也可能带来增长。读者保留自己的解释，并确认下一期要核对老会员续费率。原文、模型推断和本人判断各有出处。

### 下一期，先查清再打扰

- **披露了同口径数据。** M3 按本人条件复查。若条件触发，“今天”只出现一条记录，列出旧判断、新证据和原文入口。由本人决定维持、修正或继续等。
- **只披露了会员费总额。** 续费率保持未知，记录缺口。不能用总额替代留存，也不能把未查明显示成一切正常。
- **同一份报告被重复收到。** 不重复提醒。若是修订版，保留原版本，再核对变化。撤回委托后停止后续读取。

### 这条旅程哪里值得做，哪里该停

先用一份双方都能核对的公开材料，手动传递一次最小摘录，验证能从 M3 回到正确版本、正确段落。暂时不接后台监听。没有可核验来源时，只留作个人笔记。

**成功标准**是同一个问题只写一次，下一期不用重新找原件，用户仍然亲自作判断。若直接在 M3 打开原件更快，就保留单应用路径。Cadio 不必参与这条流程，它验证的是方法复用。

[案例来源 · M3 设计原则](https://github.com/thinksmart-systems/m3/blob/f3e5e63619af8e17fc0690cbedcb617cc2924b3f/docs/design-principles.md)　[阅读锚点 · Slowpage](https://github.com/thinksmart-systems/slowpage/blob/36d0b4d60994219a81123c80114ab44ad506a60e/apps/macos/src/visit/selection.rs)　[覆盖记录 · M3](https://github.com/thinksmart-systems/m3/blob/f3e5e63619af8e17fc0690cbedcb617cc2924b3f/crates/m3-core/src/today_review_coverage.rs)

---

## 共享什么，由谁负责

**架构与体验　／　应用各自成立，协作时只交接任务所需的内容**

三个领域应用均引用同一版  [alan-app-sdk](https://github.com/thinksmart-systems/alan/tree/49327adec9757009b652f38cc822b03fed44ba18/crates/app-sdk)，通过 aP 文件接口暴露各自的领域对象，各自管理前台 Alan Host。共同的技术基础已经存在。跨应用读取仍需授权。

### 工作交接时，先回答四个问题

1. **正在处理哪个对象？** Slowpage 指向书、版本与段落。M3 指向公司、披露期间与判断版本。Cadio 指向文档修订、特征与变体。目标变了先复核，找不到就说明缺口。
2. **什么允许带过去？** 来源由用户选定，目标有明确接收范围。引用本身不授予读取权限。外部模型能看见什么也要说清，本地保存无法单独保证内容从未外发。
3. **谁能断言结果成立？** Slowpage 定位原文，M3 用 Decimal 核算财务数据，Cadio 内核在支持范围和容差内验证几何。Alan 可以发起调查、寻找反例、编写候选工具，接受与否由相应领域验证。
4. **谁负责下一步？** 应用已有的检查和去重继续由它负责。Alan 管理明确委托的工作范围、预算、暂停和恢复。执行前重核权限，结果不明先对账，避免重做。长期保留和对外动作需要相应授权。

### 统一交互习惯，保留各自最好的界面

- **无事时安静。** 已授权、可核验的准备工作留记录。无法检查时说清漏了哪里。影响目标时才升级为需要处理的问题。
- **有事时回到对象。** 读书在页边，投研在“今天”，设计在特征和差异视图，开发在项目收件箱。同一件事只让一个地方负责提醒。
- **需要决定时给足依据。** 展示发生了什么、证据、未知项和下一步。用户能纠正、停止、回到原件，关键判断保留署名。

先共享用例和验收样本。两个实际调用方重复同一逻辑时，再评估是否纳入 SDK。暂缓统一业务数据库、全局事件总线和强制通用聊天界面。

[应用边界 · ADR-0069](https://github.com/thinksmart-systems/alan/blob/faff15abc0105310cb9bff62e7acfb4e02dabdb2/docs/adr/0069-app-fileserver-and-thin-ap-client.md)　[交付顺序 · ADR-0068](https://github.com/thinksmart-systems/alan/blob/faff15abc0105310cb9bff62e7acfb4e02dabdb2/docs/adr/0068-personal-computing-and-composable-intelligence.md)　[主动性 · ADR-0070](https://github.com/thinksmart-systems/alan/blob/faff15abc0105310cb9bff62e7acfb4e02dabdb2/docs/adr/0070-proactive-personal-computing.md)

---

## 首轮协作，从一次真实修复开始

**建议顺序　／　每一步都能单独检验，后一步不作为前一步的完成条件**

### 01　先让一次修复惠及其他仓库

[M3 #70](https://github.com/thinksmart-systems/m3/pull/70) 已把角色说明改写到 `persona/ROLE.md`。[Slowpage](https://github.com/thinksmart-systems/slowpage/blob/36d0b4d60994219a81123c80114ab44ad506a60e/apps/macos/src/alan/runtime.rs#L180-L190) 在本次核对的版本中仍写根目录 `AGENT.md`，所查 [Host 读取路径](https://github.com/thinksmart-systems/alan/blob/faff15abc0105310cb9bff62e7acfb4e02dabdb2/crates/agent-engine/src/prompts/definition.rs#L155-L195) 从 `persona/` 取内容。[Cadio 这条启动路径](https://github.com/thinksmart-systems/cadio/blob/a7f0189cb41f3e520d6544cfa6694c1f02df6255/crates/cadio-app/src/shell_nsh/alan_bar.rs#L429-L435) 未指定角色目录。这是静态证据，已安装 Host 的行为还要复现。

**先由 Slowpage 验证并修复。** 用可辨认的测试指令核对书架和页边两个入口的实际模型输入。保留修复前样本，再按 [Alan 观察设计](https://github.com/thinksmart-systems/alan/blob/faff15abc0105310cb9bff62e7acfb4e02dabdb2/openspec/changes/add-proactive-workstream-observation/design.md)另行评审离线回放。预期只命中旧版 Slowpage，修复后归零，重复事件无新增，缺资料明确标记。无需安装监听器。

### 02　两条产品实验各拿出一份可复查的结果

**Cadio × Alan**　请 Agent 为第二块电机板构造工具，用未见过的尺寸及一个不支持的输入验收。保留代码差异、检查结果和拒绝原因。换一位使用者，观察他能否独立复用。

**Slowpage × M3**　用两期材料做一次“从段落到复查再回到段落”。先比对手工路径与交接路径的操作数、定位错误和遗漏，再决定是否值得由 Alan 受托跟进。M3 另补真实桌面复查证据。

### 03　让组织层维护方向，各仓库维护事实

组织的 [总纲](manifesto.md) 维护长期方向，[进展](progress/) 按日期记录交付证据。[官网](https://thinksmart.systems) 与 [组织简介](https://github.com/thinksmart-systems) 介绍产品和理念。各仓库继续拥有路线、规范、变更与验收。共享工程流程留在 skills。

**每次跨仓评审都展示同一组证据。** 拿同一任务对比少了几步、漏了几项、打扰几次、是否能重做、模型花费多少。附一个失败样例。若没有改善，就停止推广。

建议每两周一起复盘一个真实任务。提出需求的产品负责演示前后差异，接收方验证结果，Alan 只承接已证实的通用需求。没有跨仓问题时，各产品照常独立发布。

---

**核对范围**　2026-12-16 的远端 main、代码、设计与 PR 记录。未运行产品、模型或跨应用实验。下列修订为本次判断的依据，后续状态可能变化。

[Alan faff15ab](https://github.com/thinksmart-systems/alan/tree/faff15abc0105310cb9bff62e7acfb4e02dabdb2)　[Cadio a7f0189c](https://github.com/thinksmart-systems/cadio/tree/a7f0189cb41f3e520d6544cfa6694c1f02df6255)　[M3 f3e5e636](https://github.com/thinksmart-systems/m3/tree/f3e5e63619af8e17fc0690cbedcb617cc2924b3f)　[Slowpage 36d0b4d6](https://github.com/thinksmart-systems/slowpage/tree/36d0b4d60994219a81123c80114ab44ad506a60e)
