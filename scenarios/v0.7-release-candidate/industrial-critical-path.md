# 0.7 产能与交付计划 / Production and delivery plan

先让共用上游达到可复制的产量，再按 Caph 的实际收货、发射和吸收速率扩建。旧线优先处理能通过一次明确改动恢复现成产能的故障。例如，原生分拣器 **2266** 从紫矩阵改筛石墨后，原钻石炉重新工作。随后两个 600 tick 原生窗都测到钻石 **5 产／5 耗**，黄矩阵 **5 产／4–5 耗**。同样的办法不适合长距离混线。铜矿实收 **70→214**，旧铜炉仍约 **30 铜／游戏分**，另一个电路板装配机继续缺铜。新增铜、铁及常用中间品应采用短路径和独立进出料，保留正在工作的旧物流。 [现场证据](recovery-2026-12-01.md)

Expand shared inputs first, then size further copies from Caph's physical arrival, launch and absorption rates. A verified single change can reclaim an old line quickly. Restoring the graphite filter on sorter **2266** restarted the existing diamond furnace. Two Native windows each recorded **5 produced and 5 consumed** for diamonds, and yellow matrices ran at **5 produced and 4–5 consumed**. The copper delivery moved the receiver from **70 to 214**, while the old smelter stayed near **30 ingots per game minute** and the other board assembler lacked copper. Build short, independent input and output paths for the added copper, iron and shared intermediates. [Live evidence](recovery-2026-12-01.md)

| 阶段 / Stage | 施工与生产 / Factory work | 决策所需读数 / Measurements for the next decision |
| --- | --- | --- |
| 原料和供电 / Inputs and power | 扩煤、铜和后续铁硅。复用可供料的行星站及独立仓口，按实测工作负荷建立模块所需供电。氢优先支撑红矩阵、卡西米尔及燃料；气采解锁后同步推进轨道采集器和重氢供给。 / Expand coal and copper, then iron and silicon. Use existing stations and distinct ports where they provide the required feed. Prioritize hydrogen for research, Casimir crystals and fuel. Commission orbital collection and deuterium supply as the technology unlocks. | 各原料的净生产、到站量、电网满足率及常态输出。 / Net production, physical deliveries, power service and sustained outputs. |
| 共用模块 / Shared modules | 原生快照 **140941351** 在 **95** 页读齐 **9428** 个唯一实体。铁块、钛块、晶格硅、磁线圈及处理器有库存，电动机、涡轮、超磁环和钛合金成品稀缺。按 Foundry 拆分铜熔炼、齿轮／电动机／涡轮、超磁环、钛合金和处理器；按外供能力逐段部署。 / The 95-page Native snapshot found 9428 unique entities. Stock exists for iron, titanium, crystal silicon, coils and processors. Add modules for copper smelting, gears, motors, turbines, rings, alloy and processors against measured external supply. | 例如 240 铜／游戏分需 4 座电弧熔炉、240 铜矿及 1.44 MW；60 涡轮／游戏分含齿轮、电动机共 12 台，需 360 铁块、240 磁线圈及 3.24 MW。额定值用于施工和供料规划，实产由 Overseer／Governor 观察。 / Foundry sizes 240 copper per game minute at four smelters, 240 ore and 1.44 MW. The 60-turbine segment including gears and motors is 12 machines, 360 iron, 240 coils and 3.24 MW. Compare measured output to the rated plan. |
| 科研与高级产物 / Research and late products | 让气采、光子、应力所需矩阵尽可能不停料。保留高阶量子芯片供引力矩阵、火箭和 150 件生产线。到光子对应科技时保障主科研绿矩阵送达，解锁后立即试收临界光子、做反物质和后续白矩阵。 / Keep matrices flowing for gas, photon and stress research. Share the quantum line among green science and rockets, taking advantage of the already built 150-object line. Restore active green delivery for photon research, then start critical photons, antimatter and white matrices. | 队首实际上传速度、每色矩阵到站和消耗、世界原生科技等级。 / Actual research-point uploads, delivery and use of each matrix, and Native tech levels. |
| 发射与建球 / Launch and sphere | 使用已完成节点和当前应力容许范围开始交付。标准模块同时给壳面与戴森球组件供帆。根据实际落壳速度扩弹射器、火箭井和跨星船队。 / Start delivering to existing nodes within the unlocked latitude. Allocate sails to both cells and sphere components and scale launchers and freight from useful delivery. | 以每现实小时实到结构点、实填壳格为主，单列在途、损耗及壳层几何。 / Count actual structure and shell cells per wall hour, recording transit, losses and geometry separately. |

按整层原生预算，历史剩余量为 **19,219** 枚火箭和 **344,848** 件壳面太阳帆。正常组件链还需 **115,314** 件太阳帆，合计约 **460,162** 件；最新实际交付变化应从新鲜球层切面重算。采样测得 **10.3–10.7 游戏 tick／现实秒**。以较高端估算，三天完成当前物料规模相当于平均每游戏分钟约 **600 件总帆、25 枚火箭**，其中接近 **150 帆／分**供组件。单条现有帆线约 **24 帆／游戏分**，因而只在这条线上减少读请求无法收敛整体工期。这里以三天换算产能量级，实际顺序根据供料和交付调整。 [整球原生预算](sphere-geometry-proof.md)

The recorded Native budget was **19,219** rockets and **344,848** shell sails. Standard sphere components add **115,314** sails for about **460,162** gross. Recompute the remainder after new deliveries. The observed game advanced **10.3–10.7 ticks per wall second**. At the faster measured rate, putting this material volume through in three real days would require roughly **600 gross sails and 25 rockets per game minute**, with about **150 sails per minute** going to components. The original sail line was near **24 per game minute**. The three-day calculation sizes the throughput gap. [Native sphere budget](sphere-geometry-proof.md)

最近冷读后该段实测约 **7.3 tick／现实秒**，相同物量换算约 **876 帆、37 火箭／游戏分钟**。原 Caph 只有一座弹射器和一口火箭井，四轮最新统计都未见火箭或帆的新增产出。母星原跨星站 **7536** 已用槽运组件、芯片、处理器、氘棒和合并器，母星帆仓实存 **1650**。应先核出货与接货两边的原生可用槽位、弹射时段、吸附和在途。让已有库存开始实际交付的同时扩上游，便于测出下一处真正卡点。 / The post-cold run measured about **7.3 ticks per wall second**, which would raise the same illustrative sizing to **876 gross sails and 37 rockets per game minute**. Caph's observed single ejector and silo are part of the delivery constraint. Four new Native samples showed zero new rockets or sails there. Home's existing export station already assigns its slots to five intermediates, while its sail warehouse contains **1650**. Verify spare receiving and shipping capacity, launch windows and absorption when bringing that stock into useful delivery. [Live evidence](recovery-2026-12-01.md)

**140956781** 的完整原生科技切面中，按范围核对有 **132** 个尚未达标且需矩阵的记录。按每条记录的剩余科研点比例核算，白矩阵配方另各需一件基础矩阵。下表是带量计划，制造及科研实际消耗仍取原生读数。/ The complete **140956781** cut had **132** in-scope unfinished Native tech records that require matrices. The estimate prorates each record by remaining research points. Ordinary white production also consumes one of each colored matrix per white. Track actual use in the Native game.

| 矩阵 / Matrix | 直接科研估计 / Direct research estimate | 含白矩阵投入 / Including white inputs |
| --- | ---: | ---: |
| 蓝 / Blue | 143,732 | 251,432 |
| 红 / Red | 147,762 | 255,462 |
| 黄 / Yellow | 133,314 | 241,014 |
| 紫 / Purple | 100,824 | 208,524 |
| 绿 / Green | 79,551 | 187,251 |
| 白 / White | 107,700 | 107,700 |

首个可复制样板是自有现场原生导出的 **30 对象**帆模块，含棱镜、光子合并器、帆装配机、**17 带、8 分拣器、2 仓**。原生明确拒绝导出附着配送器的玻璃仓 **7731**。独立导出的选区把玻璃和投入仓入料留作图外连接，模块还需电路板及石墨烯。零部件已正常制备。先让一份副本通过 Native 选址、供电、扣料与连接并收到真实成品，再根据能供料和发射的速率复制。私有蓝图文本 SHA-256 为 `388C3AAF29D233554EA82ACDF09438627790A3B935DEB04E64CB5C12C5E9C002`。 [现场证据](recovery-2026-12-01.md)

## 批次工时与实际吞吐 / Batch timing and physical throughput

**083d9e2b** 主档恢复首笔到保存独立煤仓 **141106435**，耗时 **803.086 s**。唯一写者 **486** 次有回复工具调用，实际往返 **120.011 s**，其中 **173** 次会话与 **89** 次玩家读取共 **64.678 s**。**11** 次移动原动作合计 **66.748 s**，**5** 次建造原动作 **66.271 s**，**6** 次普通保存 **4.559 s**，均以受理请求发出到终态首次读回计。往返与原动作历时存在重叠。预检明确拒绝 **5** 次，均是同一石矿带阻挡，零施工扣料。

批次投递到各自终态的时段合计 **272.615 s**，其余 **530.471 s** 内同一游戏继续推进。进一步把已证移动、用料和分段检验封成可续接批次，在游戏生产时规划下一项工作。审计 JSON SHA-256 `2FFCF6CC9D378C329AB56E2268DDA52D3AF1389611CD37FE7D7A9BE9199AD8F8`，截至该 Save 的原 RPC 前缀 **694** 行，SHA-256 `926965E638F306E8BCE5350290533BEAFC767668F17FC8928F24F27AB1A3ECDF`。

The 13-minute recovery-to-warehouse window contained about two minutes of MCP round trips and roughly nine minutes between staged batches. Accepted movement, build and save durations overlap the round-trip total. Queue validated repeatable work ahead of the caller while using fresh Native checks at execution.

煤仓 **9437** 的三个独立样本含 **76、84、93** 煤。煤场投用前最后 **600 tick** 窗 **47 产／57 耗**，投用后 **141109460–141110059** 为 **62／38**。目前新煤到达专仓，整网仍须测与原站共同工作后的实际到货。氢供应 **918** 实库 **518→358**，接收端 **7579、8877** 实派 **2／3** 台，继续追踪在途、到站和正常消耗。该期间母星的三个统计窗均未见新产引力矩阵、太阳帆或火箭。 **2302** 已在 **141109148** 原生满级，**1505** 上传恢复到 **70202/360000**。 [接续原件](recovery-2026-12-01.md) [最新科技记录](technology-native-observation-2026-12-03.json)

原生制齐 **2 配送器和 6 机**后保存 **141112789**。闭写者和同进程附接证明留存，结转 **316841** 请求包括 **162** 次刚核只读。**141113827** 新 **9440** 本地供应、**9439** 本地需求，六机实装。**141114155–141114915** 源仓 **118→52→0**，接收仓 **0→63→130**，原站 **8283** 中段 **3→11**，红线站当中实有 **9 煤**。最新 **600** tick 窗煤 **39 产／60 耗**，库存调拨能到站，当前持续产量仍需扩。同切两端实有 **125／207 氢**，后续原料出带 **8633** 与筛入 **6902** 的 **6913** 见实货。原生统计 **1 卡西米尔、1 位面过滤器、2 引力矩阵**，**4103 8304/300000**。附接、批次和最新窗口原件 SHA-256 分别为 `461E504D65342206E353EE8872C9A77588B47C46D868D229C2E831210D2A8492`、`38F6CE0B32D3FE9FC0ACC8FBD053743D79631BF54A434C3CF879D5F2A556732A`、`D404A8760FBC28E86074348175DAE771496117C0BC6A069AEB1BD3206B858BE3`。

自有且已在游戏中建过的 **150** 对象原图，经相同 Native 签名和往返导出校验，提取共享仓、双熔炉、四分拣的独立子图。铜版保留相对布置、连接、配置，只换铜配方和两种铜筛选。紧凑单区样板 SHA-256 `2FDB139EB2EF633AB07FB5853ECA84C02848DAEF1F96D1B46EF1C06097452B8F`。原生 Foundry 两组额定 **240 铜／游戏分、1.44 MW**，以实测出货为准。新原生选址、场外原矿及供电待核。原 150 图用于高级产线的完整候选实机验收。

The first reusable module is a **30-object** Native export from the working factory, with prism, combiner and sail assemblers, **17 belts, 8 sorters and 2 warehouses**. Native export refused the glass warehouse because it had an attachment. The smaller explicitly selected export exposes the actual glass and feed boundaries. Wire those for glass, boards and graphene. Construction parts are ready. Measure first output and feed rate from a paid copy before issuing multiple copies. [Live evidence](recovery-2026-12-01.md)

执行耗时以原 RPC 发出与回执时间对齐。`r7-live39` 共 **1774** 请求、墙钟 **4549.8 秒**，RPC 等回执累计约 **95.2 秒**。24 个已观测的移动原动作等待 **703 秒**，10 个制造 **279 秒**，3 个普通建造 **107 秒**。调用耗时和原动作等待部分重叠，不能相加成总耗时。优先一次选址覆盖多机、合并同可及范围的备料、按原生批次施工，通过同一动作 ID 观察终态。保留必要读取、存档和回执，减少重复提交不改变物料、科技或游戏时间。 [现场证据](recovery-2026-12-01.md)

Request dispatch and response timestamps for `r7-live39` show **1774** requests over **4549.8 wall seconds**, with about **95.2 seconds** of RPC time. Action waits were **703 seconds** for 24 moves, **279 seconds** for 10 crafts and **107 seconds** for 3 builds. RPC time overlaps some action waits. Prioritize site layouts covering many machines, collect supplies within one reachable area and let the local executor submit Native batches and follow their original IDs. [Live evidence](recovery-2026-12-01.md)
