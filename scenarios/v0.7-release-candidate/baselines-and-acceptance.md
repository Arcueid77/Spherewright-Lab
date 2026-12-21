# 0.7 基线与验收清单 / Baselines and acceptance

记录截至 2026-12-02。各项通过状态均按列明的源码、归档与实机范围核对。完整原始记录和备份保存在 Lab 本地受保护目录。

## 当前成熟档基线 / Mature-save baseline

- 最新完整关停保护包含 **3980** 项，主档与 LastExit 均为 **139198520**，原生世界身份及两份保护副本已复核。`59f0749b` 开发手动包已完成同源原位安装及隔离验证。最新冷读与原生首笔现场以活动交接为准。 [活动交接](../../operations/active-handoff.md) [冷读与保护记录](recovery-2026-12-01.md)
- 原层完成首轮延伸，新增节点 4 收到第一个结构点，10 张太阳帆实际入轨。现有原球层四页同快照覆盖完整。接收站在一段明确日照条件下的 42 个样本均有电力输出。后续验收继续覆盖整球拓扑、全部交付、冷恢复和正向光子生产。 [Caph 首轮实机](caph-first-extension-2026-12-02.md)
- 按支持版本核对的目录含 175 个物品、162 条配方和 315 个科技原型及对应存档状态。逐 ID 完成等级、物品用途及排除理由仍在核验。 [物品台账](item-ledger.md) [科技台账](technology-ledger.md)

### 0.7 启动切面 / Starting cut

- [0.6 实机记录](../v0.6-ascension/acceptance-2026-11-20.md)证明和平、非沙盒、1× Caph 自有世界中的原有设计为三个节点、三条框架和一块三角壳面，实交结构 **150/150**、壳面单元 **224/224**；冷恢复后该原拓扑及交付数一致。它不证明 0.7 的全恒星覆盖。
- 2026-12-01 原阶段正常保存和关停后，主档及 LastExit 均为 tick **136893004**，同一受管世界。**3298** 项保护文件及副本完整核验。累计 **15803742** tick，保留 **54000** tick 返航及 **3000** tick 清理储备。原备份保留了 LastExit 较此前主档高 3515 tick 的两个切面。
- 同档原生回执证明隔离仓与背包间转运 80 氢、270 蓝矩阵和 238 红矩阵守恒；应力 `1523` 成功入队，计划需求五色矩阵各 3000。下一帧能耗保护导致暂停隔离，已正常保存；排队及隔离原因见[接续记录](recovery-2026-12-01.md)，科研持续进度和冷恢复尚未证明。
- 起始产品依赖锁为已通过准确 CI 的源码 `f88978fd`，当时安装 `9cff09f6`（源码版本 `0.6.0`，开发目标 `0.7.0`）。独立事务、组件、版本戳和 3298 项备份停机核验通过。后续安装与运行身份以根目录 source lock 和当期接续证据为准。
- [物品台账](item-ledger.md)由同一受管存档的历史原生物品读取建立，含 175 个 ID；[科技台账](technology-ledger.md)由历史状态读取建立，含 315 个状态 ID。两次读取的原生版本和受管身份已核对，但它们不是当前等级或完整科技目录的证明，候选版本仍须重新核对。已有 16 项可复用的同档实机用途证据，涵盖原料、组件、运输设施、发射物和接收站；其余逐项待复核，不预设黑雾排除。

## 新档基线 / Fresh-save baseline

- [ ] 最终候选包身份、安装及支持的原生版本已核验；和平新世界由公开接口创建，记录独立身份和初始科技、资源与保存状态。
- [ ] 正常产出首颗电磁矩阵；正常保存并读档，核对同一世界和早期进度。到此停止新档验收。

## 成熟档验收 / Mature-save acceptance

- [ ] 冷加载最新受保护进度；核对球层半径、节点、框架、面边界、原有交付量和相关科研及生产状态。
- [ ] 在原球层上研究所需纬度的戴森球应力系统，正常制造、发射并实际交付所需火箭和太阳帆。
- [ ] 证明同一球层闭合包围恒星及双极；逐节点、框架、壳面核对实际交付均达原生需求。若读取截断，以同拓扑分段、覆盖、去重及完整性核对汇总。
- [ ] 正常保存、冷恢复后复核同一拓扑和交付数；在声明的接收条件、采样时段与最大间隔内，证明接收站持续采样非零输出。
- [ ] 获取支持版本的原生科技、升级、物品目录，按 ID 建立可追溯清单。逐项记录科技/升级完成等级、物品实际用途或黑雾排除理由；已有同档实证须具可核验证据。
- [ ] 完成所有非黑雾科技，包括临界光子、反物质、宇宙矩阵和「任务完成！」的正常生产科研链；有限升级满级，无限升级进入可重复档且完成至少一级；保存后核对等级。
- [ ] 范围内的每种物品和每型号设备／建筑都要有至少一条实际用途证据。物品可用配方实耗证明，传送带要有运送货物的记录，设备／建筑要有投入使用的记录。仓库与背包之间的转移只证明库存移动，不证明实际用途。 / Each in-scope item and each equipment/building type needs at least one record of actual use. Actual recipe consumption can prove item use, a belt requires a cargo-transport record, and equipment/buildings require a record of use. A storage-to-inventory transfer proves stock movement only, not actual use.
- [ ] 玩家仅提供原生蓝图代码或明确指定的文本文件，即可由外部 Agent 读取整图并综合输入、输出和电网选择位置与朝向；原生检查地形、占位、距离、科技和库存。对不支持的具体对象、设置或连接给出原因。
- [ ] 读图、选址、供电评估、产线规划和施工记录均支持 150 对象，并以存档批量建造科技约束整图；默认整图单批，第 32 件验证后继续第 33 件。支持指定较小批量、暂停、取消后续施工、逐件扣料和按原记录续建。
- [x] 用 `5aa7ab95` 手动候选归档在成熟档实测含设备、带、分拣器的 150 对象生产蓝图；记录选址帧耗，中途普通保存和冷恢复，按原记录续至 **150/150**；证明每件仅建一次、扣料和连接正确，并接通图外供电、物料及输出，观察首批成品抵达输出端。此前 150 段传送带离线记账不满足此项。 [准确手动包实机证据](recovery-2026-12-01.md#150-对象手动包验收完工及出料)。
- [x] 准确候选手动归档 `dcf88c71` 在同档完成 **150/150** 实机、原记录冷续、**155** 双向内部连接、逐件扣料与图外石矿和首批玻璃出料。正常保存 **140383283**。 [准确归档实机验收](recovery-2026-12-01.md#准确候选整图完工--exact-candidate-factory-completion)
- [ ] 在拟晋升的最终 1.0.0 工件下，结合成熟档实际扩产，完成同样的 150 对象生产蓝图验收，并记录准确工件、选址帧耗、中途冷续及首批图外出料。 / Run the full 150-object production acceptance on the final proposed 1.0.0 artifact as part of useful expansion in the mature save.
- [ ] 在该第二独立档形成一条一致证据链，验证安装、升级、保存恢复、多次正常退出、一次可控异常退出、长期离线恢复、多日运行和性能回归；保护成熟档最新进度。

## 发行工程 / Release engineering

产品中英文 0.7 变更记录已加入 `879273ddd3cb910a0a5b036d7acc426d74c2de66`。本地文档核对 **338** 份 Markdown、**36** 对完整双语文档、**1067** 个相对链接及锚点通过，准确 [CI 47097487882](https://github.com/Arcueid77/Spherewright/actions/runs/47097487882) 通过。当前工场和运输证据绑定实装 `083d9e2b`。 / The proposed 0.7 changelog is recorded in both languages and verified on its exact commit. Current gameplay evidence identifies the installed `083d9e2b` cohort.

同源开发归档 **083d9e2b22f382dd716c45610d87f17ca701a91d** 已按干净源码生成并重算 SHA-256。手动包 `7850173AE70132C4D8C2268FD49CEBEF4459776E8652FA6ACB38DD7E23A703E2`，Thunderstore 包 `C43F0317F3279E2B3002EB3990E35D976869A8C2FEE7FD6B51AD5E22BAE6A848`。分别 **244** 和 **14** 个文件。运行中的成熟档触发安装器互斥，包级安装与回滚的隔离演练留待停机。准确 [CI 47064276010](https://github.com/Arcueid77/Spherewright/actions/runs/47064276010) 通过。与此前 **dcf88c71** 的干净开发手动包实读各 **76** 工具、**1** 资源和 **366** 个契约类型。新增恢复模式影响一个工具说明、指南资源和模式常量三处，比较报告 SHA-256 `A0E01ED52862B5F72508C2EC80DEB93EA8935B1CF991E8812A7F5C3DC83788B8`。最终晋升仍需准确合格归档的零差异结果。

Exact clean development archives were built and rehashed. The archive comparison detected three public changes associated with the owner-authorized Home restore. The final qualifying pair still needs its zero-difference promotion comparison and the packaged transaction exercise during a game-off window.

从该 Thunderstore 开发包单独解出 **Spherewright.Mcp.exe**，按清单实核 SHA-256 `59919BAC1CE9DD7DCF902E1D4281057DAD4A1982A62C582BCB22BB2A67D999C4`，启动于隔离桥接描述地址。实读初始化、工具 **76**、资源 **1**、指南正文与同源手动包逐项相同，两个元数据文件的哈希均为 `9B4F515772223CEE32063DB61964B4DAADB413403399EBE9D3830EA96F238F36`。此切面的实机安装调用数为 **0**。 / The extracted standalone MCP from the Thunderstore development ZIP matched all four public responses from the same-source manual ZIP and closed normally in isolation. The package installation and gameplay checks remain separate.

逐 ID 验收账本可用 `verify_catalog_ledgers.py --require-complete` 作最终对账。它报告待证物品 ID，以及有限科技和无限档首级的完成数。交审时同时核对两档的原生回执。 / The optional `--require-complete` gate reports the remaining item IDs and requires the recorded in-scope technology levels and item use at review. Check those recorded entries against the two saves' Native receipts. [账本核对器 / Ledger verifier](scripts/verify_catalog_ledgers.py)

已用 `dbded944` 的真实 0.7.0 手动归档和从同一快照只改两个产品版本定义的本地 1.0.0 提案做自动比较。在核对双方预期版本、源码戳及输入哈希后，初始化、76 工具、1 资源和 358 个公共契约类型及常量的比较为零差异。最终交审仍使用最终合格归档完成比较、行为兼容与迁移验收。 [准确 0.7 源码 CI](https://github.com/Arcueid77/Spherewright/actions/runs/46725468550)

归档接口核对器直接校验两份 ZIP 的 SHA-256、提取并核对清单中的 MCP 文件、启动隔离 MCP 后读取完整接口，并输出带来源戳和文件哈希的比较报告。`ef782dd5` 的 0.7.0 原归档与其本地 1.0.0 版本试片实读 **76 工具、1 资源、360 个公共契约类型**，比较零差异。错哈希输入在启动 MCP 前拒绝。报告为本地试片保留 `sourceDirty=true`，最终验收仍用实际合格归档，另行核对存档和行为。 [归档核对器](scripts/verify_manual_archive_interface.py)

执行同批合格工件的晋升核对时，使用 `--require-clean-promotion`。两个归档必须来自 clean 源码。若提交不同，核对器在启动两端 MCP 前核实候选是基线的后代，并逐字核对 `SpherewrightProduct.CurrentVersion` 的版本替换。允许同步替换 `Directory.Build.props` 的准确版本前缀以及新增该版本的 Thunderstore 更新日志。随后实读两份归档的 MCP、协议握手和公共契约并比较。 / Use `--require-clean-promotion` for the clean qualified archives. When the commits differ, the comparator verifies ancestry and the exact product-version constant change before starting either MCP. The permitted packaging metadata are the matching `Directory.Build.props` version prefix and the new Thunderstore changelog for that version. It then compares the archived MCP surface, handshake and public Contracts. [归档核对器 / Archive comparator](scripts/verify_manual_archive_interface.py)

两份 clean 0.7.0 开发归档 `e75fe1d1` 和 `62e720f9` 的隔离实读仍各有 **76 工具、1 资源**。比较器抓到仓间配送及补机带来的 **9** 项差异，其中公共契约类型数 **364→366**，涉及配置、转运、代理操作手册及配送器契约。比较报告 SHA-256 `C81D0F8D00BF3FF23C46D1914782F328C83BFF9E27DD6465A02D0617644A5D03`。严格晋升命令对两份 0.7.0 归档保留版本拒绝。/ The two clean 0.7.0 development archives expose 76 tools and one resource each. The projection reports nine courier-related differences, including an increase from 364 to 366 public contract types. The strict promotion command rejects a pair of 0.7.0 archives on its version check.

下一对 clean 开发归档 `62e720f9` 和 `2b8cea57` 复核 **76 工具、1 资源、366 公共契约类型**。实际差异仅为仓间开通的 `spherewright_prepare_configure_building` 模式说明和资源操作手册内容。报告 SHA-256 `E7C656028883A4A0B48B0730CC46291739D6F54420F3ADABFECBBA8DF77C12FA`。/ The next two 0.7.0 archives retain those counts and their public contract types. The projection reports two changes tied to the stocked commissioning description and the published agent playbook.

`2b8cea57` 准确 CI 的独立安装夹具通过 **13** 项事务测试（**82** 个故障点）、**3** 项中断恢复检查（**2** 次子进程中断）和 **7** 项跨运行时升级、回滚与恢复用例。随后同源开发手动包已实际原位安装，完整保护并冷读成熟档。最终晋升包、独立存档的异常退出和多日记录继续核验。 / Exact `2b8cea57` CI passed the synthetic transaction, interruption and cross-runtime installer checks. The same-source development manual archive was then installed and cold-loaded in the protected mature save. [Windows 事务测试 / Windows transaction job](https://github.com/Arcueid77/Spherewright/actions/runs/46795823923/job/143169551446) [跨运行时测试 / Cross-runtime job](https://github.com/Arcueid77/Spherewright/actions/runs/46795823923/job/143169551174)

两份已核来源的 `0.7.0` 开发手动归档 `2b8cea57` 与 `b8068dbe` 重新解包，在隔离 MCP 中读取完整初始化、目录和指南，再比较公共程序集。双方均为 **76 个工具、1 个资源、366 个公共契约类型**。初始化、资源定义及契约投影相同。比较器记录三处差异，分别为 `spherewright_list_resource_nodes` 和 `spherewright_prepare_harvest` 的说明，以及嵌入指南内容。两工具的参数模式相同。比较原件 SHA-256 `A6F3EFD7C2E46298212FB78DADBA7383D5DC2C574EE05EC10E9B52264B844577`。此记录用于开发回归，归档晋升仍需最终两包运行严格比较。 / The two exact development archives exposed the same initialization, resource definitions and 366 public contract types. The isolated MCP captures had 76 tools and one resource each. The comparison detected the two documented harvest descriptions and the guide content. Both tool argument schemas matched. The final archive pair still requires its strict promotion check. [准确产品 CI / Exact product CI](https://github.com/Arcueid77/Spherewright/actions/runs/46802582175)

- [ ] 冻结 MCP、协议、错误码、版本握手、兼容及迁移规则，自动证明最终合格 0.7.x 与拟晋升 1.0.0 公共接口差异为零。
- [ ] 无已知 P0/P1；中英文文档、诊断、版本清单和发行说明一致。
- [ ] 准备同源 GitHub 手动包和 Thunderstore 兼容包，验证自包含安装、升级、卸载、失败回滚和组件部分替换；记录两份 SHA-256 和准确产品 CI。
- [ ] 两档实机证据和剩余问题齐备，提交所有者交审；不创建正式标签、Release 或商店上架。
