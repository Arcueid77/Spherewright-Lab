# Caph 原球层首轮延伸 / First extension of the existing Caph layer

2026-12-02，唯一写入者使用产品 `5aa7ab956567d6b88f39ad149695bf4a57866b2a` 的 0.7.0 手动归档，在原有 Caph 成熟和平档完成一次普通赴 Caph II、投料、制造和发射。游戏版本为 `0.10.35.29151`。手动归档 SHA-256 为 `24aecccec26d85d18bc34ba5f0d20e04e76749cb23270bb8801c6df1ea123385`。 [准确产品 CI](https://github.com/Arcueid77/Spherewright/actions/runs/46702072125)

| 现场 | 实读结果 |
| --- | --- |
| 原有球层 | star 4 / layer 1 / 半径 8000。四个同一原生快照分页分别覆盖原 3 节点、3 框架及 1 面，实交付 150/150 结构点和 224/224 壳面格。 |
| 产线供料 | tick 138449826，8 个光子合并器 1404 从背包转入本地制造台 43 的太阳帆配方 70。tick 138449844，6 个框架材料 1125 转入制造台 46 的组件配方 81，背包余 4。两份回执都核对了扣料、入料和其他库存守恒。 |
| 新节点 | tick 138451010，原生操作在原球层一次建成节点 4，增加 30 结构点容量。原结构、交付和背包均经原生回读验证。 |
| 火箭 | tick 138451872，分拣器 125 实读携 1 枚火箭 1503，送向 Caph 唯一发射井 103。tick 138452686，发射井实读 1 枚在途，来源为 402，目标为球层 1 的节点 4。tick 138454516，在途回到 0、该节点实交付为 1/30。原三节点仍各 30/30。 |
| 太阳帆 | 原轨道 1、唯一弹射器 64、初始轨道与在途均空。仓 45 的 10 张太阳帆经分拣器 132 和 73 正常进入弹射器。tick 138460928 实读 2 张在途、轨道仍为 0。tick 138462809，仓库、弹射库存、在途均为 0，轨道 1 实有 10 帆。tick 138463569，分拣器 132 的筛选恢复为原物品 1503。 |
| 接收站 | Caph II 实体 128／发电组件 4／网 2，电力模式，无透镜、无增益，42 个样本日照强度均为 1。tick 138456696 至 138457296，最大采样间隔 18 tick，实发 **219120–219240 W**。新鲜光子模式准备在提交前由原生科技门拒绝，具体错误为 `ray_receiver_photon_product_locked`，接收站继续保持电力模式。 |
| 普通保存 | tick 138454534 保存首次节点交付，tick **138463579** 保存首批发射与原筛选恢复。 |

该批太阳帆入轨时尚无新的未填壳面。后续须取得全层原生成本、应力纬度、闭合拓扑及各对象完整交付，并在关机冷恢复后重核整球和实际接收功率。光子正向切换和产出需等待原生科技解锁。

The `5aa7ab95` manual package extended the original Caph layer through Native operations in the mature peaceful save. The original paged capture reconciled 150/150 structure points and 224/224 shell cells. The local assemblers received eight photon combiners for sails and six pieces of frame material for Dyson sphere components. One rocket was seen in flight from planet 402 to newly created Layer 1 node 4, which subsequently reached 1/30. The sole ejector sent ten sails from existing storage into orbit 1. The sorter was restored to the rocket filter and the result was normally saved at **138463579**.

With clear daylight, electricity mode and zero catalyst, receiver 128 generated **219120–219240 W** across 42 samples spanning 600 game ticks, with an 18-tick maximum gap. The fresh photon-mode preparation returned `ray_receiver_photon_product_locked` before commit. Full-layer closure and delivery, post-cold receiver output, and positive photon-mode production remain open.

## 受保护证据的指纹 / Protected evidence fingerprints

| 回执 / Capture | SHA-256 |
| --- | --- |
| 发射井与火箭在途 / Silo and in-flight rocket | `5c59f75a2581f28ebd0066ac0586a8df013318938e659d557bb02fb8aef7ec38` |
| 同一发射井的目标结构点 / Target structure delivery | `627f452351edc1a688de2b4bc244c596c23cbb37ee5868b7c90e47580ed7fd9c` |
| 最终太阳帆原生捕获 / Final Native sail observation | `4cf07d12b8a3ef5f06621377d16b42aa15eed1ddfe0463087314b6a1e3d1db09` |
| 接收站原始样本 / Receiver samples | `6bc6b95f299a0f7d30b3b8e9270001012c9d1361a4c77f80e1d87ba10cd483c4` |

## 第二批实物投入 / Second finite supply batch

- `2671f008` 下原生框架 4 于 **138544787** 建成。接近厂区时第一次移动原终态为失败，瞬时失去接地，最后通过原生 Walk／零速读回。在另一个明确目标的新鲜只读干路检查通过后续走。第二次失败为 `position_stalled`，距最后目标 **1.77 m**，原生只停止该指令，角色再次接地停稳。两笔原动作均保留，为后续实测使用现场实读位置。
- 新鲜读取确认角色处在 80 m 施工半径内，距帆机 43、组件机 46、火箭机 47 和站 133 分别 **6.57、10.74、17.32、31.49 m**。从站 133 守恒取 10 处理器，库存 **86→76**。随后分别投 8 光子合并器至 43、12 框架及 12 处理器至 46、4 氘棒至 47。最后氘棒输入 **4→8**，角色背包仍有 8。五个动作都保有准确原生回读和实物守恒。普通主档 **138547219**。
- tick **138547301** 组件机开始正常工作，首个加工已经扣除对应的 3 框架、3 帆和 3 处理器。tick **138547353** 实读帆机工作，并已投入首对光子／石墨烯原料。继续追踪原批火箭制造、发射、两枚交付和剩余材料。
- 两次原失败报告 SHA-256 为 `24520386E991B933ED90BD0EE467AE5837E31908E54CECB6D034A8C55D695A92` 和 `90371B17D9F7B58D459808B6A87239FCDE7C274D44D65B0C25004E211EC724C6`。有限投料并普通保存的阶段索引为 `3C4291A619A1ADF39158507A2EA470112DFF307B5E8EA8E779491C87E5952B05`。

## 两枚火箭交付及第二壳面 / Two rocket deliveries and the second shell

- 实机确认本地火箭经过传送带 123，在 **138549209** 到达唯一发射井。第一观察窗实读第一枚飞行，结束时仍在等交付，因此保留全部原样本后续开第二只读窗。后窗实际捕获两枚独立原生轨迹同时在途，均于 Caph II 发射至同一原球层节点 4。两次交付分别于 **138551283、138552339** 首读，层结构点 **151→152→153**，节点 4 **1→2→3**，最后原生火箭池无在途。两窗分别发出 **325 与 149** 次只读请求。联合索引 SHA-256 `4B501F3C9E38D506F40689C9DAD6F4606217A95690145369A01B0B48155F5475`。
- 两枚交付后，以同一层新鲜几何预检分别建成节点 **5**、框架 **5**、框架 **6** 和以 `[2, 5, 3]` 为边界的原生壳 **2**，原生 tick 依次为 **138552537、138552553、138552569、138552585**。四笔均证明 Native 原对象、背包守恒及既有拓扑保留。实际新增 **270** 结构点容量和 **792** 壳面格。普通保存 **138552601**，回读 **153/590** 结构点与 **224/1016** 壳面格。结构证据 SHA-256 `D60F5CDC2B17FA7E5FEA162BC594BC35E38C2B6D396BFF2B6AD511DDE0CD810B`。
- 新壳旁的原生快照显示既有轨道 1 仍有 10 枚太阳帆，弹射器空仓且零在途。普通仓 45 收到此次太阳帆产线剩余的 **8** 枚。以明确的 10 枚既有帆基线，观察暂用分拣器 132 后的新发射和壳面吸附订单。

### 吸附排队与返航备料 / Absorption and return cargo

- 原生 tick **138554353** 在同一拓扑下报告既有 **10** 帆全部进入吸附订单，节点 **2、3** 分别排队 **5**，实交仍 **224/1016**。支持版本的吸附按原生 tick 推进。层回执 SHA-256 `E4801C5F1E4AF8DC274547EBAB7AB042B9DEEC626AFFECFA2A327182B3A23954`。
- 实物仓 45 的 **8** 枚新帆已全部经正常分拣与传送进入唯一弹射器 64。tick **138554367** 实读弹药 **8**、无在途，原生瞄准 `Blocked`。原筛选 **1503** 于 **138554331** 恢复并在 **138554343** 普通保存。弹射器回执 SHA-256 `CF9F7623891E200187439E9285342C0C00AA2697F2745FFFF14026EC6A80D8E5`。
- 原生守恒取出 **24 处理器与 20 钛锭**用作母星科研备料。站 133 **76→52**，普通主档 **138554415**。随后原旅程返航受理，使用原返回目的地及保留额度。备料和保存阶段索引 SHA-256 `F98CCB686660237A675D50C386189617C878D7AE3A127271D7B12CC3BDF2FC0C`。

## 母星原生跨星运输 / Native Home-to-Caph shipping

- 同一成熟档在 `62e720f9` 通过母星实际链 **7525→7535→7526→1657** 向 Caph II 星际站 **2**（全局站 **3**）发出 **3 氘棒**。**138781272** 原生船实载 3 指向全局站 3，**138782130** 原生翘曲状态为 1，船剩一个翘曲器。两份回执 SHA-256 `CC74E07178F64A3D335CAA92C6F937DDBE585BC0B117002A23E8680B7C197370`、`3DF12453CE0CE1FDFF014F9A5C94E77D8F8F1CDB77BB53B12A6AA8DD49385202`。18 组到港前样本及 **77** 次只读调用正常结束。
- **138784482** Caph 为 **0 实物、3 在途**。**138787692、138788273、138790503** 实读 **3 实物、0 远程订单**，同期母星船已空载回航。首末实物回执 SHA-256 `254A2C84A3A10D25841BBC9AAA6223404DEB1519A5D12B340136611BE8864BCF`、`0F0FCBAEA74F090E059D778D7D6F322760494DD57221F91E5BAD587502D70682`。普通主档 **138790462** 覆盖此批。阶段未向 Caph 仓人工入料。
- Caph 星际站设本地供应、远程需求。末次行星站 133 尚无 1802 实物或订单，两空闲运输机，设最小配送 **10%**。下游搬运须另以原生门槛、订单和物理交付核实。 / The shipment belongs to the original Home export feeder and the original Caph destination. The port held three actual rods after the vessel switched to empty return. PLS 133 still had zero rods and orders at the later cut. Follow the local Native distribution leg before counting any rocket feed.
- 新制八根氘棒的两次实物入站分别在 **138846645、138860403** 观察。前后两次本地订单均归零。冷读现有行星站 133 的出口 10 使用 1802 槽，接传送带 177。早先同档 **312** 对象原生工厂切面中，177 的顺向路径通往发电机 **241、20**，而通往火箭机 **47** 的另一路从 139 出发。下一次当地验收先新鲜核对发电机实际燃料、火箭机 47 的氘棒和组件，以及两个出口的连接。 / The two additional four-rod loads reached Caph. The original PLS fuel outlet is connected to belt 177. The earlier full factory cut traces that belt to generators 241 and 20. Belt 139 reaches the rocket assembler. Check the current fuel buffers and routing on site before using those stocks for assembly. [实物航次 / Physical cargo receipts](recovery-2026-12-01.md)

- `b8068dbe` 于 **138870402** 通过公开原生诊断同时读到 Caph 两网满供，网络 **2** 有 **572855 J/t** 容量，实际供需均 **16650 J/t**。同切面帆机 **43** 缺光子合并器 1404，组件机 **46** 缺框架 1125，火箭机 **47** 的短料链追至 46。覆盖在同一次原生切面的诊断 SHA-256 `F7A80C00A2CFAB5C8C69BA815DF9362F7C1CA06E7B75CECD908DC2D9B849F434`，独立端 **6** 次只读正常结束。生产接续优先检查这两项的实际送料，再重新核对发电与发射。 / The exact diagnostic snapshot measured full electrical service on both Caph networks. Sail assembler 43 lacked photon combiners and component assembler 46 lacked frames. The observed rocket shortage traced through assembler 46. These are the first physical supplies to check on the next visit.
- **138889868** 守恒把 **4 合并器**送入母星原仓 7538，沿原链 **7538→7546→7540…7544→7536**。**138890350** 原生船实载 **3** 指向全局站 3，Caph 星际站的对应预留为 **3**，随后母星站尚有 **1 实物**。实载 SHA-256 `F398D50425C03590C33184EBCD60FFFE0A3FEF994902913E1665B880BB697C38`。正在观察 Caph 星港接收、PLS 133 交付与帆机 43 实耗。 / Four actual combiners entered the original Home export feeder. The vessel left for Caph with three physical combiners and the Home station retained one. Follow native port stock, local delivery and assembler usage for this shipment. [母星物料回执](recovery-2026-12-01.md)
- **138891110** 原船进入翘曲，仍实载 **3 合并器**、余 **1 翘曲器**。**138893786** 原船空载返，**138893790** Caph 星际站 2 实见 **3 货、0 远程订单**。翘曲、返航及物理到港回执 SHA-256 `C41597BC419CB211F70E336D79F5AEE18A14C6AC6CBF1A35BA4109A90B738106`、`105E1F3BF62E686B980149CA27D825E585DB93C35F270DF2F25A550A93CD2EE0`、`F4ABAF54DAD0543E149492C1507D3DD4D9AAE26038005C789E4CAF2AC38CC1A6`。独立 **42** 组、**131** 次请求正常关闭。PLS 133 在该窗仍 **0 入货、0 本地订单**，当前配送设置为 **10%**。下一切面继续读取原实物仓、实际取货或帆线。/ The exact vessel went to warp with three physical combiners. It later turned home empty, and the Caph interstellar port held all three. The planetary station had yet to receive them at the end of this Native observation window.
