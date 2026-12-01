# 整球几何与交付核对 / Whole-sphere geometry and delivery

该核对器分开报告实机拓扑、几何闭合与交付。原有球层已用四个同快照分页核对，0.7 的首枚新增火箭交付一个结构点。两个结果都只覆盖 Caph 的现有局部，整球闭合和完全交付仍待完成。 [首轮延伸与分页证据](caph-first-extension-2026-12-02.md)

产品 `f88978fd` 起支持对同一原生捕获分页读取球层。保留每一页的原 MCP 回执，再将其中的 `layerPage` 对象交给 [离线核对器](scripts/verify_sphere_geometry.py)：

```powershell
python scenarios/v0.7-release-candidate/scripts/verify_sphere_geometry.py <page-0.json> <page-1.json> <other-pages.json>
```

占位符替换为实际回执文件；也可传入包含 `layerPage` 的完整响应。核对器要求页码齐全、同一快照身份／tick／设计哈希，按对象 ID 去重并拒绝相互冲突的重复项。它分别报告几何闭合与实际交付：后者逐节点、框架和壳面对比实际点数与原生最大点数，不以已排队火箭或规划图替代实物。

当前证明范围刻意较窄：边必须是非 Euler 的短球面弧，每个壳面必须是严格凸的单半球多边形。核对网格连通性、边界匹配、每边恰有两个方向相反的邻面、各顶点邻接环、球面 Euler 特征、框架相交／重叠、球面总面积为 4π，以及南北极覆盖。无法识别的曲线、非凸面、截断、混合快照、几何歧义或缺页会拒绝，不假称无缺口。一次捕获和离线计算也不能替代冷启动后的第二次同样核对与接收功率采样。

八组离线测试涵盖闭合球、386 对象的四页细分球、缺面、部分交付、混合捕获、重复对象、曲线框架和退化面；它们验证算法处理合成输入，不证明游戏内已建或已交付。工具不能独立验证 JSON 的来源，原 MCP 回执、游戏版本与存档身份必须另行保留。

## 同层整球候选网格 / Candidate mesh on the same layer

[离线规划器](scripts/plan_whole_sphere.py)以明确指定的历史三节点／三框架／一壳原生读取为输入，保留原三角面，生成使用负数临时引用的新节点和面。对 Caph 的历史 tick **136893079** 切面，候选为 **67 节点、149 框架、84 壳面**，其中原三节点、三框架与一壳继续保留。以合成数据输入几何核对器，得到闭合、两极覆盖和 **4π** 球面面积，交付为 false。离线检查的最大边弦长 **0.5176381**、最大面中心弦长平方 **0.138446**、最小节点间弦长平方 **0.010937**，并筛查节点到非关联框架的最小间距；这些只是源码阈值下的候选筛查。

极区节点需要应力纬度解锁至 **90°**。实际执行前必须重新读取同一层，逐批走原生设计预览与单动作新鲜准备，核算每根框架的原生火箭需求和每个壳面的原生单元需求，核对已有壳不被覆盖。离线网格、合成页、估算阈值均不是 Native 准许、施工、资源成本、全交付或冷恢复证据；当前仍只有原有局部三角壳。

## English

This is an acceptance helper, not evidence that the sphere exists. It checks retained pages from one Native capture, deduplicates matching object IDs, and separately reports geometric closure and actual delivery. Its proof is limited to short non-Euler geodesic frames and strictly convex hemispherical faces. It rejects incomplete, ambiguous or unsupported inputs. Eight offline tests use synthetic meshes, including a 386-object sphere split across four pages; real game evidence, a second check after a cold load, and sustained receiver power remain outstanding.

## Candidate mesh on the existing layer

The [offline planner](scripts/plan_whole_sphere.py) preserves the original small triangle and proposes **67 nodes, 149 frames and 84 shells** from the historical Caph cut. Synthetic geometry checks cover both poles and 4π steradians with delivery explicitly false. This is a plan only: fresh Native design and per-step previews, 90-degree stress capability, actual rocket/cell costs, construction, delivery and cold-reload evidence remain required.
