# 0.7 Release Candidate 阶段规则 / Stage rules

## 当前授权和来源 / Authority and source

2026-12-01，所有者要求自主推进至候选版可交审，以产品仓本地最新版中英文 0.7 路线图和本次明确的验收要求为准。产品路线图单独提交为 `2480c94aad51d728ff07e9638e152d0c4c217c6c`，其[准确提交 CI](https://github.com/Arcueid77/Spherewright/actions/runs/46475882178)通过。规则评审逐项对照了本次所有者指令、两份路线图以及 Lab 现行规则；下面的表格是验收清单，不是已通过声明。

所有者授权在现有 `main` 开发、测试、单一目的提交和正常推送；准确产品提交 CI 通过后才能选入 Lab 固定依赖，按实机需要冷安装同源程序。授权和平新档及 Caph 成熟自有档内正常科研、制造、运输、施工、保存和恢复；按新鲜原生事实自行核算并记录合理有限的研究、材料、施工和运行时长增量，保留返航与恢复储备。普通补料、保存、读档、选址和同范围修复无需逐项请批。旧 0.5/0.6 专属用料及运行额度不覆盖本次明确的 0.7 授权，但历史实耗、原回执与隔离继续保留。

新建 Git 分支或会创建分支的 worktree、回滚或覆盖较新存档进度、破坏性 Git 操作，以及正式标签、GitHub Release 和商店上架仍需所有者决定。旧版本的发行授权不延伸至 0.7 或 1.0。

仅通过公开 MCP/Plugin 驱动游戏；唯一游戏写入者。先离线准备、完整备份和首笔真实操作包，再通过既有启动入口启动。**两个计时独立记录：**从 DSP 进程启动到首笔真实操作仍以 300 秒为硬上限、120 秒为优化目标；从正常返回主菜单请求开始到恢复后首笔真实操作另以 300 秒为完整周期优化目标。不得以重启、延迟起始时间或把恢复后的只读检查算作实操来缩短任一计时。若现有现场数据证明启动硬上限无法合理容纳启动，应依据所有者本次有限运行时长授权先记录具体依据、有限新上限与原始计时，再执行。正常返回主菜单前，在运行中完成大部分停机后准备：预复制并校验完整备份、记录文件数与清单摘要、验证目标和脚本参数、准备正常主档及严格较新 LastExit 两条调用路径，并准备首笔真实操作包。关停后只补复制最新差异、比较完整清单、核实固定主档和 LastExit 的新鲜角色／tick／身份／完整性、完成冷装，然后立即启动和恢复。旧进程描述符不得复用；恢复模式只根据当前进程的新鲜 Native 状态与实际档案事实选择。不得重启或重放来掩盖超时。采用 fresh Native 检查、准备和提交，保留逐件扣料、施工时间、原动作回执、结果未知隔离及实际账目；失败先调查现场与原动作。只读、规划、测试和有界离线工作可在自然生产等待期间进行，不能启动第二个游戏写入者。

Use only the public MCP/Plugin interface and keep one game writer. Finish offline preparation, a complete backup, and the first real-action packet before the existing launch entry starts DSP. **Record two independent clocks:** the process-start-to-first-real-action gate remains a 300-second hard limit with a 120-second optimization target; the full cycle from dispatching a normal return-to-menu request through the first real action after recovery has a separate 300-second optimization target. Do not shorten either clock by restarting, moving its start time, or counting read-only recovery checks as work. If current live evidence shows the startup hard limit cannot reasonably contain startup, first record the basis, revised finite limit and original timing under the owner's applicable finite-runtime authority. While the process is still running, pre-copy and verify the complete backup, record file counts and manifest digest, validate targets and parameters, stage both normal-primary and strictly-newer LastExit call paths, and prepare the first real-action packet. After shutdown, copy only the latest delta, compare complete manifests, recheck fixed primary and LastExit roles/ticks/identity/completeness, cold-install, then launch and recover immediately. Never reuse a descriptor from an old process. Choose recovery mode only from fresh Native status for the current process and actual save facts. Do not restart or replay to hide a timeout. Retain fresh Native prepare/commit, per-item debits, construction time, original action receipts, unknown-result quarantine and actual accounting; investigate the scene and original action first after a failure. Read-only inspection, planning, tests and bounded offline work may continue during natural production waits, but do not start another game writer.

### 快速恢复准备与固定档选择 / Fast recovery preparation and fixed-slot choice

当前 `0.10.35.29659` 只按 Native `trial` 实测范围处理。先读取新进程的公开 status，要求精确版本、`trial`、主菜单未载入和进程描述符绑定当前进程；再由现有 29659 保存检查器独立核对固定主档与 `LastExit` 的完整性、和平模式、版本、完整文件覆盖、精确世界身份和实际 tick。身份不匹配、进程描述符过时、槽角色或 tick 不清楚、档案较旧／损坏、进度下限未知均停止，不以 `AutoSave0` 或其它槽自动兜底。

Treat Native `0.10.35.29659` only as the observed `trial` scope. Read fresh public status from the new process and require the exact version, `trial`, an unloaded main menu and a descriptor bound to that process. Use the existing 29659 save checker to independently verify completeness, peaceful mode, version, full-file coverage, exact world identity and actual tick for the fixed primary and `LastExit`. Stop on identity mismatch, a stale process descriptor, unclear slot role/tick, older or damaged saves, or an unknown progress floor. Never fall back automatically to `AutoSave0` or another slot.

可复用的纯离线检查器为 `scripts/recovery_mode_selector.py`。它只消费已验证事实，不读文件、不连 MCP、不提交恢复或确认。主档和 `LastExit` 完整且同 tick 时返回 `default`，不带 `userConfirmedInConversation`、`minimumRecoveryGameTick` 或 `expectedRecoveryGameTick`。仅当固定 `LastExit` 严格较新、覆盖已知进度、身份及完整性核验通过，并且现有明确授权逐项绑定该候选 tick、摘要和进度下限时，才返回 `verified_newer_lastexit` 及对应精确 tick 边界。MCP 调用仍须先完成新鲜 prepare；`userConfirmedInConversation=true` 只能由已核实的实际对话确认填写，选择器绝不生成该字段。提交前仍按原 action/idempotency 回执核销。合成边界由 `scripts/test_recovery_mode_selector.py` 覆盖。

The reusable pure-offline checker is `scripts/recovery_mode_selector.py`. It consumes verified facts only; it does not read files, connect to MCP, prepare a resume, commit, or confirm. When complete primary and `LastExit` have the same tick, it returns `default` without `userConfirmedInConversation`, `minimumRecoveryGameTick` or `expectedRecoveryGameTick`. It returns `verified_newer_lastexit` with exact tick boundaries only when the fixed `LastExit` is strictly newer, covers known progress, passes identity and completeness checks, and an existing explicit grant matches that candidate tick, digest and progress floor. The MCP call still requires a fresh prepare. Set `userConfirmedInConversation=true` only from a verified actual conversation confirmation; the selector never generates this field. Reconcile the original action/idempotency receipt before commit. Synthetic boundary tests are in `scripts/test_recovery_mode_selector.py`.

`deps/Spherewright` 是固定只读依赖，通用代码在独立产品仓修改。源码、准确 CI、Lab 选定源码、实装和每份实机证据分别记录；本规则或文档提交本身不改变安装。最终两份包及其完整哈希在候选源码收敛后生成，并以最终同批工件完成要求的实机验收。保存、票据、私有身份、原始请求和完整备份留在受保护的忽略目录，公开记录仅保留脱敏结论。

### 工业扩产顺序 / Industrial expansion priority

2026-12-02 所有者要求以整个版本的实际完成时间调整顺序。按当前原生余量、实际产量和有效交付速度识别限制，优先补齐持续供电、产线与自动物流。利用相同产线同时服务科研、火箭和太阳帆所需的共用中间品，让各处原生设备在允许的运行阶段持续加工与发运。自动化优先使用现有设施和接口，随后按实测速率扩建真正限制交付的环节。将最终候选版的 150 对象实测放到实际需要扩产的产线，并把已有 150 对象模块投入常规生产。现行目标、权限和验收口径沿用。/ Sequence work by actual time to completion. Use measured factory output and effective deliveries to size the next supply, logistics and power expansion. Keep independent native work running where feasible. Commission the existing module and use the final 150-object run to add needed production capacity.

2026-12-03 所有者明确要求比较旧线修补与标准模块扩建的总成本，优先复制已实证的生产模块。沿用 Foundry 的配方与供电预算、Governor 的实测对照、蓝图施工和原生生产诊断。将选址、批量施工、原动作核销和独立采样交给本地执行器，按墙钟科研、净产出及实际交付排序后续工作。物料从当次 Native 方案和现场库存核算，保留累计实耗和恢复储备。见[产能与交付计划](industrial-critical-path.md)。 / Compare time to usable output for repairing old lines and replicating factory modules. Reuse Foundry, Governor, native diagnostics and durable construction. Let the local executor run repetitive inspection, construction and observation, and rank expansion by wall-clock research, net output and physical delivery. Use the current Native cost and actual inventory, keeping cumulative consumption and recovery reserves. See the [production and delivery plan](industrial-critical-path.md).

## 两档基线 / Two-save baseline

| 档案 | 当前事实 | 验收目标 |
| --- | --- | --- |
| 新和平自有档 | 尚未创建；须使用拟晋升 1.0 的最终工件。与成熟档是独立世界。 | 正常制造首颗电磁矩阵，保存、读档并验证进度；新档验收到此结束。 |
| Caph 成熟自有档 | 见[基线与验收清单](baselines-and-acceptance.md)。初始 LastExit 较主档新，且两者的原生世界创建字段一致。当前主档和 LastExit 及保护集以活动交接页为准。 | 在同一球层完成全包围球壳，并在同一档完成科技、产物、150 对象蓝图和第二档可靠性验收。 |

每次加载前重新核对当前主档、LastExit、身份、进度、完整备份和原动作状态；若任一结果比本记录更新，以实际最新受保护进度为准。不得仅凭相同 tick 判定世界身份，也不得把读取或备份视作游戏内冷恢复证明。

## 验收与证据 / Acceptance and evidence

逐项按[验收清单](baselines-and-acceptance.md)留存候选工件身份、来源、精确保存身份、时间、方法、原始回执和脱敏结果。此前同档已有实证可复用，但必须明确其源码、范围、保存身份和局限，不能把离线试验当作实机验收。新的科技和产物清单以支持版本的原生目录为基准，逐 ID 记录等级或实际用途与证据；仅排除黑雾相关项并逐项给理由，有普通来源和和平用途的通用物品保留。

整球验收同时证明几何连续闭合、两个极区覆盖和每个结构点及壳面单元的实际交付。截断读取不等于完整：必须绑定同一拓扑，分段覆盖、去重，并验证对象总数及连接。冷恢复后重核拓扑和交付数；射线接收站结果须声明接收条件、采样区间与间隔并逐样本证明非零。

玩家蓝图默认整图作为一个批次，玩家可指定小批量、暂停或取消后续工作。150 对象实机蓝图须含生产设备、传送带和分拣器；记录选址帧耗、中途普通保存与冷恢复、原记录续建、逐件扣料、无重复及连接，并接通图外电源、输入和输出，观察成品抵达输出端。仅提高对象上限或离线构造状态机不能关闭该门。

候选版须完成第二档的安装、升级、保存、恢复、多次正常退出、一次可控异常退出、长期离线恢复、多日运行及性能回归；实际耗时和事件均记录，不以模拟时间代替墙钟。冻结 MCP、协议、错误码、握手、兼容及迁移规则，以自动检查证明最后合格 0.7.x 与拟晋升 1.0.0 的公共接口差异为零。最终双包需验证自包含安装、升级、卸载、失败回滚和组件部分替换，核对中英文文档、诊断、版本清单和 SHA-256；已知 P0/P1 清零后方可交审。

## 首批缺口 / Initial capability audit

截至产品 `2480c94a`，原生蓝图解析限制为 64 对象，站点和单次施工限制为 32，对应读取、选址、规划、进度、恢复和默认批量均须贯通检查。现有蓝图执行器已有依赖顺序、逐件扣料和持久记录等可复用机制；是否足以支持 150 对象要在源码和真实游戏逐层验证。

射线接收站已有状态观察，包括电力和光子模式信息，但截至该源码公开配置模式没有接收站模式写入。对当前原生程序集的只读研究发现，原生切回发电时会清空光子缓存并将整数部分尝试交还玩家；切到光子模式还要求原生产物已解锁。实现须证明真实原生路径、缓存和背包守恒、科技、绑定及回读，不能直接改写游戏缓冲或假设切换无副作用。整条光子链仍待实机证明。

初始戴森观察只能按整层选择，存在单次读取截断风险。初始逐 ID 原生目录、存档科技与物品使用证据也需建立。

当前开发源码已提供同拓扑的戴森层分页、射线接收站原生模式配置、玩家蓝图分页和存档容量检查。315 个科技状态已在成熟档冷读，物品证据逐 ID 维护。实际整球、光子链、所有科技与物品、最终包下的蓝图及可靠性均按验收清单核对。/ Development sources expose snapshot-bound Dyson pages, Native ray-receiver mode configuration, player blueprint pages and save-specific capacity checks. The mature cold read covers all 315 technology states, and item evidence is tracked per ID. Use the acceptance checklist for the full sphere, photon chain, all technologies and items, final-package blueprint and reliability gates.
