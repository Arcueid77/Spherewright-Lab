# 整球几何与交付核对 / Whole-sphere geometry and delivery

**2026-12-04 冷恢复复核。** 保存至 **141220346** 并冷读同一成熟档后，**141222204** 的同快照原生分页完整覆盖 **7 节点、8 框架、2 壳面**。自动核对结构实际 **154/930**，壳格 **377/1016**。原有拓扑开放，待完成全部结构与壳格。该切面中有 **14** 张帆在轨。 [同档工业与运输记录](industrial-critical-path.md)

After the protected cold load, one complete same-snapshot page at **141222204** contains 7 nodes, 8 frames and 2 shells. The independent geometry and delivery check records **154/930** structure points and **377/1016** shell cells. The topology remains open.

`dcf88c71` 的准确运行时再次分页实读 Caph 原层。**140357700** 使用每页 4 项取得 **5 页**，核对同一快照、设计哈希、完整页码及去重后 **7 节点、8 框架、2 壳面**。原生实交结构 **154/930**、壳格 **245/1016**，几何未闭合。原 RPC SHA-256 `01056C5C234EF32EE2B5EBED342BF5517814CC7287442A4214F0BC90F85ABF5F`。 / The exact candidate returned five immutable pages for the same live topology, with delivery separately audited. [现役物流与施工 / Live factory and freight](recovery-2026-12-01.md)

该核对器分开报告实机拓扑、几何闭合与交付。`7e70b58c` 冷读后以五个同快照页核对 Caph 原层，实有 **5 节点、6 框架、2 壳**。新的局部壳面已有交付，整球闭合及全量交付仍待完成。 [首轮延伸与分页证据](caph-first-extension-2026-12-02.md) [冷读证据](recovery-2026-12-01.md)

产品 `f88978fd` 起支持对同一原生捕获分页读取球层。保留每一页的原 MCP 回执，再将其中的 `layerPage` 对象交给 [离线核对器](scripts/verify_sphere_geometry.py)：

```powershell
python scenarios/v0.7-release-candidate/scripts/verify_sphere_geometry.py <page-0.json> <page-1.json> <other-pages.json>
```

占位符替换为实际回执文件；也可传入包含 `layerPage` 的完整响应。核对器要求页码齐全、同一快照身份／tick／设计哈希，按对象 ID 去重并拒绝相互冲突的重复项。它分别报告几何闭合与实际交付：后者逐节点、框架和壳面对比实际点数与原生最大点数，不以已排队火箭或规划图替代实物。

当前证明范围刻意较窄：边必须是非 Euler 的短球面弧，每个壳面必须是严格凸的单半球多边形。核对网格连通性、边界匹配、每边恰有两个方向相反的邻面、各顶点邻接环、球面 Euler 特征、框架相交／重叠、球面总面积为 4π，以及南北极覆盖。无法识别的曲线、非凸面、截断、混合快照、几何歧义或缺页会拒绝，不假称无缺口。一次捕获和离线计算也不能替代冷启动后的第二次同样核对与接收功率采样。

`delivery` 给出捕获内的结构点和壳面单元实交、需求及未交齐的对象 ID。即使几何仍开放，页齐全且点数有效时也会保留这些信息。旧的 `delivered` 字段只在几何闭合且每个对象交齐时为真。几何开放时命令仍以非零状态退出。实装 `b8068dbe` 的 Caph 原层捕获 **139101649** 验得几何开放，结构 **154/930**、壳面 **245/1016**。 / The report retains physical delivery counts and unfinished object IDs from valid complete captures, including open meshes. An open mesh still returns a nonzero exit code. The Caph capture verified an open mesh with **154/930** structure points and **245/1016** cells delivered.

九组离线测试涵盖闭合球、386 对象的四页细分球、缺面、部分交付、混合捕获、重复对象、曲线框架和退化面。工具无法独立验证 JSON 的来源，仍应保留原 MCP 回执、游戏版本与存档身份。

## 同层整球候选网格 / Candidate mesh on the same layer

[离线规划器](scripts/plan_whole_sphere.py)以明确指定的历史三节点／三框架／一壳原生读取为输入，保留原三角面，生成使用负数临时引用的新节点和面。对 Caph 的历史 tick **136893079** 切面，候选为 **67 节点、149 框架、84 壳面**，其中原三节点、三框架与一壳继续保留。以合成数据输入几何核对器，得到闭合、两极覆盖和 **4π** 球面面积，交付为 false。离线检查的最大边弦长 **0.5176381**、最大面中心弦长平方 **0.138446**、最小节点间弦长平方 **0.010937**，并筛查节点到非关联框架的最小间距；这些只是源码阈值下的候选筛查。

极区节点需要应力纬度解锁至 **90°**。实际执行前重新读取同一层，逐批走原生设计预览与单动作新鲜准备，核算每根框架的原生火箭需求和每个壳面的原生单元需求，核对已有壳保持原状。整层验收需要已建拓扑、原生预算、实际交付及冷恢复的同版记录。

## 2026-12-02 整球原生预算 / Native full-layer budget

实装手动包 **2671f008** 在 Caph II 正常落地后，以同一实机球层的设计哈希完成 8 组只读原生预检。其几何均通过，共回读 444 条分组记录。按临时设计 ID 去重，并把已实建的原拟节点 −35 绑定至实际节点 4，剩余布局为 **63 节点、146 框架、83 壳面**。全图需要纬度 **90°**，现场应力已解锁 **15°**。原有三个节点、三框架和三角壳的交付保留。新节点 4 已实交 1 点，需补 29。

| 物料 / Material | 尚需数量 / Outstanding |
| --- | ---: |
| 结构火箭，含节点 4 尚欠的 29 点 / Carrier rockets including node 4's remaining 29 points | **19219** |
| 壳面交付太阳帆 / Solar sails for shell delivery | **344848** |

上述火箭按此原生普通配方还需 **38438** 戴森球组件、**76876** 氘棒和 **38438** 量子芯片。组件本身另需 **115314** 框架、**115314** 处理器和 **115314** 太阳帆。数字对应当前选择的正常配方和理想交付，实际运输、发射与太阳帆寿命需跟现场核算。原生 1↔4 赤道框架单独复核允许建立，需 140 结构点。最新普通主档为 **138522601**，整球施工和全量交付继续跟踪。合并预算原始索引 SHA-256 为 `3F707D405C3BACC6DF36F0834504D05D0B6167863CD619129D3F34018376B86D`。 [修复准确 CI](https://github.com/Arcueid77/Spherewright/actions/runs/46718089547)

同版于 tick **138536783** 额外核对与既有边 **2↔3** 相邻的四步子图。临时节点 −25、两条框架及壳面 `[2, −25, 3]` 均在当前 **15°** 原生科技内，完整几何预检通过。成本分别为 30、120、120 结构点及 792 壳面单元，已计入上表整层需求。回执 SHA-256 为 `D50BE02134BE6228092F86C61D6888F18011E861894A047D27FE6D75DA5507BF`。实机运行将按实际节点 ID 绑定壳面，单独核对原生施工和交付。支持版本的 `DysonSphereLayer` 只由已交满自身结构点的节点发出吸附订单，`DysonSwarm` 在订单后再经历 14400 原生 tick 才交付。

到达原有返航能量储备后，`1↔4` 赤道框架于 **138544787** 实建为原生框架 **4**。终态回执验证原拓扑存续、背包守恒和结构容量实增 **140**，普通主档保存于 **138544797**。施工回执 SHA-256 `694D847A64EEBD9E8A8049FAA681B99FF56FECEB93C76F4293111B696E648ACC`。这 140 点已纳入整层原火箭需求，交付继续以原生逐项读数核验。

### 原层冷读及局部交付 / Cold read and partial delivery

`7e70b58c` 从母星通过 `observedStarId=4` 读取 Caph。**138570512** 的五页同一快照核对 **5 节点、6 框架、2 壳**，结构 **153/590**，壳格 **234/1016**。原壳 **224/224**，新壳 **10/792**。**138572018–138572882** 的 **64** 次观察均为正功率，最大采样间隔 **16 tick**，接收站 128 电力模式下 **222600–612420 W**，日照 **1** 且无透镜增益。同期原层实交达 **236/1016**。完成整层后仍需同一层闭合、各对象足额实交，并在再一次冷读后采样。 [原生记录与回执哈希](recovery-2026-12-01.md)

Five pages from one `7e70b58c` cold snapshot at **138570512** reconciled the existing Caph layer and read **153/590** structure points and **234/1016** cells. The first shell was **224/224** and the second **10/792**. In the subsequent **864-tick** window, all **64** samples from receiver 128 showed **222600–612420 W**, with a maximum sampling gap of **16 ticks**, full sunlight and no catalyst. The layer reached **236/1016** delivered cells. The complete-sphere acceptance requires the closed same layer, full delivery by object and another cold power sample. [Native receipts](recovery-2026-12-01.md)

实装 `0c6a7c67` 从气巨星 **103** 继续核对 Caph 原层。**138591547** 的同一快照，五页完整覆盖 **5 节点、6 框架、2 壳**。原壳 **224/224**，新壳 **18/792**，总壳格 **242/1016**，结构仍为 **153/590**。首个只读归档器在有效首页后因 ID 字段解析失误终止，随后另一个只读调用端沿原首页游标补完同一捕获，逐类核对唯一 ID 并保留首个回执。两端共 **17** 请求。最终索引 SHA-256 `90C5B6941DEE6BDC509C2D1F8763B2FBDBC780989877EEA7D385FD3374689FA5`。

From gas planet **103**, installed `0c6a7c67` reconciled the original Caph layer in five pages from the **138591547** capture. The original shell held **224/224** cells and the second **18/792**. The layer totals were **242/1016** cells and **153/590** structure points. After the first observer stopped at an object-ID parsing error, a separate read-only client continued from its recorded page-zero cursor and reconciled unique IDs for the same capture. The two clients made **17** requests.

实装 `b8068dbe` 冷读同一母星后，通过 `observedStarId=4` 从 **138867172** 原生快照取同层 **5 页**，按对象 ID 核销 **5 节点、6 框架、2 壳**，结构 **153/590**、壳格 **242/1016**。原生快照身份、设计哈希和页序一致，分段汇总 SHA-256 `C500D8E99E5E9D234C3ACD024AC00933D869F6E40E412AEA6BE7B363D77F2C74`。同一独立只读端还取得 **138867192** 的 600 tick 产量窗，其中 Caph 火箭、组件、帆、氘棒、处理器和量子芯片均未观测到新产消，限定于本窗口。只读端正常结束 **11** 请求。 / The exact `b8068dbe` cold cohort reconciled all five same-capture Native pages for the partial Caph layer. The captured production window is bounded to 600 ticks and the existing layer remains at its recorded partial delivery.

以该完整实机层和已保留原规划核对当前 **15°** 纬度。实际节点 **4、5** 与已记录的规划引用 **−35、−25** 的坐标偏差均约 **0.00023 m**，实际框架和壳边界均为整层规划的子集。原规划在当前限度内有 **14** 个可用节点，当前还有两条邻接已建节点的候选框架 `[-35,-34]`、`[-26,-25]`，没有新的规划壳面可完整落在这个纬度内。待从 Caph 原生现场重新算量、校验并逐步实际建造。该阶段预备索引 SHA-256 `B850FD1426201FDD90983A5708686F8080151CFCB8054C77137BE74F7A76F956`。

At the current **15°** Native latitude, the retained full-layer plan has **14** eligible vertices. Native nodes 4 and 5 matched the recorded planned references −35 and −25 within about **0.00023 m**. The plan leaves two additional eligible frames adjacent to a built node and zero additional complete faces at this latitude. Re-quote those frames from the actual Caph site when construction resumes.

### 分段产能预算 / Production-stage sizing

实装 `0c6a7c67` 在 **138596493–138596721** 通过公开 Foundry 回读正常配方、机器和额定制造功率。120 火箭/游戏分钟的全依赖计算触发 **256 台**机器上限，随后将火箭、组件、氘棒和量子芯片按明确供料边界分别核算。运行材料、场地、电网、运输和实产仍须现场验证。 / The live Foundry reads at **138596493–138596721** sized ordinary recipes, equipment and rated work power. A full dependency plan for 120 rockets per game minute exceeded the 256-machine planner limit. Separate stage queries bind their own explicit supply boundaries. Actual supply, siting, grids, transport and output require field checks.

| 产出 / Output | 每游戏分钟 / Items per game minute | 机器 / Machines | 制造功率 / Work power | 已计算的关键输入每分钟 / Selected inputs per minute |
| --- | ---: | ---: | ---: | --- |
| 蓝矩阵 / Blue matrix | 120 | 17 | 6.48 MW | 铁矿 240、铜矿 120 / 240 iron ore, 120 copper ore |
| 引力矩阵 / Gravity matrix | 60 | 100 | 34.65 MW | 氢 720、钛石 600、硅石 480 / 720 hydrogen, 600 titanium ore, 480 silicon ore |
| 太阳帆 / Solar sail | 1200 | 203 | 61.56 MW | 石矿 3600、石墨烯 600 / 3600 stone, 600 graphene |
| 火箭组装 / Carrier rocket assembly | 120 | 16 | 4.32 MW | 组件 240、氘棒 480、量子芯片 240 / 240 sphere components, 480 deuteron rods, 240 quantum chips |
| 戴森球组件组装 / Sphere component assembly | 240 | 43 | 11.61 MW | 框架、太阳帆、处理器各 720 / 720 frames, 720 sails, 720 processors |
| 氘棒组装 / Deuteron rod assembly | 480 | 64 | 17.28 MW | 重氢 4800、钛合金和超磁环各 240 / 4800 deuterium, 240 titanium alloy, 240 super-magnetic rings |
| 量子芯片组装 / Quantum chip assembly | 240 | 32 | 8.64 MW | 处理器和位面过滤器各 480 / 480 processors, 480 plane filters |

后四段合计 **155 台、41.85 MW**，由各表列边界供应。组件段会分走 **720 帆/分钟**，若同时向球壳净供 **1200**，总帆线目标为 **1920/游戏分钟**。这给出后续厂区分期和外部供电规模。实际 **138596721** 的 600 tick 读数只看到母星 **1 处理器、1 信息矩阵**产出，Caph 在所查项目中的实产为零。 / The four assembly stages total **155 machines and 41.85 MW** with their inputs supplied. Component assembly draws **720 sails per minute**, so keeping **1200** per minute for the shell would require **1920** gross. The measured **600-tick** cut at **138596721** recorded one processor and one information matrix on Home and zero at Caph among the queried products.

两次只读调用分别记录 **10** 请求。独立找到并读取实际 150 对象生产蓝图文本，`0c6a7c67` 原生检查返回完整 **150** 对象，原回执 SHA-256 `5E5BC2455645CBAF86191C6FD99122ADF2C8B5F251E1931AE94A1D10DEEEA674`。最终包的场地、施工、冷续和首批成品仍在验收清单。 / The two read-only clients each made **10** requests. The same Native installation decoded all **150** records in the selected production blueprint text file. Selected-site, construction, cold continuation and first-product evidence on the final package remain on the acceptance list.

### 工业扩产起点 / Industrial production baseline

用 **140001996** 同拓扑的完整实读把现有 **7 节点、8 框架、2 面** 与上方拟建整层逐一核对，现有对象均对应其中的唯一个节点、边或面。该方案剩 **60 节点、141 框架、82 面**。原生应力上限 **15°**，离线方案中有 **7** 个剩余节点在当前纬度内，准备这些节点后可再连接 **8** 条范围内的边。当前实交仍为 **154/930 结构、245/1016 壳格**。每个拟建项仍需新鲜原生几何、科技和成本预览。离线续跑原件 SHA-256 `DABE2C671E88EC5C1EF2746EFFCE297CB838B247AAC6A143ED5712AA1D17C1F1`。/ All objects in the complete live cut map uniquely to the candidate mesh. The offline remainder identifies work within the current latitude unlock while higher stress is researched. Fresh Native validation and delivery remain required.

`59f0749b` 在 **139224262–139224320** 实读全部四个已有工厂。600 tick 样本中，母星 **2 处理器**，两地所查六色矩阵和 Caph 火箭、帆产量均为零。Caph 的 **312** 个对象同快照全部读取，现有 **1 发射井、1 弹射器**。主网 **19.4566 MW 容量、0.999 MW 实发**，一台聚变机的缓冲为 **0**，其另一台有 **7** 根。母星全网容量合计 **54.12 MW**，扩产按所接子网、完整负载及持续燃料选择供电。观测继续跨多组原生窗口跟踪产出、物流与球层实际交付。/ The exact four-factory cut measures the current rates, generator supply and native launch hardware. The two worlds' sampled rates are the reference for choosing the next production expansion. Use service and fuel headroom on the actual connected network.

| 核算路线 / Rated segment | 每游戏分钟 / Per game minute | 设备与工作功率 / Machines and work power |
| --- | ---: | --- |
| 火箭组装，外供组件、氘棒、量子芯片 / Rocket assembly with supplied components, rods and chips | 120 | **12，6.48 MW** |
| 太阳帆组装，外供石墨烯、合并器 / Sail assembly with supplied graphene and combiners | 2400 | **80，43.20 MW** |
| 共享处理器，外供电路板、铜及高纯硅 / Shared processors with supplied boards, copper and refined silicon | 240 | **28，15.12 MW** |
| 光子合并器，外供玻璃与电路板 / Photon combiners with supplied glass and boards | 1200 | **100，54.00 MW** |
| 引力矩阵，外供透镜与量子芯片 / Gravity matrices with supplied lenses and chips | 120 | **24，11.52 MW** |

上表为分段额定预算，逐线按上游实供和发射瓶颈部署。母星已建的原 150 对象模块包括 **2 玻璃熔炉、2 钛化玻璃机、各 1 卡西米尔、位面过滤器及量子芯片机**，以及 **112 带、28 分拣器、3 仓**。接续导入实物并走图外产出线路，使其服务量子芯片及引力链。最终 150 对象施工以能实际增加短缺产能的布局为验收现场。/ The existing native module has seven useful production machines and connects into the gravity and quantum-chip chain. Scale the actual constrained producers and launchers using measured feed and power. The final-package 150-object build adds needed factory capacity.

### 本次场地与阶段供料 / Current siting and production boundaries

准确实装 `dcf88c71` 在 **140324194–140324206** 按当前已解锁设备读取分段 Foundry 预算。机台功率与真实输送和发射分别采样，原件 SHA-256 `EFEDF6B32967FF4B7358BFEE43183DC516E3448D56C975D98376F0E2B66D0C48`。/ The current Native recipe and machine limits size the following segments. Field measurements determine the actual supply and delivery rates.

| 分段 / Segment | 每游戏分钟 / Per game minute | 设备与制造功率 / Machines and work power | 外供约束每分钟 / Supplied inputs per game minute |
| --- | ---: | --- | --- |
| 量子芯片新增段 / Additional quantum chips | 7.5 | 10，2.79 MW | 氢 180、石墨烯 30、处理器 15 / 180 hydrogen, 30 graphene, 15 processors |
| 火箭装配 / Rocket assembly | 30 | 4，1.08 MW | 组件 60、氘棒 120、量子芯片 60 / 60 components, 120 rods, 60 chips |
| 氘棒装配 / Rod assembly | 120 | 16，4.32 MW | 重氢 1200、钛合金与超磁环各 60 / 1200 deuterium, 60 alloy, 60 rings |
| 太阳帆装配 / Sail assembly | 480 | 22，5.94 MW | 石墨烯、合并器各 240 / 240 graphene and 240 combiners |
| 光子合并器 / Photon combiners | 240 | 27，7.29 MW | 玻璃 720、电路板 240 / 720 glass and 240 boards |

新 150 工区优先看经度 **−84°**，该次实读 **150** 原生译位均 `Ok`，零占位、**10/10** 建筑点干地，距母星跨星站 **168.6 m**。之后依据当前角色、全库存、原生电网及场地择定。候选粗测 **275** 点，其中 **153** 点读到干地；按点连得一条候选接近路线，其末点至该图最远对象 **67.19 m**。游戏前进按每段 Native 新鲜几何、实际位姿和能量核对。/ The western candidate has an unoccupied translated footprint. The read-derived approach reaches a dry point with every projected object within the recorded distance. Actual motion and full site assessment will provide the construction evidence.

## English

This is an acceptance helper, not evidence that the sphere exists. It checks retained pages from one Native capture, deduplicates matching object IDs, and separately reports geometric closure and actual delivery. Its proof is limited to short non-Euler geodesic frames and strictly convex hemispherical faces. It rejects incomplete, ambiguous or unsupported inputs. Eight offline tests use synthetic meshes, including a 386-object sphere split across four pages; real game evidence, a second check after a cold load, and sustained receiver power remain outstanding.

## Candidate mesh on the existing layer

The [offline planner](scripts/plan_whole_sphere.py) preserves the original small triangle and proposes **67 nodes, 149 frames and 84 shells** from the historical Caph cut. Synthetic geometry checks cover both poles and 4π steradians with delivery explicitly false. This is a plan only: fresh Native design and per-step previews, 90-degree stress capability, actual rocket/cell costs, construction, delivery and cold-reload evidence remain required.

`b8068dbe` 在 Caph II 当地落地后，**138924413** 以一个完整原生快照复读了半径 **8000** 的原层。实读 **5 节点、6 框架、2 壳**，**153/590** 结构、**242/1016** 壳格。原生捕获 SHA-256 `D9DBA5C58CCDFAB0741027E79F96685C375D9DA478FD669FEF2A894998B0407C`，核对器返回 `insufficient_closed_mesh`。 / The exact cohort read the local Caph layer after grounded landing. Its complete Native capture confirms the partial shell and delivery totals. The geometry verifier reported an insufficient closed mesh. [现场保存与接续](recovery-2026-12-01.md)

**138956372** 对两原规划赤道节点及相邻两框架重新作原生分段预检。当前科技允许，需 **340 火箭**，预检 SHA-256 `CE9662780F7860FA16E811AB90F8947CDA502DA188775C252EB556E71249EC26`。**138957886／904** 实建节点 **6、7**，各增 **30** 最大结构点。**138959286／296** 实建框架 **7、8**，分别连接 **4↔6、7↔5**，各增 **140** 最大结构点。四次均核原结构与携带物保留。普通主档 **138959306**。**138959321** 的完整原生捕获实读 **7 节点、8 框架、2 壳**，交付 **153/930** 结构、**242/1016** 壳格，SHA-256 `A86E54CEEB63294DDDE413D153243AA8C1EE7F537F0A27333E8E3295268B61FE`。 / The two equatorial nodes and two connecting frames were placed on the original layer after a fresh Native quote for 340 rockets. They added structural capacity. Actual delivery remains at 153 points and 242 cells on this capture. [原档保存与航次](recovery-2026-12-01.md)

母星正常返航后以 `observedStarId=4` 复读同一原层。**138970229** 实读 **244/1016** 壳格、**1 帆** 活跃。**138972927** 壳格 **245/1016**、活跃与在途帆均 **0**，原 **153/930** 结构保留。两份完整原生捕获 SHA-256 `A633111917393A97D8FCD8B1B351078B7FBC62DFFDA87A2551F5A15A2E76026B`、`D59745A1C3FF97840CF1DFDB8AF0E96D4FC9D5E585D7509F2F424BFFCF21C2DC`。本批原轨道 **3 帆** 与已交付壳格净增 **3** 对应。 / After the ordinary Home return, two Native observations tracked the original Caph layer as its delivered cells rose to 244 and then 245. The tracked orbit emptied and the structural total was unchanged. The full-layer acceptance remains open. [本批实物生产和弹射](recovery-2026-12-01.md)

**139097081** 原生可见火箭 **3** 由 Caph II 发往原半径 8000 层的节点 **4**。**139098774** 在途为 0，节点 **3/30→4/30**，整层交付 **153→154/930**，壳格 **245/1016**。**139101649** 完整同会话原生页再次核对相同结果。实际在途、交付、完整页 SHA-256 `D7259187C81A3A17E6DA10350EC7942123BC80B140F2D4496467D31CBD54233D`、`2019A832E27CB20F262A8CB884B3F83DE8DE18D2E3B4776DC8ABFBFBCC297781`、`3AA8DFEEE9AC933EC248BEAA89F970913559A805F95AB9D882D591086B8BA39D`。/ The newly manufactured rocket reached the original node and added one physically delivered structure point. The follow-up complete layer capture confirms the same totals. [守恒送料与原飞行回执](recovery-2026-12-01.md)
