# 0.7 产能与交付计划 / Production and delivery plan

先让共用上游达到可复制的产量，再按 Caph 的实际收货、发射和吸收速率扩建。旧线优先处理能通过一次明确改动恢复现成产能的故障。例如，原生分拣器 **2266** 从紫矩阵改筛石墨后，原钻石炉重新工作。随后两个 600 tick 原生窗都测到钻石 **5 产／5 耗**，黄矩阵 **5 产／4–5 耗**。同样的办法不适合长距离混线。铜矿实收 **70→214**，旧铜炉仍约 **30 铜／游戏分**，另一个电路板装配机继续缺铜。新增铜、铁及常用中间品应采用短路径和独立进出料，保留正在工作的旧物流。 [现场证据](recovery-2026-12-01.md)

Expand shared inputs first, then size further copies from Caph's physical arrival, launch and absorption rates. A verified single change can reclaim an old line quickly. Restoring the graphite filter on sorter **2266** restarted the existing diamond furnace. Two Native windows each recorded **5 produced and 5 consumed** for diamonds, and yellow matrices ran at **5 produced and 4–5 consumed**. The copper delivery moved the receiver from **70 to 214**, while the old smelter stayed near **30 ingots per game minute** and the other board assembler lacked copper. Build short, independent input and output paths for the added copper, iron and shared intermediates. [Live evidence](recovery-2026-12-01.md)

## 2026-12-20 当前运行后的实测 / Latest post-recovery observations

- **Overseer 读取已修复。** 同源 68980abc 现场读数在 18:48:00 和 18:48:27+08:00 分别核对 production 与 diagnostic bundle 接口；两个接口均返回完整 4/4 项、600 tick 窗和 10 个请求物品，无 nextCursor，也未复现 SERVER_BUSY。该结果覆盖本次限定切面，不代表全部工业诊断或 0.7 验收完成。 / **Overseer reads are repaired.** Same-source 68980abc field reads at 18:48:00 and 18:48:27+08:00 checked the production and diagnostic-bundle interfaces. Both returned complete 4/4 records over a 600-tick window for 10 requested items, with no nextCursor and no SERVER_BUSY. This verifies the observed bounded cuts, not every diagnostic or all 0.7 acceptance.
- **科研与 Caph 补给。** 最新原生研究范围为有限／一次性科技 112/221。Caph 物流已记录两批氘棒，分别 13 和 3 根；另有 12 个框架与 4 个芯片装入出货包。最新已核实普通保存边界为 143121767；除非后续完整保存证明，不把之后的研究和装货观察算入该保存。戴森球仍未完成。 / **Research and Caph supply.** The latest Native research cut records 112/221 in-scope finite or one-shot technologies. Caph logistics records two deuterium-rod batches of 13 and 3, and an outbound package containing 12 frames and 4 chips. The latest verified normal-save boundary is 143121767; do not attribute later research or packing observations to that save without a newer complete-save proof. The Dyson sphere remains incomplete.

## 2026-12-20 前序产线观察 / Earlier production observations

- **科研与保存边界。** 最新核实的保存为 142877011。科技 3311 于 142721321、3102 于 142811473 解锁；较新的 Native 读回确认 1105 与 1802 已完成，范围内有限／一次性科技为 109/221、可重复科技达到首级 0/7。新保存边界早于 1105/1802 完成读数；后续科技进度尚未由更新保存覆盖。阶段进度不等于全科技验收。/ The latest verified save is 142877011. Technologies 3311 and 3102 unlocked at 142721321 and 142811473. A later Native read confirmed 1105 and 1802 completed, bringing the in-scope finite/one-shot total to 109/221; repeatable technologies at their first tier remain 0/7. The new save boundary predates the 1105/1802 completion reads, so the later research progress is not covered by a newer verified save. This is stage progress, not full technology acceptance.
- **815 石墨过滤分拣。** 新鲜物料切面 142685081/095 读到来源仓 727 有 3000 × 1202 与 1500 × 1203，配方 98 的目标仓 814 有 4 × 1203 与 1 × 1202。原动作在 142685099 成功将分拣器 815 从筛选物品 1203 改为原生无筛选状态；142701477 读回无筛选、路线 727→815→814 保留且分拣器无携货。后续已保存至 142877011。/ Fresh material cuts at 142685081/095 read 3000 × 1202 and 1500 × 1203 at source store 727, and 4 × 1203 plus 1 × 1202 at recipe 98 destination store 814. The original action succeeded at 142685099, changing sorter 815 from filter item 1203 to Native unfiltered state. Readback at 142701477 showed it unfiltered, the route 727→815→814 retained and no held cargo. A later save reached 142877011.
- **Caph 补给。** 7536 于 142819829 装入 50 个翘曲器，机甲持有量 52→2；142820797 普通保存。处理器航槽随后停发。142869261 的船货观察有 13 根氘棒，Caph 星际站 2 于 142871448 从 3 增至 16。Caph 本地站 133 的处理器库存从 441 增至 668；142872539 已发起本地配送。最新保存边界 142877011 晚于这些到货和发运观察，但早于 1105/1802 科技完成读数。戴森球未完成。/ **Caph resupply.** At 142819829, station 7536 loaded 50 warpers and mech inventory fell from 52 to 2, followed by an ordinary save at 142820797. The processor slot was later stopped. A ship observation at 142869261 carried 13 deuterium rods, and Caph interstellar station 2 rose from 3 to 16 at 142871448. Processor stock at local Caph station 133 rose from 441 to 668. Local delivery was dispatched at 142872539. The latest save boundary, 142877011, is after these arrivals and dispatch but before the 1105/1802 completion reads. The Dyson sphere remains incomplete.
- **生产诊断阻塞。** Overseer 生产诊断在此前切面 142712035 可用；新增两台分拣后，142712723 与 142713543 的独立新鲜读取返回 SERVER_BUSY，单物品请求同样失败。产品修复 68980abc 已通过准确产品 CI 50602316676，源码改为每工厂一次有界分拣器索引，但尚未安装或实机验证。只有新同源实读成功后，才可关闭此阻塞。/ Overseer production diagnostics worked in the earlier cut at 142712035. After two sorters were added, separate fresh reads at 142712723 and 142713543 returned SERVER_BUSY; a single-item request also failed. Product fix 68980abc passed exact product CI 50602316676 and changes the source to one bounded sorter index per factory, but it is not installed or field-verified. Close this blocker only after a fresh same-source Native read succeeds.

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

**第二富油厂双出口实物。** `r7-live50` 在原生证明旧候选仓空且无连接后正常回收，在另一干地点重建并付料连接精炼油筛分拣 **9499**，原动作及保存记录均保留。**141306422–430** 炼厂 **9484** 满供工作，独立氢仓 **9496** 实有 **22 氢**、油仓 **9498** 实有 **5 精炼油**，分拣实际携带 **1 精炼油**；网 4 满供。该快照证明两种产物实出，不证明长时净产量或氢已到红矩阵。/ Both separate refinery outlets hold physical product after normal paid construction and save; sustained net production and delivery to research still need measurement.

**真实后续样本。** 独立六次采样首末 **141308576→141310140**、约 **210.6** 现实秒，仓 **9496** 的氢 **31→37**，仓 **9498** 的精炼油 **32→52**，炼厂自身精炼油缓冲 **29→22**，每个抽样点炼厂均处于工作状态。仓与机器并非同 tick，分拣携带量亦需单列，故这些是观测库存变化，不能冒充完整净产量或已送达科研。/ Six separate observations show the two output depots accumulating while the refinery works; asynchronous snapshots and carried cargo preclude claiming an exact total net rate or research delivery.

**新增配送和并网套件已制成。** 实取 **40 铁、30 线圈、42 玻璃、12 处理器、4 引擎**后正常制造并保存，**141317513** 机甲实有 **2 配送器、4 配送机、1 小仓、2 无线塔**，无材料保留。结合前后背包与领取守恒，实耗 **28 铁、4 石材、56 线圈、42 玻璃、12 处理器、4 引擎、2 电塔**。原行进遇火电阻挡的失败有终态，离障及 Native 三点绕行成功后才领取材料；原动作不重放。/ The exact freight and grid kit was paid, produced and saved after a distinct observed bypass. See the following cut for the actual grid merger; hydrogen delivery remains to be proved.

**油田和主网实接。** 付料建无线塔 **9500、9501** 并保存；**141320441–447** 旧风机 **9468**、新炼厂 **9484** 与原主网研究站 **6739** 的电网 ID 均为 **5**、服务率 **1**，网需求 **492192／容量 845000 J/tick**。独立物流设备加入后的负载和实际氢到货另核。/ Two paid towers joined the refinery and existing main-grid lab, with full service at the observed cut. Verify the added logistics load and actual hydrogen delivery separately.

**新增接收端已付料、筛氢并供电。** 旧候选因分拣 `TooFar` 在受理前拒绝，空仓按原生规则回收。更近的干地受旧带占用，实际铺 **1 地基、耗 152 沙土**并保存后，重建 **9502→9503→9458**：**9503** 筛 **1120**，新需求配送器 **9504** 附于 **9502**。新增电塔 **9505** 后，**141328491** 站 **9504**、筛拣 **9503**、风机 **9466** 均在网 **5**、服务率 **1**，网 **512379／921206 J/tick**。供应端和真实派货、送达尚待观察。/ The receiver and hydrogen-filtered sorter were paid, connected and brought onto the shared grid after a bounded foundation placement. Source dispatch and arrival remain open.

**第二油田实派 48 氢。** 源仓 **9496** 的新配送器 **9506** 已实设氢供应、正常装备 **4** 架机并保存。**141329776** 同一供方切面四机各载 **12 氢**出发，源仓之后尚存 **71**；供方和需求器均实读主网 **5**、服务率 **1**。接收仓 **9502** 同期仍空，派货不等于送达；独立到货窗口继续。/ Four actual couriers carry 12 hydrogen each from the paid second-refinery supplier. The receiving depot is still empty in the contemporaneous cut, so arrival remains a separate observation.

**接收与筛氢有实物，来源和回流需核。** 独立观察 **141330555–559** 新仓 **9502** 有 **47 氢**、**9503** 实载 **1**；**141330713–717** 新仓 **46**、原源仓 **9458** 有 **3**，分拣处于返程，证实接收和实际向原仓传递。同窗口新油田四机从各载 **12** 变为空；公开单机切面没有目的地 ID，旧氢供应器也在附近，不能仅凭相关性断言每件来源或没有仓间回流。下一步以科研端净到货和配送持续状态判断，必要时调整物流。独立 RPC SHA-256 `329ACD944211676C5ABE442AE23B04F9C8E670B1180B7A40E53F5EA95E30ECB4`。/ The new receiver holds hydrogen and its sorter moves hydrogen into the original source warehouse. The same window shows the four new source couriers becoming empty, but does not expose each courier's destination. Check potential recirculation and downstream net delivery before crediting the full batch.

**最新科研和工业切面。** 独立三次观察 **141314684–141315604**，当前研究速度 **3901** 上传 **528905→530745／600000**，队列随后 **4103、1505、1523**。三个彼此重叠的母星 600 tick 窗：铁块产 **8／7／7**、耗 **12／12／12**，涡轮、太阳帆、火箭和绿矩阵均未见新增；氢产 **5／11／7**、耗 **7／7／6**。同层壳格 **557→560／1016**、结构 **154／930** 且没有在途火箭。数据不表示窗口外始终相同，但支持优先扩真实铁铜、氢和高级矩阵／火箭上游，而非按额定设备数假设产能。/ Three overlapping native windows show iron consumption above production and no new green matrices, turbines, sails or rockets on Home. The same sphere gained three cells with no in-flight rockets. These observations guide actual input and module expansion, not a claim about unobserved intervals.

**性能恢复后的瓶颈。** 新会话临时关闭原生垂直同步后，六个样本 **31.56–41.08 FPS、59.89–60.41 UPS**，实际约 **59.5 tick／现实秒**，玩家持久选项仍为开；上次稳定样本约 **7.4–7.7 UPS**。随后四个不重叠的 600 tick 母星窗中，铁块产 **7／8／7／8**、耗 **13／11／15／16**；红矩阵产 **1／2／1／2**，紫、绿、帆、火箭及涡轮均为 **0**。同球壳 **626→633／1016**，无在途火箭；**3901** 四切均 **542793／600000**。已选择正常研究 **4002 配送范围**，需要蓝红黄各 **600**；实际上传和库存持续性另核。性能变化本身不改变生产材料或模拟时钟。/ After the reversible Native render setting, actual updates reached about 59.5 ticks per wall second, with the saved preference unchanged. Four disjoint windows show iron consumption above output, scarce red matrices and no new purple, green, sails, rockets or turbines. Research speed is stalled; the logistics-range technology is being prioritized, subject to actual delivery and upload.

**一次有守恒回执的科研支线疏通。** 原红黄混带末端 **528** 两次观察均有同一对齐黄色包裹，蓝红充足但缺黄的站 **679** 前短支线 **691→687** 堆红；缺红的 **84** 不能消费该黄色尾包。正常改筛 **694／9393→6003**，原有携红仍按原目的地处理。原生预览绑定 **7** 带、**15** 红矩阵及两个相关分拣；单次回收终态证明包裹 **+15 红**并守恒。游戏中机甲现有自动科研供料随即接收，红点缓冲 **53760**、蓝黄点各下降 **240**，**4002** 已上传 **16／108000**；未重复回收，也未声称物料已入仓。后续持续科研与两站自动供料另核。/ A single Native seven-belt recovery conserved 15 red matrices after both existing branch sorters were set to yellow. The mecha's pre-existing automatic research supply immediately took the recovered red, and the selected technology began uploading. Continuing automatic feed remains separate evidence.

**可复制铁模块实物套件。** 全部现有原生铁矿分页共 **84** 条；第 5 组 **15** 条、约 **411717** 矿，当前无人采集，附近有主网节点，原铁块需求仓 **723** 与该组约 **49°**。Foundry 的 **300 铁／游戏分**为 5 座电弧炉、300 矿／分、1.8 MW 的满供额定计划。已正常领 **40 铁、12 石材、24 线圈、2 电机、4 引擎、24 石矿、8 处理器**，并正常制玻璃、元件和套件，普通保存 **141582313** 后实有 **1 矿机、2 炉、1 小仓、2 高速及 3 普通分拣、1 配送器、4 机**。相对领取前实耗 **29 铁、4 石材、20 线圈、1 电机、13 电路板、4 引擎、8 处理器、24 石矿**；保留的矿机、仓及输送带是先前实物。Native 选址、矿机覆盖、接电、原料输送和铁块实际净产仍待证明。/ A fully paid kit is saved for a repeatable two-smelter iron module near a measured unmined group. The production and supply figures remain rated plans until actual siting, mining, power, processing and delivery are observed.

**富铁采矿已开始。** 单独付料建 **9509**，原生覆盖 **10** 条矿；新电塔 **9510** 接入原网 **5** 后，**141722332** 该矿机满供并实存 **18 铁矿**。两炉模块的选址、原料与电力边界、铁块产出和物流仍待实证。/ The paid ten-vein miner is on the existing grid and physically held 18 iron ore. Processing and freight remain open.

**铁模块实产与下一步配送。** 原生 7 对象模块 **9511–9517** 已实建、按铁配方及筛选重新导出；**17 带、1 入料分拣**接新矿后有实际铁块。首窗仓存 **64→82**、第一炉输出缓冲 **32→41**，第二炉未工作；入口和第一炉出口升为高速分拣后，第二炉也实见工作。后续窗 **141906851–141909288**，仅仓内铁块 **2507→2568**，约 **90 块／游戏分钟**的仓存增量；不把它当作已运抵需求端，仓容量接近上限。已从实产取 **50 铁**，与其他实有材料正常制成 **2 配送器、8 运输机**，先向原有铁需求仓配送，再用另一套解堵第二炼厂。/ The paid, powered iron module physically accumulated 61 ingots in 2,437 game ticks after its two bottleneck sorters were upgraded. Storage is near capacity; four-courier supply to the existing demand is being commissioned and actual delivery remains unproved.

**红科研供料恢复。** 已将黄矩阵从长混带分流回原配送仓，并切断该仓向同一混带的回流；一次原生短支线回收守恒 **15 黄**，尾端连续四切只见红后，恢复两处红筛选。**141906793–141909248** 的四次独立读数中，**4003 配送范围 3** 上传 **51215→54865／144000**，红源仓 **535→525**；该窗口证明科研实际推进，但不代表全部科技或长期净供给已完成。/ After breaking the yellow feedback and conserving the 15 recovered matrices, four native readings show research progress and a declining red source stock. Sustained supply and all remaining technologies still require evidence.

**原裂解链已接收新油并有双产物。** 满油仓 **9462** 新装供应器 **9508** 和 4 架机，现有仓 **885** 新装需求器 **9507**，普通保存后实见载油派货。五次独立样本接收仓实存 **26–61 精炼油**，裂解厂 **3084** 均工作；其分拣 **3096** 实载氢，独立采样 **141714510** 的分拣 **3122** 实载 **1 高能石墨**送往 **3110**。原炼厂 **9457** 同窗已恢复工作。持续净产、红矩阵与新旧氢线路的回流控制另核。/ Existing X-ray cracking received shipped refined oil and its actual output sorters carried hydrogen and graphite. Sustained net production and delivery to research remain separate measurements.

**裂解扩产按真实瓶颈确定。** 第二油源新供应器 **9538** 实见 4 机各携 **1 油**，但四切中接收仓 **885** 为 **591–594 油**、新源 **9498** 为 **600 油**、炼厂 **9484** 抽样均停，现有裂解消费才是需扩大的环节。Native Foundry 对 **45 高能石墨／游戏分**选择配方 **58** 给出 **3 原油精炼厂、2.88 MW、45 油与 90 氢／分输入、135 氢与 45 石墨／分输出**；若 90 氢循环回用，则额定净增 45 氢／分。现有两台等离子炼厂满供合计额定 **60 油／分**，原有一台裂解额定消耗 **15 油／分**；新增三台可覆盖剩余额定油量，但油、氢循环、下游消纳、电网和真实净产都必须另证。规划原回执 SHA-256 `E5FE2749FE08A824693B7C56B51FBA77D74701E5B5CB9A66B33BF27EB5238EAE`。/ The second supplier actually carried oil, but the cracking receiver and second source remain nearly/full. Native Foundry sizes three additional X-ray refineries for 45 graphite and 45 net hydrogen per game minute if the 90 hydrogen input recirculates. These are rated, not measured, outputs.

**150 对象生产蓝图与实际扩产结合。** 已对既有玩家原生导出码重新做只读原生验签：**150** 件包括 **109 带、23 普通及 8 高级分拣、5 制造台 Mk.II、2 熔炉、3 仓**，配方覆盖玻璃、钛化玻璃、卡西米尔晶体、位面过滤器和量子芯片，能支撑高级矩阵与火箭上游；蓝图文件 SHA-256 `B15AECF5F91EC5A040AC6EAF3C3F17756C2326117E96705711517FE55E5CFF86`，验签回执 SHA-256 `B09E4E3590E3F3CD16B897F3F708D3734368D3C8875A67BCE966AAA3654F9B7C`。先补氢和其他边界原料、核场地与供电，最终候选包仍须另行完成 150 件全批施工、保存冷恢复、逐件扣料／连接和首批输出验收。/ The existing native-signed 150-object quantum-chip blueprint can serve the real advanced-production expansion. Inspection is not final-package construction, cold recovery, boundary supply or output evidence.

**第二富油厂首批实产。** **9483→10 带→9495→9484** 已付料并保存 **141297497**；同切炼厂有 **4 原油、1 氢、2 精炼油**，网 4 **46987／60000 J/tick**、满供。产出尚在机器内，双出口及物流未建，不能代表持续净交付。 / The paid input produced the first physical hydrogen and oil; output handling and sustained delivery remain open.

**现实时间瓶颈和火箭规模。** 完整同拓扑采样 **141239329–141252527** 跨 **1778.8 现实秒**，壳格 **391→428**，每现实小时约 **74.9 格**，实际推进 **7.42 tick／现实秒**。按 tick 去重的十五个 **600 tick** 窗，Caph 未产新帆或火箭；母星 **1120 产136／耗90、1204 产0、6002 产7、6004 产0／耗45、6005 产0**。这些是观察窗口，不是连续全程或未来产量。当前原生库存 **727** 含 **2642 线圈／660 电机**，本地一条筛选连接已排队，先争取真实涡轮产出，再复制标准模块并扩矿、电与物流。

按 Foundry 的 **60 火箭／游戏分钟**拆段，末端 **8 台／2.16 MW** 需每分钟 **120 组件、240 氘棒、120 量子芯片**；组件 **22 台／5.94 MW** 另需 **360 帆、360 框架、360 处理器**，氘棒 **32 台／8.64 MW** 另需 **2400 重氢、120 钛合金、120 超级磁场环**，量子芯片 **16 台／4.32 MW** 另需 **240 处理器和 240 位面过滤器**。另 **600 帆／游戏分钟**仅装配需 **27 台／7.29 MW** 和 **300 石墨烯、300 合并器**；其中若抽 **360** 帆做组件则只剩 **240** 给球壳。以上均为未增产满供额定下限，不含上游、运输、发射和施工损耗。真实观测 RPC SHA-256 `C5FCC6E8BE8FE3A8F6D026938C762144BF23E6E43CA9F203841E607FBA6F5A74`；Foundry 原件 `1BF61022A6083B0FC7D3965E28EA44C189269257C5153A00515C5F6773B0A4AE`。

**Measured wall-clock constraint and staged rocket capacity.** The same sphere gained 37 cells in 1,778.8 seconds while 15 disjoint native production windows showed no new Caph sails or rockets. Foundry's machine and input figures are full-power plans; actual upstream supply, logistics, launches and delivery remain separate evidence.

**双段中继已保存。** **141263825** 保存 **9470→9474→9472** 与两端配送器；**9474** 初始实筛氢。次切出口两机各载 **1 氢**，入口存 **93 氢**，两网满供；持续观察实际送达、分拣节拍及红科研，不按出发量假定已送达。 / Both physical relay legs are connected and saved; outbound hydrogen is in flight. Delivery and throughput remain to be measured.

**中继首段到仓。** **141261585** 新仓 **9470** 原生实存 **48 氢**；原输出候选碰撞旧风机，均在受理前拒绝，改用不同干地点继续施工。第二段和红矩阵仍待实测。 / The first leg physically delivered 48 hydrogen; the second leg and research production remain to be observed.

**中继首段实派。** 等电充足后油田源仍无法跨两端约 **107.6°** 直发；已在两端角距均约 **53°** 的主网建付料需求仓 **9470／9471**。**141258499** 原源四机各载 **12 氢**出发，原需求仓仍在观察。中继第二仓、只筛 **1120** 的仓间分拣和四架出货机正在施工，尚不能把派单当作接收或持续运输。中继套件制造实际消耗 **12 处理器、24 玻璃、4 引擎、32 铁、8 石材和 32 磁线圈**；原油净产及红矩阵实际产率仍须复核。

The powered midpoint receiver prompted four real hydrogen dispatches. Their actual receipt, the second leg and sustained research output remain separate checks.

**四台风电已投用。** 原生逐件付料建成 **9466–9469**，普通保存 **141246947**。火电无剩余燃料时，油田网 **4** 在 **141246965** 的需求 **20021 J/tick**、容量 **40000 J/tick**、满足率 **1**。**141246531** 源仓 **75 氢**、配送器充满电且四机仍闲，既有红矩阵需求端仍无实到；不能将电网恢复或距离推测等同于物流闭环。行星运输站 **8877** 和 **7579** 仍需氢，而近油田的 **7536** 各槽均有已有用途；应比较节点成本、净产能及未来扩产，避免破坏其他物料链。

**Four paid wind turbines are installed and saved.** The oil network served its measured load fully without thermal fuel, with 40,000 J/tick capacity. Full supplier charge and four idle couriers still did not demonstrate hydrogen delivery.

**2026-12-04 独立炼油与风电。** 机 **9457** 及独立氢、油仓已原生投入；十个实际样本中氢仓 **52→62**，但源配送器 **9464** 的四机均闲、红仓未证实收货。端点间球面夹角 **107.6°**，是否超出当前配送能力须进一步核实。火电 **9465** 已用 **4 石墨**点火并存档，直连油仓的分拣准备因原生角度约束被拒且未扣料；后来燃料耗尽。为持续供电，实付 **28 铁、12 线圈**制出 **4 风机**并存档 **141244901**，正在本地干地依次施工，电网和实际物流结果待新切面。球层样本 **141243421** 为 **397/1016** 壳格；不能由此推断整球闭合或全部结构点交付。

**Observed oil, power and delivery.** The independent refinery increased its hydrogen stock from 52 to 62, but no courier dispatch or destination receipt was observed in ten samples. The endpoint separation is 107.6 degrees; its relevance remains unproved. A paid thermal generator burned four graphite and its proposed direct sorter was refused before acceptance. Four wind turbines were crafted with the exact paid inputs and saved; their construction and the new grid state remain to be read back.

**083d9e2b** 主档恢复首笔到保存独立煤仓 **141106435**，耗时 **803.086 s**。唯一写者 **486** 次有回复工具调用，实际往返 **120.011 s**，其中 **173** 次会话与 **89** 次玩家读取共 **64.678 s**。**11** 次移动原动作合计 **66.748 s**，**5** 次建造原动作 **66.271 s**，**6** 次普通保存 **4.559 s**，均以受理请求发出到终态首次读回计。往返与原动作历时存在重叠。预检明确拒绝 **5** 次，均是同一石矿带阻挡，零施工扣料。

批次投递到各自终态的时段合计 **272.615 s**，其余 **530.471 s** 内同一游戏继续推进。进一步把已证移动、用料和分段检验封成可续接批次，在游戏生产时规划下一项工作。审计 JSON SHA-256 `2FFCF6CC9D378C329AB56E2268DDA52D3AF1389611CD37FE7D7A9BE9199AD8F8`，截至该 Save 的原 RPC 前缀 **694** 行，SHA-256 `926965E638F306E8BCE5350290533BEAFC767668F17FC8928F24F27AB1A3ECDF`。

The 13-minute recovery-to-warehouse window contained about two minutes of MCP round trips and roughly nine minutes between staged batches. Accepted movement, build and save durations overlap the round-trip total. Queue validated repeatable work ahead of the caller while using fresh Native checks at execution.

煤仓 **9437** 的三个独立样本含 **76、84、93** 煤。煤场投用前最后 **600 tick** 窗 **47 产／57 耗**，投用后 **141109460–141110059** 为 **62／38**。目前新煤到达专仓，整网仍须测与原站共同工作后的实际到货。氢供应 **918** 实库 **518→358**，接收端 **7579、8877** 实派 **2／3** 台，继续追踪在途、到站和正常消耗。该期间母星的三个统计窗均未见新产引力矩阵、太阳帆或火箭。 **2302** 已在 **141109148** 原生满级，**1505** 上传恢复到 **70202/360000**。 [接续原件](recovery-2026-12-01.md) [最新科技记录](technology-native-observation-2026-12-03.json)

原生制齐 **2 配送器和 6 机**后保存 **141112789**。闭写者和同进程附接证明留存，结转 **316841** 请求包括 **162** 次刚核只读。**141113827** 新 **9440** 本地供应、**9439** 本地需求，六机实装。**141114155–141114915** 源仓 **118→52→0**，接收仓 **0→63→130**，原站 **8283** 中段 **3→11**，红线站当中实有 **9 煤**。最新 **600** tick 窗煤 **39 产／60 耗**，库存调拨能到站，当前持续产量仍需扩。同切两端实有 **125／207 氢**，后续原料出带 **8633** 与筛入 **6902** 的 **6913** 见实货。原生统计 **1 卡西米尔、1 位面过滤器、2 引力矩阵**，**4103 8304/300000**。附接、批次和最新窗口原件 SHA-256 分别为 `461E504D65342206E353EE8872C9A77588B47C46D868D229C2E831210D2A8492`、`38F6CE0B32D3FE9FC0ACC8FBD053743D79631BF54A434C3CF879D5F2A556732A`、`D404A8760FBC28E86074348175DAE771496117C0BC6A069AEB1BD3206B858BE3`。

自有且已在游戏中建过的 **150** 对象原图，经相同 Native 签名和往返导出校验，提取共享仓、双熔炉、四分拣的独立子图。铜版保留相对布置、连接、配置，只换铜配方和两种铜筛选。紧凑单区样板 SHA-256 `2FDB139EB2EF633AB07FB5853ECA84C02848DAEF1F96D1B46EF1C06097452B8F`。原生 Foundry 两组额定 **240 铜／游戏分、1.44 MW**，以实测出货为准。新原生选址、场外原矿及供电待核。原 150 图用于高级产线的完整候选实机验收。

双炉第一组在母星工厂用紧凑原生蓝图实建 **7/7**。第二轮场地检查按实际地面角点从 **450** 个 原生地面点筛得 **15** 组干地，选中工位用时 **5.9657 ms**。网 **5** 容量 **744001 J/tick**、实测需求 **482620 J/tick**、新增基本需求 **13800 J/tick**。普通蓝图只在前一件物理建成后提交下一件，当前较远站位首末时间 **442.236 s**。实体 **9441–9447**、单仓、双炉、双高速及双普通分拣扣料、原记录连接和无人机归位已核。普通保存 **141121299**。完成原件 SHA-256 `C4B091D99F443CD7354AC6B137FEE1851E948533B261DAD934BD3A4188B86C7D`。同区域另核 **10** 个干地候选可进一步检查出货仓位置，接料出产继续。

真实原油的 **600 tick** 切面 **8 产／4 耗**，氢 **9 产／28 耗**。四台泵中旧 **538、540** 的原生资源量字段各为 **2500**，**7075/542** 有 **74209** 的资源量和 **49** 件机内原油。另有 **534、545、536** 三个未采油涌，两两约 **27.4–38.6 m**，全部保有 **58730** 以上资源量。用 Native 地面、整网余量和真实流量比较独立站点。纯等离子炼制的 Foundry **240 氢／游戏分** 需要 **480 原油／分、16 台炼厂、15.36 MW**，是满供额定。紧接普通裂解能消化精炼油并回收部分氢和石墨。原装置的 Governor 第一切同时报告需要三段独立基线读数与原供电未完全满足，继续采样与扩产选址。

**煤场电网。** Governor 的三次读数覆盖十个氢相关原生炼厂，煤场及其中设备所在的网 **6** 满足率约 **6.1%**。复核 **5000 J/tick** 风电、总需 **80349 J/tick**；**8283** 充电请求单项 **39719 J/tick**，**8294** 热电空燃料。网 **5** 同切容量 **744001 J/tick**、实需 **529641 J/tick**。原生地面读数记录两岸干地，候选两台无线输电塔间 **29.569 m**，两端距原节点约 **17.068／8.316 m**。原生目录的无线塔连接距离 **45.5 m**。按两端生成与当前需求保留余量，实建后复核拓扑和供电服务。

三油涌候选和中心原生地面均为干地，最近已见电网约 **252 m**；另有双油涌场离较近旧电网约 **77 m**。旧富油井 **7075** 隶属网 **4** 且已有 **49 原油**，头段传送带实有 **1007**。网 **4** 实测余量约 **0.81 MW**，低于一台满工炼厂的 **0.96 MW**。比较一次性新增供电、公共采油和新炼化模块的成本，用实际炼产构建阶段计划。

**141126045** 同层原生复读 **154/930** 结构和 **245/1016** 壳格，星帆和在途火箭均 **0**。公开远程物流读取确认母星 **7536** 与 Caph II **2** 均无在途船。母星配置五个出货槽，实存 **1 氘棒、1 光子合并器**，处理器、量子芯片及组件槽为 **0**。Caph 接收站的四项需求库存均为 **0**，原稀有矿 **1013** 实存 **100**。当前发射侧缺可交的实物。规划扩充出站位时保留原矿槽及库存。 [整层原生预算](sphere-geometry-proof.md)

**141125765** 普通保存入料配送器 **9448** 与六架机，实装 **1002** 需求。**141127173** 六机各夹 **12 矿**，原铜矿源路径有实载。随后新仓 **9441** 实存 **46 矿**、**58 矿／4 板**、**46 矿／10 板**。末次同切炉 **9442、9443** 各有 **5 铜板**且在工作，两个输出分拣也在工作。末次铜仓原件 SHA-256 `F363474951C826AC718693E6B52549B6F0152ADFC6D11F9C9EC90678F8202FF2`。外置出货仓已保留制造件，先按实产与下一环需求选原生出口。

两台 **2202** 无线塔 **9449／9450** 按已证干地和原生普通施工连接原两网。**141128655–665** 原发电源 **2984**、煤矿机 **9429／8269**、供应站 **8283**、两配送器 **9439／9440** 均实读网 **5**、服务率 **1**。共网容量 **754443 J/tick**、需要和服务 **543400 J/tick**，普通保存 **141128677**。真实功率原件 SHA-256 `FF29AE486068DDBB86C6317009D4E06636DC38BEADECDAD119875ED05F96F0AD`，保存批次 `C5931D256BBC9A35AC957B527205AEBC0D2C4167380612F37D651526E867B450`。 [物品使用账](item-ledger.md)

同区域详细 Native 实读 **141128901**。原电机 **724** 实有 **4 铁、2 齿轮、0 线圈**。涡轮 **814** 实有 **1 电机、4 线圈**，每轮要 **2 电机**。输出仓 **727、827** 为空，原生已接 **724→727→814→827**。原线圈供货仓 **298** 仍有多格正常实库存。准备合批启用共享收料与专用筛入，用两种产品实际出货而非设置证明恢复。轨道采集器的一份常规配方需要 **50 超磁环、20 加力推进器、20 满蓄电器和 1 星际站**。若连第一台能量枢纽、首批 **20** 蓄电器及星际站都自产，以普通配方至少合计 **70 超磁环、336 涡轮、180 钛合金和 48 粒子容器**。按实际库存可减料，额定产能由原生 Foundry 复核。

The first reusable module is a **30-object** Native export from the working factory, with prism, combiner and sail assemblers, **17 belts, 8 sorters and 2 warehouses**. Native export refused the glass warehouse because it had an attachment. The smaller explicitly selected export exposes the actual glass and feed boundaries. Wire those for glass, boards and graphene. Construction parts are ready. Measure first output and feed rate from a paid copy before issuing multiple copies. [Live evidence](recovery-2026-12-01.md)

执行耗时以原 RPC 发出与回执时间对齐。`r7-live39` 共 **1774** 请求、墙钟 **4549.8 秒**，RPC 等回执累计约 **95.2 秒**。24 个已观测的移动原动作等待 **703 秒**，10 个制造 **279 秒**，3 个普通建造 **107 秒**。调用耗时和原动作等待部分重叠，不能相加成总耗时。优先一次选址覆盖多机、合并同可及范围的备料、按原生批次施工，通过同一动作 ID 观察终态。保留必要读取、存档和回执，减少重复提交不改变物料、科技或游戏时间。 [现场证据](recovery-2026-12-01.md)

Request dispatch and response timestamps for `r7-live39` show **1774** requests over **4549.8 wall seconds**, with about **95.2 seconds** of RPC time. Action waits were **703 seconds** for 24 moves, **279 seconds** for 10 crafts and **107 seconds** for 3 builds. RPC time overlaps some action waits. Prioritize site layouts covering many machines, collect supplies within one reachable area and let the local executor submit Native batches and follow their original IDs. [Live evidence](recovery-2026-12-01.md)

并网后 **141129054–141129653** 和 **141129768–141130367** 两个不重叠 **600 tick** 窗口均观察到网 **5** 服务率 **1**。煤分别 **63 产／34 耗、62／49**。母星铜板两窗各实产 **25**，早期同长度窗口为 **5**，新模块仓从 **34** 增至 **46 板**。氢仍是 **10 产／28 耗、8／18**，因而继续优先保障氢和原料净供给。稀有矿调查 **4103** 在末窗实读 **52926/300000**。

同进程接续的电机输入 **9451** 实建并筛 **1202**。原 **727→814** 直筛线圈的准备在 Native 角度检查拒绝。现有 **725→818→826→814** 线圈路径保留，加 **10 磁铁** 供这条线试产。**141134527** 自动线圈已给 **727** 实供 **70**，**724** 正常工作，末窗 **3 电机、1 涡轮**。旧布局的 Native 导出明确拒绝已装配送器的仓 **727**，错误字段 **storage_stacking**。继续用新的独立布局复用电机／涡轮配方及明确的图外接口。

Caph 单次启动料已在 **141136089** 正常保存。原生守恒取 **900 帆**，母星 **8947 1650→750**、机甲 **1→901**。同请求连续取机甲、目录和航线后原生预算通过，留 **54000** 返航 tick，当前可用翘曲器 **16**、需求 **3**。机甲科研缓冲含 **98 蓝、458 黄、167 紫** 的完整等价点数，背包无这批科研用品。原生飞行准入的暂挂方式已保留 **[4103,1505,1523]** 和已上传量。原出航进入实机离地净空。后续按实物到仓、发射、入轨及壳格回读记录推进。

## Caph 批量帆首次到货与返航保全 / Bulk sail delivery and saved return boundary

同一旅途正常落地 **402** 后，实查原火箭取料路径为空，仓 **45** 的分拣器 **132** 由 **1503** 改筛 **1501**；原线 **45→132→73→64** 正常接收 **900 张帆**，普通保存 **141146997**。续走到无线塔 **312** 补能点并保存 **141147791**。随后原弹射器启动，在 **141149349** 观察到 **7 张已入轨、2 张在途**，同一层 **245** 壳格。当时机甲实储 **0.515 GJ**。

原始返航窗口保留至 **2026-12-03 18:35:58 UTC+08**。原生空闲保护要求至少保留 **54000/60 秒**，实机在 **141150786** 因即将不足而 Native Pause，机甲实储 **0.690 GJ**。原出航仍有成功回执。通过公开保全操作在同一游戏进程完成 **141150786** 的普通保存和回菜单，保留上次保存后 **2995** tick。该时窗以实测充能约 **0.88 MJ／现实秒**、原生返航最低 **1.28 GJ** 和此前实际往返耗时核定续行 **1800 秒**、追加 **0** 游戏 tick，沿用原截止、储备和累计实耗原件。先保护当前双份档案，再按公开准备返回的准确来源、预算和摘要执行。

The exact Native silo/ejector path received 900 sails and resumed firing. The layer read at **141149349** showed seven sails in orbit and two in flight; physical shell delivery remained at 245 cells in that sample. The original wall reserve stopped the game in Native Pause at **141150786** with **0.690 GJ** core energy. The public preservation action completed one ordinary Save and returned to the idle menu in the same process. The proposed 1,800-second continuation retains the original journey and its reserves with zero additional game ticks.

原层观测、机甲充燃、同进程普通保存回菜单的 SHA-256 依次为 `8F38930D6B64F3B4D250C9DA0212AC6A630BB3B26013620AD590467603E90AB2`、`0C9961E28A75B20BDD592A04401E3C9AA722586802B91826EFADF2E5EE101A8A`、`96D4C67B7FB7BABE2F063D4921D0D4CBDD2A940837A838EFF739DEE26155D900`。

主档和 LastExit 同为 **141150786**，完整保护集 **4516** 项，清单 SHA-256 `EB069EBF74BAC869B37CE3F3E5A43F1A2C5F42F3449D85014B50D95E454775FE`。新鲜方案严格绑定该主档、原 **79200** tick 上限及同一 Caph 目的地，追加 **0** tick，续行截止 **2026-12-03 18:55:16 UTC+08**。同一进程确实读回 **402**，**141150836** 实读健康可写，首个续行样本 **141150838** 实有 **0.697 GJ**。保留此前写者及 **262** 次独立只读调用，继续随实读电量和原生报价执行，实到母星与科研到账待观察。准确方案及原读档成功回执 SHA-256 分别为 `4F09967985CF2C83E5313CCAB4432C4DDD8A9155F11CA6CE5524B54BE72D1308`、`F5B9D4D7C46B941EAD09A6322208C8AA2699FE281972E7E9B1CCD40DAC437E2B`。

Both save roles and the 4,516-file protection manifest cover **141150786**. The fresh same-process resume admitted Caph with the original **79200** tick cap and zero additional ticks. Its first post-load charge sample showed **0.697 GJ**. A funded return quote, Home arrival and a measured research upload are still pending.

**141155745** 的原生返航报价绑定同一旅途和目的 **104**。核实核心 **1.285 GJ**、可用储能 **55.495 GJ／需 5.297 GJ**、可用翘曲器 **15／需 2**、原总余 **60334** tick，续行截止保持原准予值。原动作一次受理后实读 Fly→Sail 原生离地、海拔 **64 m**、速 **41.8 m/s**。报价和受理回执 SHA-256 为 `059BDE02ECD348BA7EEC30122C30A25DB2EB34233C4587374643E6FB83DE2B32`、`E71BA7438039EA3746A8DE30D40B823BE4CE2B5F55604C52E6252377A69E9352`。后续以原终态、Home 普通保存及实际上传核销。

**141162017** 原生返航成功，行星 **104** 上接地 **600** tick，原生读到曲速离开且本段实耗 **1** 个翘曲器。**141162035** 普通保存关闭该旅途，队首 **4103** 和原队列 **[4103,1505,1523]** 正常恢复，**141162059** 再普通保存。**141162093** 附近同源读回 **4103 69138/300000**，比起航暂挂前 **69006** 增加，**1505 70560**、**1523 4680** 保留。返航、第一次保存、恢复科研及第二次保存回执 SHA-256 依次为 `69AA00EB5A6EDA2A3A420B4508AA455ABEE7B640EF82FF64AF4FA2C3E5BC7617`、`4F1BDC51D6F047B1AC76D9506100D797F60DB9892C69A0870FBA7F1FC234FB80`、`64BF5E75CFE12F6BC5FC5B74666156C41C93B442D7E9DAF18346FB9686FD4B7C`、`0C78F07C108A3B7CE166DC9D92C5AB1A48282DE4268AABD3ED0D0FB116C5BC12`。

原提交到终态首次读回分别为保全回菜单 **12.606 s**、同进程读档 **7.009 s**、返航 **834.540 s**、母星首次保存／科研恢复／再保存 **1.952／0.505／0.478 s**。菜单后当前双档保护约 **148 s**，读后自然充到返航线约 **657 s**。这次耗时集中在运输与自然补能，后续让飞船代运，现场优先安排本地原料、可用电网和连续产线。

The original return completed at **141162017** and the ordinary Home save closed the journey. The preserved research queue was restarted and saved at **141162059**, with a subsequent physical research upload. The observed return took **834.540 seconds** from dispatch to its first terminal readback. Recorded natural recharge and protected file verification explain most of the other elapsed time.

### 可燃冰与发射侧的下一块产能 / Fire ice and launch-side capacity

- **141151745–141151765**，Caph 星际站 **2** 无动力接入、无飞船及翘曲燃料。其五槽为分形硅石、处理器、氘棒、光子合并器和量子芯片。母星 **1657、7536** 两站五槽也均已分配，后者有 **1 艘空闲船、48 翘曲器**，仅有零星氘棒与合并器，保留原矿物和货运。帆仓 **45** 实存 **866 帆**，同层实读 **11 张在轨、0 在途**，壳格仍 **245**。Caph 网 **2** 容量 **77000 J/t**、实需 **85773 J/t**，满足率约 **0.898**。随后原聚变机 **20** 实读零燃料和零余热，额度 **250000 J/t**。条件合适时用正常氘棒起发电并观察实际服务率，扩建留出持续发射和化工余量。现有接收站的发电输出留给该网络；光子模式需先解锁并布置替代供电或第二接收站。
- **141152877** 的两页同快照核对 **127** 条真实可燃冰矿脉、**9956239** 件储量，属于 **6** 组。近帆仓的 **29** 组有 **22** 条、**1714385** 件，最近约 **19.43 m**。原矿机 **18** 已覆盖其中 **5** 条并实存 **50** 件可燃冰；原化工 **21** 原生配方 **32** 的样本实有输入 **4**、氢输出 **20**、石墨烯输出 **2**，机器未运行。原仓 **23** 同段实读 **1115 石墨烯／280 氢**。氢离开化工机的分拣器 **303** 持实物，并未观察到持续流出。先用现有库存，并用标准复制模块规划两种成品的独立出口，避免产能再次受副产物回堵。
- 原生 Foundry 对 **180 石墨烯／游戏分** 给出 **3 化工厂、2.16 MW、180 可燃冰／分**，额定副产 **90 氢／分**。该规模可与母星近两窗的 **84 氢／游戏分净缺口**比较，船站、产能和实际到料须分别验证。Caph 每游戏分 **15 火箭**的两装配机额定需要 **30 芯片、30 组件、60 氘棒**和 **0.54 MW**，本地 **47** 已有芯片及组件但仍缺氘棒。优先建设真正补给和结构交付，再把已验证布局复制放大。后续新跨星报价以实际两段飞行、充电、施工及原返航储备核定明确墙钟安排。

The current sail parcel is feeding the existing ejector. The layer still had 245 physical cells in the post-resume cut despite 11 sails in orbit. Caph has a nearby, already mined fire-ice field, an idle chemical plant with a backed-up hydrogen by-product, and a dry fusion generator. Local co-production offers an expansion that supplies both graphene and hydrogen. The rated three-plant module, protected shipping slots, launch power and useful structure delivery will be measured separately.

可燃冰分页原件 SHA-256 为 `7B311B13F5A33B8421EFEF179ACF29AA5D111691F9A22573216F3B4674C78252` 和 `F7D4EB9BD5880785F21806074ED2BF07EBA549D039F1721587965DD2AC8DE257`。联产及火箭额定计划原件分别为 `D0E146089BAE8CD89C1549448CD842CCB73E3B1DA47B062FE898277D44A1EE7A` 和 `D42F2FD116C85A224F91880FA0AC600E67F23C6A6D25978C46B3C709CF065163`。

[原生统计脚本](scripts/summarize_native_production.py)接受已保存的公开统计切面，可按行星和物品筛选。以同一会话内互不重叠的原生 tick 窗计算净产耗，恢复前后各有独立统计。实测游戏推进速度可换算为对应条件下的每现实小时净产耗。将轨道、结构及壳格各自的实交付与该净产耗对照。

在 Caph 补能期间，取母星 **141151838–141152437、141152678–141153277、141153518–141154117** 三个互不重叠的原生窗。累计煤 **187 产／178 耗**、铜 **45／15**、氢 **16／25**，涡轮、量子芯片、帆、火箭及绿矩阵产量均为 **0**。这个切面时科研队列保持暂挂。引力矩阵和氘棒需要持续产业供给，单次共享仓补料的实作没有覆盖这一段。Caph 层至 **141154533** 仍 **154** 结构点、**245** 壳格、**11** 在轨。该窗口仍短于原生吸附派单后的 **14400 tick**，继续观察真正落壳的时间和增量。排在更多帆供料前的工作是让制造与发射能力持续有效。 [原生吸附与结构预算](sphere-geometry-proof.md)

### 母星并行科研、驱动件和首批氘棒 / Home research, drives and the first rod lot

- **141165093** 的母星跨星原层读回是结构 **154**、壳格 **256**、在途 **0**、轨道 **0**。相较同会话较早的 **245** 壳格和 **11** 在轨，新增 **11 个实交付壳格**，原生回执 SHA-256 `048E35B816B9475068811FB1274DAF6ECFB59CBA0EA4864D2C04FA4B525851A9`。**141165097** 队首 **4103 73481/300000**。
- 母星原生实读地图筛得干路并到达工区，普通保存 **141163417**。**141163865** 铁仓 **1511 1300→1060**、机甲 **9→249** 铁；正常制造 **5 分拣器、6 磁铁** 后保存 **141164461**。原 **727** 已实收 **2634** 线圈，源 **298** 空仓时仍有实载配送机，原电机 **724** 实缺铁。原 **28** 是独立可用的 **3000** 纯铁仓，原 **723** 有明确电机出料路径。
- **141165005** 向原 **3404** 实送 **6 磁铁**。第三次原生移动败于 `position_stalled`，距预定目标 **4.74 m**，当帧前方近体观察有对象 **848**。保留原失败。复读玩家 **Walk／0**、原订单已释放，实际距 **727／723／884** 分别约 **55.6／64.2／52.8 m**，可在原生建造范围继续物料操作。**141165677–141165713** 从 **727** 守恒取 **240 线圈**、向 **723** 送 **100 铁**、从 **884** 守恒取 **12 铜／4 涡轮**，终段保存 **141165723**。随后原 **724** 可读到铁实际入料；此切尚未证明连续涡轮产出。
- **28→723** 供铁使用可持续补给的独立原生仓间路径。现有实际库存支持把 **24 高纯硅、24 石矿、4 动力引擎** 同批转入，分段普通制造 **12 玻璃、16 棱镜、8 激发器、12 微晶元件、6 处理器、2 配送器、4 配送机**。研发与原工厂自然运行。以实际设备安装、仓端去程及到货计，继续用 **4 涡轮** 启动磁场环和已备 **40 重氢／2 钛合金** 的原氘棒机，观察实产再验证正常自动跨星运输。

Post-absorption readback confirms 11 additional physical shell cells. The Home batch used existing iron, coils and turbine stock with exact transfers and an ordinary save. The current manufacturing batch prepares a durable iron route from the pure stock depot while the research queue and existing factory run.

补铁后三个互不重叠的 **600 tick** 窗实产 **11 电机、1 涡轮**，匹配近期约 **7.46 tick／现实秒** 时，涡轮实测速率折算约 **15／现实小时**。**814** 实读已有 **4 电机**、仅 **1 线圈**，与 **727** 的大量线圈实存同时成立。接着优先建立独立接口和规模化设备组，避免把单次投入当作稳定产能。

**141167839** 在原生工厂切面成功导出 **39** 对象模板并通过原生签名。保留配方 **5／6／97／98**，实物预算为 **22 带、8 普通分拣、3 高速分拣、2 小仓、4 Mk.I**。原附配送器的仓及其三条边保留在旧厂，按模板中的 **7** 条明确外部边接回新工区的原料、电机及出货。模板 SHA-256 `91E50A8F544C1F283CEED5598CAE86A82B4E180E29657B28AD1A2C3B2DF3B93A`。在机甲连续制造期间，基于玩家状态哈希的原生选址明确返回 `STALE_STATE`，无施工或扣料。选址只读等待已自动绑定到现行制造和运料结束后的稳定姿态。

- **141171117** 保存正常做好的两配送器、四配送机。两个已有原生仓装入实体 **9454／9455**，筛 **1101** 按源／需求工作，实耗 **2** 配送器累计 **33→35**。装机后保存 **141172839**，铁仓 **28 3000→2952**，四架各实载 **12**；**141173333** 首段目的仓 **723** 已实存 **45**，**724** 已读回 **1** 铁进入设备。在自主配送状态继续看净产耗及上游不断供。
- **141172987** 四涡轮守恒投入 **3404**，**141172997** 再保存。环和氘棒机 **3403** 实读工作，首批耗用已从重氢原生缓冲体现。**141173697** 实见有 **1 磁场环**在 **3403** 输入。原出口 **3414→3411→3957→3955** 和原供电支路都保留，生产端到既有跨星站 **7536** 直线约 **47 m**，端仓到站约 **51 m**。按实际杆货路确认连续出料，优先复用已证跨星船。
- 三层主科研红点 **8／6／0**，原红出仓 **260** 与氢入仓 **781** 实空，Caph 之外的母星氢分配站 **916、918、7579、8877、9038** 所查氢槽实数均为 **0**。队首 **4103** 在两独立切面同为 **73903**。经公开队列操作将只消耗紫矩阵的 **3901** 放在队首，保留 **[4103,1505,1523]** 的原次序和已上传量，普通保存 **141173121**。**141173691** 读到实际 **2906/600000**，继续核对实际供料及何时恢复红依赖的任务。
- 导出的 **39** 件旧线模板在稳定姿态后批量实查 **12 个位置 × 2 个朝向**，各出现同一 **7、22、25** 号分拣器 `ErrorInserterData` 和内部碰撞。现有库存还需补少量施工件。保留旧模板、原生理由和测量。接续在紧凑独立布局核验真实出料和可复制接口。

### 氘棒自动上船，富井出料 / Rod export and the rich well outlet

- 原自动链保留 **3403→3414→3411→3074→7538→7546→7536**，中间多段可从完整历史工厂切面追溯。**141174253** 氘棒机实际有 **1** 件成品，**141175461** 出站分拣 **7546** 实夹 **1 氘棒**，母星站 **7536** 从既有 **1** 根增至 **2**。**141176011** 普通保存，未加新的人工入仓动作。**141176679** 实读原船载 **3 氘棒** 指向 Caph 全局站 **3**，**141177731** 同一船实读仍载 **3**、曲速状态 **1**。第一和该曲速回执 SHA-256 为 `BF190DB1AA7E93452BE7CF4DFCF2DDCFC8881D17347E35B20B273869430B0D04`、`89045FFF4C387A43C891C51925EC2A0EF570F92E4CA257E1E94EA5A172391F55`。目的站远程订单 **3**，以实物入站和本地使用再核销。
- **538／540／544** 原油涌原生剩余字段分别 **2500／2500／5875**。富井 **542** 同切 **74137**，原泵 **7075** 保有 **49 原油**，旧首段 **7076** 可实读 **1 原油**；长路径末端 **707** 确有 **3 原油**并工作。母星原生短窗原油 **36／游戏分实产**、现有设备理论 **224.42／分**。两台等离子炼厂的 Foundry 分段额定为 **60 原油→30 氢／游戏分**、**1.92 MW**；原富井网 **4** 实余 **13512 J/t**。附近普通风力与燃料机可按实测功率、原料与副产出口布置。
- **141177675** 足实料原位升富井出口分拣 **7234 2011→2012**。筛 **1007**、两端连接、原手中 **1 原油**不变，原生周期参数 **200000→100000**。原生终态 SHA-256 `7537FBF428871632B81B0606D8A6DBB3EEFE38329AE03528AB8A28ECDD88D9E3`。按后续实际净出货判断这笔投入的收益，保留已有原油长路及末端炼厂。接续准备原近井可支撑的独立炼化与氢出料。

**141180099** Caph 星际站 **2** 已实存 **3 根氘棒**，对应远程订单已清。母星站观察到同一船 `ownerGId=4 / shipIndex=0 / gene=5172` 的返航实货为 **0**，剩 **1** 船用翘曲器，Caph 行星站 **133** 同切尚未收到氘棒。实到、原船空载、联证索引 SHA-256 分别为 `780BC0EDA4FB46E4AE315457DCA49951893875EA12F64C2D3E0630A5314737F8`、`9844D25CA236DB2EB949EF5D0680DBDBD9F0208F5438ED678E6333C943037BB4`、`4C90621F254FD5CE98CF7F13CE9FCCCE90D1F955D78806C0AD4DBB9E622EBC00`。

富井按实测干路到达并保存 **141176941**，高档分拣与现场供电备件保存 **141178003**。靠近油井的石矿不足，绕行用一趟取老工厂蓄料。首个联合取料路线的原生中间边不通，按实际已走干路反向选出 **6** 段并通过最新地形复核；取 **32 石材、20 钢和 72 石矿** 后保存 **141179769**。向现存玻璃仓的另一路线在源位干地检查处停于只读。现用同趟带回石矿正常制造 **36 玻璃**，顺接 **24 棱镜、12 激发器、2 炼厂、1 热电、1 仓**。研究与现有两地物流继续用独立原生切面观测。富井 **7234** 附近 **169** 个原生地面点中 **105** 符合干地筛选，实际炼厂、独立副产路径和供电在本批抵达后按 Native 确认。

**2026-12-04 冷读接续。** 两台炼厂在 **141220402–141220882** 正常制成，原生配方耗 **20 钢、20 石材、12 电路板、12 激发器**。机器、热电和出料仓普通保存 **141221422**。冷读同层 **141222204** 为 **154/930 结构、377/1016 壳格、14 帆在轨**，页内拓扑完整但几何未闭合。现场风机 **9456** 正常建成并加入网 **4**，普通保存 **141222908**。首台炼厂已受理正常无人机施工，成品与供料以终态和独立读回为准。

炼厂 **9457** 已实建为配方 **16**，经电塔 **9459** 并入网 **4**，服务率 **1**。独立氢仓 **9458** 经分拣 **9460** 收货，分拣 **9461** 从原富井带 **7079** 正常进原油。精炼油仓 **9462** 经 **9463** 分别出货。正常保存 **141228619**。**141229359–369** 炼厂工作，氢仓与精炼油仓各有 **8** 件对应成品，两个输出分拣实夹对应货物。整母星当次 **600 tick** 原油 **11 产／16 耗**、氢 **9／4**、精炼油 **12／3**。这一个自然窗说明已投入运行，持续原油平衡和净增量继续跟踪。原红矩阵仓 **781** 的配送器 **9243** 已设氢需求，可供后续自动配送。
