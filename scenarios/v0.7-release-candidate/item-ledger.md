# 0.7 物品使用台账 / Item-use ledger

历史原生物品读取：DSP `0.10.35.29151`，产品 `663105a98f797b7dc5cf0d2b9c7056ec19778369`，tick **136277109**，共 **175** 个 ID；受保护原始回执 SHA-256 `d251dc528ee014c89118f26800809932185d5ce4432545a6736934ccb2f73cec`。
同一受管存档身份已在受保护输入中核对；这是历史目录，不是最新存档状态或完整验收。候选版本须重新核对原生目录覆盖。

冷读 Native 目录在 tick **137090008** 核对 175/175 物品原型、162/162 配方，与种子 ID 一致；[覆盖及回执哈希](catalog-coverage-2026-12-01.json)。目录覆盖不证明已使用。

以 162 条原生配方和 315 个科技状态核定范围。共纳入 **138** 个物品 ID；截至 2026-12-03 的历史切面有 **106** 个同档实用证据，新增高速传送带 **2002** 的配方实耗后为 **107/138**；增产剂 Mk.II **1142** 在原生配方 108 中实际消耗 2 件后为 **108/138**；量子化工厂 **2317** 在受保存覆盖的同档窗口内实际工作后为 **109/138**；制造台 Mk.III **2305** 在完成原生升级后持续工作，并由下游实体读数佐证，累计为 **110/138**；随后四次同会话 Native 机甲读回中，前三次显示增产剂 Mk.III **1143** 处于活动燃料状态，且反应堆能量正向下降；第四次显示已切换到 **1802**。后续普通保存与健康同档回读覆盖全部观察，累计为 **111/138**，仍有 **27** 项待证。1143 证据是被动 Native 观察，不是派发动作；仅证明作为机甲反应堆燃料供能，不证明完整燃尽件数、喷涂或产量提升。配方 108 当时只证明产出 1 件 1143；其后续燃料用途见下方独立观察。地基和沙土以正常填海实耗为凭。排除 6 个专用黑雾材料、5 个所有配方均依赖黑雾材料的产物，以及 26 个专用于和黑雾作战的型号及弹药。已查完整配方目录，后 26 个 ID 无普通燃料或普通品制造用途。 [原生范围依据](scope-native-evidence-2026-12-01.json) [1142 手搓实耗](item-use-observation-2026-12-24.json) [2317实际使用观察](item-use-observation-2026-12-26-2317.json) [2305实际使用观察](item-use-observation-2026-12-26-2305.json) [1143燃料用途观察](item-use-observation-2026-12-26-1143.json)

The accepted scope contains **138** item IDs. The historical December 3 cut had evidence for **106**; actual recipe consumption for high-speed belt **2002** brought that to **107/138**. Actual consumption of **2** Mk.II proliferators (**1142**) in Native recipe 108 brought the count to **108/138**. Saved, same-world operation of one **2317** Quantum Chemical Plant brought it to **109/138**. A **2305** Assembler Mk.III then completed a Native upgrade and continued working, with downstream entity reads supporting use; the total became **110/138**. Four same-session Native Mecha readbacks followed: the first three showed Mk.III proliferator **1143** as active reactor fuel while reactor energy fell; the fourth showed fuel switched to **1802**. A later normal Save and healthy same-world readback cover all observations. The total is now **111/138**, with **27** items still unproven. The 1143 evidence is passive Native observation, not a dispatched action; it proves reactor-fuel use only, not a full unit burn count, spraying, or increased production. Recipe 108's earlier output of one 1143 proved output only at that time; its later fuel-use evidence is linked below. Foundations and soil require normal terraforming consumption evidence. The exclusions remain six Dark Fog-only materials, five products whose recipes all depend on Dark Fog materials, and 26 models or ammunition types used only against the Dark Fog. The complete recipe catalog confirms that those 26 IDs have no ordinary fuel or product use. [Native scope evidence](scope-native-evidence-2026-12-01.json) [1142 handcraft evidence](item-use-observation-2026-12-24.json) [2317 actual-use observation](item-use-observation-2026-12-26-2317.json) [2305 actual-use observation](item-use-observation-2026-12-26-2305.json) [1143 reactor-fuel observation](item-use-observation-2026-12-26-1143.json)

支持版本的 `ItemProto`、`EnemyDFGroundSystem.RandomDropItemOnce` 与 `UIPropertyEntry.DoRealize` 将 5201–5206 识别为黑雾专用材料，并提供元宇宙兑换。兑换计算扣除当前星团自身产出的对应元数据。六项均无普通生产配方。本次仅离线核对来源。 [支持版本依据](scope-native-evidence-2026-12-01.json) [Youthcat 元数据兑换公告](https://steamcommunity.com/games/1366540/announcements/detail/3887233545943125627)

燃烧、爆破、晶石爆破单元 **1128–1130** 都可作机甲燃料，动力引擎 **1407** 可制造配送运输机，信号塔 **3007** 的原生目录确认供电及充电，战场分析基站 **3009** 自带普通建造模块。六项均保留。 [支持版本依据](scope-native-evidence-2026-12-01.json) [Youthcat 战场分析基站说明](https://steamcommunity.com/games/1366540/announcements/detail/3906373040043459605)

在 **138597877** 从气巨星 103 读到同一成熟世界 **32** 颗恒星，宇宙探索为 **2**。母星系的原生完整资源汇总中 **1012–1016** 矿脉为零，其他 **31** 星资源仍为未知。Caph 恒星 4 距 **2.7832 光年**，当前远程读资源要求 **3**。中子星 31、黑洞 32 分别距 **16.84、23.46 光年**，远程资源要求 **4**，尚待实地或研究后勘察。原回执 SHA-256 `C3A0413CEA15950E4074147DAF578516F47CE136E9E476F3A7B98D2A320D9813`。原生科技 **4103** 需要蓝、红、紫各 **1000**，**4104** 需要蓝、红、紫、绿各 **2000**。继续复用已到访 Caph 的本地勘察，远程 `unknown` 保持待核。 [同档科技原生状态](technology-native-observation-2026-12-02.json)

The same mature world's **32-star** catalog at **138597877** showed exploration level **2**. The complete Home system read showed zero veins for **1012–1016**. Resources at the other **31** stars remain unknown in that remote view. Caph's current remote resource threshold is **3**. The observed neutron star 31 and black hole 32 require **4**. Native technology **4103** requires **1000** each of blue, red and purple matrices. **4104** requires **2000** each of blue, red, purple and green. Keep the earlier local Caph observations when resuming the rare-material checks. [Native technology cut](technology-native-observation-2026-12-02.json)

| 物品 ID | 原生名称 | 范围 | 实际用途及证据 |
| ---: | --- | --- | --- |
| 1000 | 水 | 纳入 | 既有钛化玻璃线从供料仓吸入水，两台机器水输入均为 4 并实际工作；[同档接续记录](recovery-2026-12-01.md)。 |
| 1001 | 铁矿 | 纳入 | 18 个铁矿正常制造为 18 铁块；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1002 | 铜矿 | 纳入 | 40 个在原生手搓中实际消耗；[同档接续记录](recovery-2026-12-01.md)。 |
| 1003 | 硅石 | 纳入 | 母星工厂于 138527857 的原生 600-tick 窗口实际消耗 12 硅石。 [同档实机证据](recovery-2026-12-01.md) |
| 1004 | 钛石 | 纳入 | 同档在 138580159 用原生配方 65 实耗 20 钛石，背包上升 10 钛块。 [同档实机回执](recovery-2026-12-01.md) |
| 1005 | 石矿 | 纳入 | 8 个在原生手搓中实际消耗（40→32）；[同档接续记录](recovery-2026-12-01.md)。 |
| 1006 | 煤矿 | 纳入 | 母星工厂于 138527857 的原生 600-tick 窗口实际消耗 6 煤矿。 [同档实机证据](recovery-2026-12-01.md) |
| 1007 | 原油 | 纳入 | 新原油带上实际观察到后续 43 件原油；末端插入未在该切面证明；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1011 | 可燃冰 | 纳入 | Caph 分拣器 39 在 27→35 的原生货运中持有 1 可燃冰，四个同会话样本均读实物和端点。 [行星用料与设备证据](recovery-2026-12-01.md) |
| 1012 | 金伯利矿石 | 纳入 | 未证 |
| 1013 | 分形硅石 | 纳入 | 同档 Voyager 的 Caph 原矿点正常采掘并实运三批共 300 件。母星配方 62 在保存前产物 0→130，冷恢复后 132→192。 [历史原生验收](../../releases/v0.5.0/review-delivery.md#实机结果--live-evidence) |
| 1014 | 光栅石 | 纳入 | 未证 |
| 1015 | 刺笋结晶 | 纳入 | 未证 |
| 1016 | 单极磁石 | 纳入 | 未证 |
| 1030 | 木材 | 纳入 | 母星同档原生配方 54 实耗 20 木材、30 植物燃料和 10 水，交付 1 有机晶体。 [普通制造实证](recovery-2026-12-01.md) |
| 1031 | 植物燃料 | 纳入 | `62e720f9` 同档 **138755727** 普通仓间运输机实际载 **4**，**138756089** 全数抵达仓 6903。 [原生货运回执](recovery-2026-12-01.md) |
| 1099 | 沙土 | 纳入 | 同档 **140246182–140251631** 普通填海实耗 **2413**，用于生产出货仓 **8947** 的地基。 [原生实耗](recovery-2026-12-01.md) |
| 1101 | 铁块 | 纳入 | 正常手搓齿轮消耗 52、传送带消耗 44；[同档接续记录](recovery-2026-12-01.md)。 |
| 1102 | 磁铁 | 纳入 | 手搓磁线圈实际消耗 12 和 8；[同档接续记录](recovery-2026-12-01.md)。 |
| 1103 | 钢材 | 纳入 | 守恒转运 8 件入钛合金熔炉，原生切面实读钢缓冲降至 4 且机器工作。 [实机证据](recovery-2026-12-01.md) |
| 1104 | 铜块 | 纳入 | 40 个实际转入微晶输入仓；[同档接续记录](recovery-2026-12-01.md)。 |
| 1105 | 高纯硅块 | 纳入 | 原生手搓 40 微晶元件实际消耗 80；[同档接续记录](recovery-2026-12-01.md)。 |
| 1106 | 钛块 | 纳入 | 与石墨烯正常制成 80 碳纳米管；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1107 | 钛合金 | 纳入 | 同档 0.7 取得母星实产的 8 件钛合金，于 138504346 守恒制成 8 件框架。 [实机证据](recovery-2026-12-01.md) [同档历史实机记录](../v0.6-ascension/current-status.md) |
| 1108 | 石材 | 纳入 | 手搓储物仓、熔炉及火力发电厂共实际消耗 24；[同档接续记录](recovery-2026-12-01.md)。 |
| 1109 | 高能石墨 | 纳入 | 100 件由仓库正常转运至背包；[同档接续记录](recovery-2026-12-01.md)。 |
| 1110 | 玻璃 | 纳入 | 从仓 `7829` 转运 20 个至钛化玻璃线，输入仓随后余 17 个；[同档接续记录](recovery-2026-12-01.md)。 |
| 1111 | 棱镜 | 纳入 | 棱镜与光子合并器两台设备实际工作，光子线成品仓由 0 增至 78；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1112 | 金刚石 | 纳入 | 同档在 138581071 完成原生配方 27，背包守恒扣除金刚石和钛晶石各一。 [同档实机回执](recovery-2026-12-01.md) |
| 1113 | 晶格硅 | 纳入 | 正常补入现有产线；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1114 | 精炼油 | 纳入 | 新筛选分拣器实际持有并发送精炼油；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1115 | 塑料 | 纳入 | 500 塑料正常送入目标仓 `899`；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1116 | 硫酸 | 纳入 | 240 硫酸正常转入目标仓；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1117 | 有机晶体 | 纳入 | 母星同档原生配方 26 实耗 1 新制有机晶体和 3 钛块，交付 1 钛晶石。 [普通制造实证](recovery-2026-12-01.md) |
| 1118 | 钛晶石 | 纳入 | 1 个从背包正常转入仓 `6903`，背包 1→0、仓 52→53；[同档接续记录](recovery-2026-12-01.md)。 |
| 1119 | 钛化玻璃 | 纳入 | 钛化玻璃机实际产出并进入仓 `6918`，位面过滤器机含该输入并工作；[同档接续记录](recovery-2026-12-01.md)。 |
| 1120 | 氢 | 纳入 | 80 个从仓库实际转入背包，原生双向差额守恒；[同档接续记录](recovery-2026-12-01.md)。 |
| 1121 | 重氢 | 纳入 | 装配机 3403 的原生氘棒配方实耗 40，首轮 20 的输入扣减与实际工作同时读到，最终 4 根成品实到聚变站。 [同档配方与发电证据](recovery-2026-12-01.md) |
| 1122 | 反物质 | 纳入 | 未证 |
| 1123 | 石墨烯 | 纳入 | 正常手搓 5 台 Mk.II 制造台实际消耗 40；[同档接续记录](recovery-2026-12-01.md)。 |
| 1124 | 碳纳米管 | 纳入 | 正常投入框架机，随后观察到框架产出；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1125 | 框架材料 | 纳入 | 0.7 在 Caph 向组件机实投 6 件并核对扣料及入料。 [实机证据](caph-first-extension-2026-12-02.md) [同档历史实机记录](../v0.6-ascension/current-status.md) |
| 1126 | 卡西米尔晶体 | 纳入 | 从仓 `7061` 转运 20 个至位面过滤器供料仓，后观察过滤器设备工作；[同档接续记录](recovery-2026-12-01.md)。 |
| 1127 | 奇异物质 | 纳入 | 母星原线按原配方 104 制造后经原带供透镜。139045728 原生 600 tick 窗实耗 1，原空仓实存 2 新引力透镜。 [同档原生生产与消耗](recovery-2026-12-01.md) |
| 1128 | 燃烧单元 | 纳入 | 未证 |
| 1129 | 爆破单元 | 纳入 | 未证 |
| 1130 | 晶石爆破单元 | 纳入 | 未证 |
| 1131 | 地基 | 纳入 | 同档 **140246182–140251631** 逐件扣 **4**，四块原生地格实际填海，后实建太阳帆出货仓 **8947**。 [生产出货实证](recovery-2026-12-01.md) |
| 1141 | 增产剂 Mk.I | 纳入 | 138893202 原生守恒投带 1 件，由喷涂机 6750 实耗。原生盘点在 31 线圈守恒时总增产点 8→9，余 11 次喷涂。 [实耗与同 tick 盘点](recovery-2026-12-01.md) |
| 1142 | 增产剂 Mk.II | 纳入 | 在成功完成的原生配方 108 中实际消耗 2 件，玩家库存 2→0。此前配方 107×2 已产出这 2 件；配方 108 产出 1 件 1143，当时只证明产出、尚未证明用途；1143 后续燃料用途见其独立观察。[实耗与产出](item-use-observation-2026-12-24.json)。 / A successful Native recipe 108 consumed 2 (player inventory 2→0). Two were produced by recipe 107×2 beforehand. Recipe 108 produced one 1143; at that time, this proved output only and did not prove use. The later 1143 reactor-fuel use is recorded separately. [Consumption and output](item-use-observation-2026-12-24.json). |
| 1143 | 增产剂 Mk.III | 纳入 | 四次同会话 Native 29659 机甲反应堆读回中，前三次显示燃料 ID 为 1143，`reactorEnergy` 从 19.736963 MJ 降至 4.972408 MJ，净降 14.764555 MJ；第四次显示切换到 1802。后续真实普通保存与健康同档回读覆盖全部观察。证明作为机甲反应堆燃料实际供能，不是已派发动作，不证明完整燃尽件数、喷涂或产量提升。[燃料用途观察](item-use-observation-2026-12-26-1143.json) / Of four same-session Native 29659 Mecha reactor readbacks, the first three show fuel item 1143 active while `reactorEnergy` fell from 19.736963 MJ to 4.972408 MJ, a 14.764555 MJ drawdown; the fourth shows the switch to 1802. A later real normal Save and healthy same-world readback cover all observations. This proves actual Mecha reactor-fuel use, not a dispatched action, a full unit burn count, spraying, or increased production. [Reactor-fuel observation](item-use-observation-2026-12-26-1143.json). |
| 1201 | 齿轮 | 纳入 | 原生手搓 66 条传送带实际消耗 22；[同档接续记录](recovery-2026-12-01.md)。 |
| 1202 | 磁线圈 | 纳入 | 制造电动机、涡轮、熔炉及发电厂时实际消耗；[同档接续记录](recovery-2026-12-01.md)。 |
| 1203 | 电动机 | 纳入 | 手搓涡轮和高速分拣器实际消耗 6；[同档接续记录](recovery-2026-12-01.md)。 |
| 1204 | 电磁涡轮 | 纳入 | 手搓极速分拣器实际消耗 1；[同档接续记录](recovery-2026-12-01.md)。 |
| 1205 | 超级磁场环 | 纳入 | 两枚正常制成并守恒投入 3403，实际消耗后产出 4 根氘棒送达聚变站。 [同档配方与发电证据](recovery-2026-12-01.md) |
| 1206 | 粒子容器 | 纳入 | 同档在 138579349 从仓 885 正常运出 10 件作为能量枢纽备料，仓 274→264、背包 +10。 [同档实机回执](recovery-2026-12-01.md) |
| 1208 | 临界光子 | 纳入 | 未证 |
| 1209 | 引力透镜 | 纳入 | 20 个从现有仓正常转入引力矩阵输入仓；[同档接续记录](recovery-2026-12-01.md)。 |
| 1210 | 空间翘曲器 | 纳入 | 两次 Caph 行程各正常消耗 1 个空间翘曲器；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1211 | 黑雾引力透镜 | 排除 | 唯一原生配方 162 消耗 12 个专用黑雾矩阵 5201，普通引力透镜 1209 继续纳入。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1301 | 电路板 | 纳入 | 8 个从背包转入处理器输入仓，原生回执守恒；[同档接续记录](recovery-2026-12-01.md)。 |
| 1302 | 微晶元件 | 纳入 | 原生统计窗口观察到消费 2 个，处理器机已接收入料；[同档接续记录](recovery-2026-12-01.md)。 |
| 1303 | 处理器 | 纳入 | 6 件经原生供料进入组件机，并观察到组件产出；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1304 | 位面过滤器 | 纳入 | 量子芯片机输入由 3 降至 1 并实际产出芯片；[同档接续记录](recovery-2026-12-01.md)。 |
| 1305 | 量子芯片 | 纳入 | 4 件经物流站、带与分拣器进入火箭组装机；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1401 | 电浆激发器 | 纳入 | 同一成熟档 **138727176** 原生配方 122 实耗 **8**，与铁块、处理器守恒制成两台物流配送器。 [守恒回执](recovery-2026-12-01.md) |
| 1402 | 粒子宽带 | 纳入 | 75 粒子宽带正常送入目标仓 `775`；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1403 | 湮灭约束球 | 纳入 | 未证 |
| 1404 | 光子合并器 | 纳入 | 0.7 向太阳帆机实投 8 件，后续实读缓冲耗尽及货物送出。 [实机证据](caph-first-extension-2026-12-02.md) [同档历史实机记录](../v0.6-ascension/current-status.md) |
| 1405 | 推进器 | 纳入 | 母星原仓 878 守恒取出后，配方 94 于 139188075 实扣 2 个推进器并交付 1 架物流运输机，普通保存 139188150。 [实际消耗与保存](recovery-2026-12-01.md) |
| 1406 | 加力推进器 | 纳入 | 同档历史制造台 **891** 用正常配方 **96** 实耗 **4** 个加力推进器，输出仓 **893** 得到 **2** 艘星际运输船，保存 **11896243**。2026-12-03 持久日志 **46／47** 与同档原记录一致，原生回读 SHA-256 `93525E57BA5EC812DD348A6C5A2D968D81FBA5135B78CF8E358168B40990D65B`。 [同档用料与产出原记录](../../operations/gameplay-timeline.md) |
| 1407 | 动力引擎 | 纳入 | 同一成熟档 **138659361** 的原生配方 123 实耗 **1**，与铁块及处理器制成 1 配送运输机。 [守恒回执](recovery-2026-12-01.md) |
| 1501 | 太阳帆 | 纳入 | 0.7 的 10 张帆实际发射入轨。0.6 同档已有壳面吸收实证。 [实机证据](caph-first-extension-2026-12-02.md) [同档 0.6 实机证据](../v0.6-ascension/acceptance-2026-11-20.md) |
| 1502 | 戴森球组件 | 纳入 | 10 件由物流机从旧站送达新站；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1503 | 小型运载火箭 | 纳入 | 0.7 在 Caph 观测一枚实际在途，随后新节点 4 收到一个结构点。 [实机证据](caph-first-extension-2026-12-02.md) [同档 0.6 实机证据](../v0.6-ascension/acceptance-2026-11-20.md) |
| 1601 | 机枪弹箱 | 排除 | 弹箱是高斯塔或机甲动能武器弹药，后续制造用途限于更高等级同族弹箱。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1602 | 钛化弹箱 | 排除 | 弹箱是高斯塔或机甲动能武器弹药，后续制造用途限于更高等级同族弹箱。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1603 | 超合金弹箱 | 排除 | 弹箱是高斯塔或机甲动能武器弹药，后续制造用途限于更高等级同族弹箱。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1604 | 炮弹组 | 排除 | 炮弹组是聚爆加农炮弹药，后续制造用途限于更高等级同族炮弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1605 | 高爆炮弹组 | 排除 | 炮弹组是聚爆加农炮弹药，后续制造用途限于更高等级同族炮弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1606 | 晶石炮弹组 | 排除 | 炮弹组是聚爆加农炮弹药，后续制造用途限于更高等级同族炮弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1607 | 等离子胶囊 | 排除 | 电浆与反物质胶囊用于武器，胶囊升级链止于武器弹药。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1608 | 反物质胶囊 | 排除 | 电浆与反物质胶囊用于武器，胶囊升级链止于武器弹药。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1609 | 导弹组 | 排除 | 导弹组用于导弹防御塔或机甲导弹武器，后续制造用途限于更高等级同族导弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1610 | 超音速导弹组 | 排除 | 导弹组用于导弹防御塔或机甲导弹武器，后续制造用途限于更高等级同族导弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1611 | 引力导弹组 | 排除 | 导弹组用于导弹防御塔或机甲导弹武器，后续制造用途限于更高等级同族导弹。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1612 | 干扰胶囊 | 排除 | 战斗胶囊用于干扰塔压制黑雾，普通产线没有对应的解锁用途。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1613 | 压制胶囊 | 排除 | 战斗胶囊用于干扰塔压制黑雾，普通产线没有对应的解锁用途。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 1801 | 液氢燃料棒 | 纳入 | 原仓 137 经分拣 138 实送 1 根至原热电站 134，于 138850338 实际点燃并发电 11671 J/t。 [守恒、运输及发电回执](recovery-2026-12-01.md) |
| 1802 | 氘核燃料棒 | 纳入 | 10 件正常送入聚变站，随后电网满足率恢复；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 1803 | 反物质燃料棒 | 纳入 | 未证 |
| 1804 | 奇异湮灭燃料棒 | 排除 | 唯一原生配方 156 消耗专用黑雾材料核心素 5205。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 2001 | 传送带 | 纳入 | 基础带组成过滤器产线，目标仓实际收到物料；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2002 | 高速传送带 | 纳入 | Native 手搓配方 92 在 **144572022** 终态完成并读回，实耗 **3** 件（背包 **6→3**），同期产出 3 件 2003（**0→3**）；2002 的物品用途已证，但传送带实际输送货物仍未证。此前 **144346350** 从仓库转入背包 6 件只作为备料记录。[配方实耗](item-use-observation-2026-12-21.json) [转运观察](item-transfer-observation-2026-12-21.json) / Native handcraft recipe 92 completed and read back at **144572022**, consuming **3** items (inventory **6→3**) and producing 3 item 2003 (**0→3**). This proves use of item 2002, but not cargo transport by the belt. The earlier transfer of 6 items from storage at **144346350** remains a stock-preparation record. [Recipe use](item-use-observation-2026-12-21.json) [Transfer observation](item-transfer-observation-2026-12-21.json) |
| 2003 | 极速传送带 | 纳入 | 未证 |
| 2011 | 分拣器 | 纳入 | 普通分拣器组成过滤器产线并观察到持料；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2012 | 高速分拣器 | 纳入 | 手搓极速分拣器实际消耗 2；[同档接续记录](recovery-2026-12-01.md)。 |
| 2013 | 极速分拣器 | 纳入 | 既有分拣器 `6912` 在 tick 137090948 实际处于插入阶段且持有 1 件；[同档接续记录](recovery-2026-12-01.md)。 |
| 2014 | 集装分拣器 | 纳入 | 未证 |
| 2020 | 四向分流器 | 纳入 | 同档原生分流器 **6718→6719** 实际用作叠放小仓 **6730** 的承托，连接互指。**125430148／125431640** 该托仓的实物铁块正常取出 **1→0**、补回 **0→1**，背包守恒。承托读回与实取回执 SHA-256 `51921014572240A9BD93618AE46673E0CA8AE6330861E0C36AC8C07B97F540B2`、`05B553B6565D76D4426A32C5B695F39043FA8241C32A431F7C21E2CDB1AED86D`。 [同档叠放使用](../v0.5-stacking-navigation/current-status.md) |
| 2030 | 流速监测器 | 纳入 | 实际使用未证；tick 144346399 原生终态守恒从仓库转入背包 1 件，流量测量功能仍未证。[转运观察](item-transfer-observation-2026-12-21.json) / Actual use remains unproven. A Native terminal transfer moved 1 item from storage into inventory at tick 144346399; flow measurement is unproven. [Transfer observation](item-transfer-observation-2026-12-21.json) |
| 2040 | 自动集装机 | 纳入 | 同一成熟世界的原生实机将 22 件单件石材送入，观察到 2 件合为 1 个货物堆，石材最终守恒收回；两次备份的嵌入身份及世界描述已核同。 [历史实际合堆](../v0.5-stacking-navigation/current-status.md) [身份复核](recovery-2026-12-01.md#同档历史设备实用复核--same-world-historical-device-use) |
| 2101 | 小型储物仓 | 纳入 | 仓 `6903` 在冷恢复后实际存放并正常转出钛晶石；[同档接续记录](recovery-2026-12-01.md)。 |
| 2102 | 大型储物仓 | 纳入 | 同档母星实体 6733 在 138593137 使用型号 2102 储存 2 铁块，原生库存逐格读回。 [同档实机回执](recovery-2026-12-01.md) |
| 2103 | 行星内物流运输站 | 纳入 | 新站接电并接收物流机实际送达的物料；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2104 | 星际物流运输站 | 纳入 | 4 个量子芯片经母星星际站、星际运输与 Caph 原站实际到达当地新站；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2105 | 轨道采集器 | 纳入 | 未证 |
| 2106 | 储液罐 | 纳入 | 同档母星实体 6736 在 138593141 的原生液量与专用流体缓冲均证实实际存储 2 氢。 [同档实机回执](recovery-2026-12-01.md) |
| 2107 | 物流配送器 | 纳入 | 同档 `62e720f9` 实装 **8260→8261** 普通仓间配送，**138754191** 在途实载 4 处理器，随后目标仓 **3**、量子机输入 **1**，实际送入生产。 [仓间实机证据](recovery-2026-12-01.md) |
| 2201 | 电力感应塔 | 纳入 | 新塔使行星站接入电网并观察到供电；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2202 | 无线输电塔 | 纳入 | 两台原生塔 **9449／9450** 实际接通煤场与主网，原两侧发电／消费设备在 **141128655–665** 同报网 **5**、服务率 **1**，普通保存 **141128677**。[共网及实际负荷](industrial-critical-path.md) |
| 2203 | 风力涡轮机 | 纳入 | `7981–7984` 接入网络 5，在两台火力机容量为零时实际供电 4900 J/t；[同档接续记录](recovery-2026-12-01.md)。 |
| 2204 | 火力发电厂 | 纳入 | `7907/7908` 正常受料，两台均实读非零发电；[同档接续记录](recovery-2026-12-01.md)。 |
| 2205 | 太阳能板 | 纳入 | 同档原生自制造并付料建成 8278，138867064 在独立煤网 6 实发 2425 J/t，矿机满供。 [实际发电证据](recovery-2026-12-01.md) |
| 2206 | 蓄电器 | 纳入 | 未证 |
| 2207 | 蓄电器（满） | 纳入 | 未证 |
| 2208 | 射线接收站 | 纳入 | 0.7 电力模式在 600 tick 内的 42 个实机样本均有输出，最低 219120 W。 [实机证据](caph-first-extension-2026-12-02.md) [同档 0.6 实机证据](../v0.6-ascension/acceptance-2026-11-20.md) |
| 2209 | 能量枢纽 | 纳入 | 未证 |
| 2210 | 人造恒星 | 纳入 | 未证 |
| 2211 | 微型聚变发电站 | 纳入 | 为空冷聚变站正常补入 10 氘棒，随后所属电网满足率达到 100%；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2212 | 卫星配电站 | 纳入 | 未证 |
| 2213 | 地热发电站 | 纳入 | 未证 |
| 2301 | 采矿机 | 纳入 | 母星采矿机 7881 实际工作，覆盖两条铜矿脉并持有 50 铜矿。随后其接驳线路送矿到熔炉。 [同档实机证据](recovery-2026-12-01.md) |
| 2302 | 电弧熔炉 | 纳入 | 熔炉 `10` 原生转入 100 铜矿后实际工作，输入降至 96；[同档接续记录](recovery-2026-12-01.md)。 |
| 2303 | 制造台 Mk.I | 纳入 | 5 台正常手搓升级为 Mk.II 时实际消耗；[同档接续记录](recovery-2026-12-01.md)。 |
| 2304 | 制造台 Mk.II | 纳入 | 微晶机连续 8 样本工作并实际消耗铜；[同档接续记录](recovery-2026-12-01.md)。 |
| 2305 | 制造台 Mk.III | 纳入 | 同档 Native 升级 action 于 **150450446** 将 #2255 从 **2304** 升到 **2305**，保留配方 **36**、4 条连接和输入/输出缓冲；之后 **43/43** 次工厂读数显示工作，观察到 2 次进度回绕。下游分拣器 #5009 的读数显示从 #2255 取料并送往 #5005，2 次实读持有产物 **1402×1**。行星级 1 分钟窗口记录 1402 产出 **9**、消耗 **8**，仅与成对实体读数相关联，不单独归因于 #2255。普通保存 **150492782** 覆盖这些观察，健康同档回读对应同一保存；之后 **150493932** 仍读到 #2255 工作。多次观察只计这一台 2305 的一次用途。[使用观察与SHA](item-use-observation-2026-12-26-2305.json) / A same-trial Native upgrade action at **150450446** changed #2255 from **2304** to **2305**, retaining recipe **36**, four connections, and its input/output buffers. It then reported working in **43/43** factory reads, with two progress wraps. Downstream sorter #5009 was observed picking from #2255 and inserting into #5005; two reads showed one output item (**1402**) held. The planet-level one-minute window recorded **9** produced and **8** consumed; it is correlated with the paired entity reads and is not attributed to #2255 alone. Normal Save **150492782** covered the observations and a healthy same-world readback matched that save. A later read at **150493932** still showed #2255 working. Repeated observations count as one use of this 2305. [Use observation and hashes](item-use-observation-2026-12-26-2305.json) |
| 2306 | 抽水站 | 纳入 | 母星抽水站 752 原生实读工作，出料缓冲有 46 水。 [同档实机证据](recovery-2026-12-01.md) |
| 2307 | 原油萃取站 | 纳入 | 母星原油萃取站 129 原生实读工作，出料缓冲有 44 原油。 [同档实机证据](recovery-2026-12-01.md) |
| 2308 | 原油精炼厂 | 纳入 | 母星精炼厂 707 按原生配方 16 实际工作，输入 4 原油，产物缓冲有 39 精炼油。 [同档实机证据](recovery-2026-12-01.md) |
| 2309 | 化工厂 | 纳入 | 新化工厂实际产出；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 2310 | 微型粒子对撞机 | 纳入 | 母星 3073 的普通配方 40 完成加工周期，原生专用产出槽含 97 重氢。 [行星用料与设备证据](recovery-2026-12-01.md) |
| 2311 | 电磁轨道弹射器 | 纳入 | 0.7 实读本星唯一弹射器将 10 张帆送入轨道 1。 [实机证据](caph-first-extension-2026-12-02.md) [同档历史实机记录](../v0.6-ascension/current-status.md) |
| 2312 | 垂直发射井 | 纳入 | 0.7 实读本星唯一发射井、火箭在途及随后新增结构点。 [实机证据](caph-first-extension-2026-12-02.md) [同档历史实机记录](../v0.6-ascension/current-status.md) |
| 2313 | 喷涂机 | 纳入 | 原喷涂机 6750 在完整原料盘点之间实际向 1202 加 1 增产点。独立增产剂口与原货带均按原生路径确认。 [原生设备工作](recovery-2026-12-01.md) |
| 2314 | 分馏塔 | 纳入 | 未证 |
| 2315 | 位面熔炉 | 纳入 | 未证 |
| 2316 | 大型采矿机 | 纳入 | 未证 |
| 2317 | 量子化工厂 | 纳入 | 同档 7e6 实装 **760** 从 **2309** 原生升级为 **2317**，保留配方 **25**、3 条连接，升级终态 **150202984**。之后该机在两组观察中分别 **12/14**、**15/17** 个采样处于工作；分拣器 **766** 的目标为从 760 取料、送往 762，并多次实读持有 **1** 件有机晶体 **1117**。同一原生生产观察的 1 分钟窗口记录 1117 产 **17**、耗 **11**；该窗口是行星范围，设备归属由成对实体观察佐证。正常保存 **150213533** 覆盖这些观察，健康同档回读确认该保存。重复观察只证明同一物品型号的一次用途，不重复计数。[使用观察与SHA](item-use-observation-2026-12-26-2317.json) / On the same 7e6 world, entity **760** was natively upgraded from **2309** to **2317**, retaining recipe **25** and three connections; the upgrade completed at **150202984**. The unit was working in **12/14** and **15/17** subsequent samples. Sorter **766** was configured to pick from 760 and insert into 762, and repeatedly held **1** organic crystal (**1117**). The same Native production observation recorded **17** produced and **11** consumed in a one-minute planet-level window; paired entity reads support association with the upgraded unit. Normal Save **150213533** covered these observations and a healthy same-world readback confirmed that save. Repeated observations establish one item-type use and are not counted again. [Use observation and hashes](item-use-observation-2026-12-26-2317.json) |
| 2318 | 重组式制造台 | 排除 | 唯一原生配方 154 消耗黑雾物质重组器 5203 和能量碎片 5206。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 2319 | 负熵熔炉 | 排除 | 唯一原生配方 155 消耗黑雾负熵奇点 5204 和能量碎片 5206。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 2401 | 全息信标 | 纳入 | 实际使用未证；tick 144346443 原生终态守恒将背包 1 件转入仓库，放置或启用仍未证。[转运观察](item-transfer-observation-2026-12-21.json) / Actual use remains unproven. A Native terminal transfer moved 1 item from inventory into storage at tick 144346443; placement or activation is unproven. [Transfer observation](item-transfer-observation-2026-12-21.json) |
| 2901 | 矩阵研究站 | 纳入 | 绿矩阵站获得量子芯片后实际产出引力矩阵，已在输出仓观察；[同档接续记录](recovery-2026-12-01.md)。 |
| 2902 | 自演化研究站 | 排除 | 唯一原生配方 153 消耗黑雾硅基神经元 5202 和黑雾矩阵 5201。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3001 | 高斯机枪塔 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3002 | 高频激光塔 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3003 | 聚爆加农炮 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3004 | 磁化电浆炮 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3005 | 导弹防御塔 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3006 | 干扰塔 | 排除 | 干扰塔为黑雾单位施加电磁干扰或压制。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3007 | 信号塔 | 纳入 | 未证 |
| 3008 | 行星护盾发生器 | 排除 | 行星护盾发生器提供黑雾来袭防护。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 3009 | 战场分析基站 | 纳入 | 同档实体 **6744** 在 **125214547** 正常建成。其普通储物功能在 **125307952／125307972** 守恒存取 **1 铁块**，随后于 **125308065／125308087** 各实收 **5 线圈和电路板**。铁块取出回执 SHA-256 `0B32D709B98C989E25C2F30D73F084A647CDC2EEF8840C06F2DA36C42C31EC09`。 [同档设备与原生恢复记录](../v0.5-stacking-navigation/current-status.md) |
| 3010 | 近程电浆塔 | 排除 | 属于黑雾目标防御炮塔，独立功能为武器瞄准与攻击。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5001 | 物流运输机 | 纳入 | 量子芯片经母星物流机和 Caph 当地物流机实际送达新站；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 5002 | 星际物流运输船 | 纳入 | 量子芯片经星际运输从母星送达 Caph；另实际观察装载氘棒、目的地为 Caph 的货船；[同档历史实机记录](../v0.6-ascension/current-status.md)。 |
| 5003 | 配送运输机 | 纳入 | 同一成熟档 **138694006** 以普通原生补机消耗背包中的 **1** 件，配送器 6853 同 tick 空闲数量 **0→1**，逐件守恒。实际派运另在配送器型号行核对。 [守恒回执](recovery-2026-12-01.md) |
| 5101 | 原型机 | 排除 | 是地面战斗无人机或同族战斗机的制造输入。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5102 | 精准无人机 | 排除 | 是地面战斗无人机或同族战斗机的制造输入。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5103 | 攻击无人机 | 排除 | 是地面战斗无人机或同族战斗机的制造输入。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5111 | 护卫舰 | 排除 | 是太空战斗编队舰艇，用途为对敌作战。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5112 | 驱逐舰 | 排除 | 是太空战斗编队舰艇，用途为对敌作战。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5201 | 黑雾矩阵 | 排除 | 专用黑雾科研材料，原生目录无生产配方，元宇宙提供黑雾矩阵专项兑换。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5202 | 硅基神经元 | 排除 | 专用黑雾材料，用于自演化研究站，原生目录无生产配方，列在元宇宙黑雾混合兑换项。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5203 | 物质重组器 | 排除 | 专用黑雾材料，用于重组式制造台，原生目录无生产配方，列在元宇宙黑雾混合兑换项。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5204 | 负熵奇点 | 排除 | 专用黑雾材料，用于负熵熔炉，原生目录无生产配方，列在元宇宙黑雾混合兑换项。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5205 | 核心素 | 排除 | 专用黑雾材料，用于奇异湮灭燃料棒，原生目录无生产配方，元宇宙提供核心素专项兑换。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 5206 | 能量碎片 | 排除 | 专用黑雾材料，用于重组式制造台和负熵熔炉，原生目录无生产配方，元宇宙提供能量碎片专项兑换。 [原生范围依据](scope-native-evidence-2026-12-01.json) |
| 6001 | 电磁矩阵 | 纳入 | 270 个从背包实际转入隔离仓，原生双向差额守恒；[同档接续记录](recovery-2026-12-01.md)。 |
| 6002 | 能量矩阵 | 纳入 | 238 个从背包实际转入隔离仓，原生双向差额守恒；[同档接续记录](recovery-2026-12-01.md)。 |
| 6003 | 结构矩阵 | 纳入 | 正常转运 20 个至新研究站供料仓，随后观察到该站对应研究点并实际工作；[同档接续记录](recovery-2026-12-01.md)。 |
| 6004 | 信息矩阵 | 纳入 | 正常转运 20 个至新研究站供料仓，随后观察到该站对应研究点并实际工作；[同档接续记录](recovery-2026-12-01.md)。 |
| 6005 | 引力矩阵 | 纳入 | 自产后实际转运，新研究站绿矩阵研究点随工作减少并伴随应力科研增长；[同档接续记录](recovery-2026-12-01.md)。 |
| 6006 | 宇宙矩阵 | 纳入 | 未证 |
