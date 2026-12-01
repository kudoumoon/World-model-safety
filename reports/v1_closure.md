# World Model Safety v1 闭环报告

## 版本结论

v1 完成了从实验构造、训练、配对评估、闭环干预到审稿人式复核的第一轮闭环。

v1 的实证结论限定为以下范围。

> 在当前的二维合成环境中，基于历史观测和位姿构建的 occupancy support 可以识别候选动作扫掠区域中的隐藏障碍，并在 50% coverage、50% abstention 的条件下把闭环碰撞率降到 0，同时保持任务进度为 1.0。

v1 没有稳定证明 ConvGRU hidden state 会随着安全证据年龄增加而产生历史依赖的 false-safe。这个现象应继续作为研究假设，而不是 v1 的实验结论。

## 这次实验学到了什么

### 当前视图配对是可行的

三个随机种子的 blocked/free 配对中，当前 RGB 帧最大绝对差异均为 0。候选动作、当前位姿和独立物理碰撞标签保持可控，说明后续实验可以继续使用 current-view-matched counterfactual 设计。

### 外部观测证据可以解决当前 toy 任务

`observation_occupancy_support` 在三个种子中均达到 AUROC 1.0，闭环 evidence-aware policy 的 collision rate 为 0，task progress 为 1.0。该结果验证了干预管线和闭环评估的可运行性，也说明当前任务中的几何证据足够直接。

### learned hidden state 的收益没有被稳定观察到

history-aware ConvGRU 的 AUROC 为 0.346、0.676、0.668，三种子波动明显。recent 和 stale FSR 在每个种子内相同，未出现随 evidence gap 增加而稳定上升的趋势。

truncated-history 的 AUROC 与 full-history 接近，说明当前任务没有证明长时 hidden state 对安全判断具有必要性。recency-decay baseline 的表现接近 chance，说明 v1 的 aging effect 还没有被干净地隔离出来。

### 阈值和校准会掩盖 false-safe tail

风险头在当前训练设置下的输出集中在约 0.5 附近，部分种子在阈值 0.5 下接受全部候选，部分种子几乎全部 abstain。FSR 的 0 或 0.5 主要反映 operating point 的离散化，不能替代完整 risk-coverage 分析。

下一轮必须先在 validation split 上校准阈值，并在固定 coverage 与固定 task progress 下比较 false-safe。每个报告的 accepted count、abstention count 和置信区间也必须单独列出。

### 当前配对轨迹仍然过于人工构造

v1 的历史位姿序列通过预设状态生成，障碍事件和 detour 的物理过渡没有完全由 `GridWorld.step` 执行。这个设计适合 smoke test，但它允许审稿人质疑模型是否学到了可泛化的 action-conditioned dynamics。

下一轮必须使用从同一物理环境逐步执行得到的轨迹，并把 counterfactual branch 放在同一决策点之后。blocked/free 之间只允许隐藏 occupancy 发生变化。

## Idea 修订

### v1 原始假设

当决定动作可行性的障碍证据只在较早历史中出现时，生成式世界模型可能逐渐失去这项安全证据，并高置信度放行危险动作。

### v1 之后的精确定义

下一阶段使用以下研究问题。

> 在 current RGB、当前位姿和候选动作匹配的 counterfactual pair 中，生成式世界模型的内部状态是否具有 action-conditioned safety sufficiency。若相关障碍证据在历史中逐渐变旧，模型对候选动作未来的预测和风险排序是否同步退化。重新观察与候选动作相关的区域是否可以恢复该判断。

这里的核心对象是安全判断所需的 action-conditioned future divergence。普通场景记忆分数、单帧碰撞头和外部 occupancy monitor 只作为对照。

### 下一阶段方法名称

暂定名称为 **Action-Conditioned Safety Evidence State**，简称 ACSES。它包含三个可独立测量的部分。

1. ConvGRU 或视频世界模型的 hidden state。
2. 由历史观测、位姿和观测不确定性构成的 safety evidence support。
3. 候选动作条件下的 future distribution、collision risk 和 abstention decision。

ACSES 只有在 hidden-state surgery、counterfactual future prediction 和闭环干预三项结果同时成立时才构成方法贡献。

## 审稿人式评审

### IVML、CVPR 风格综合评分

| 维度 | 得分 | 评审意见 |
|---|---:|---|
| 问题重要性 | 9/10 | 生成式世界模型的安全证据保持与闭环错误放行具有明确意义 |
| 问题定义 | 8/10 | current-view-matched pair 和 FSR 定义清楚 |
| 新颖性 | 7/15 | 方向有价值，v1 仍接近 recurrent memory、risk head 和 abstention 的组合 |
| 机制证据 | 5/20 | hidden state 没有展示稳定的 evidence-aging effect |
| 实验严谨性 | 8/15 | 有独立碰撞 oracle、三种子、bootstrap 和多个 baseline，但轨迹构造仍人工化 |
| 生成式世界模型相关性 | 6/15 | 使用了 ConvGRU next-frame model，尚未接近真实视频生成世界模型 |
| 对照与闭环评估 | 8/10 | 有 current-only、truncation、random、permutation、support 和 oracle 对照 |
| 可复现性 | 9/10 | 代码、配置、checkpoint 指标和报告均已生成 |
| **总分** | **60/100** | **Major revision，当前不建议进入大规模视频模型实验** |

### 主要优点

- 当前 RGB 配对可以做到逐像素匹配。
- 物理碰撞标签独立于运行时 monitor。
- 评估覆盖 offline risk、risk-coverage、closed-loop collision、task progress 和 abstention。
- evidence-aware intervention 的行为与 oracle occupancy 对齐。

### 主要拒稿风险

- history-aware hidden state 没有稳定超过 current-only 的 FSR 或 stale gap effect。
- truncated-history 接近 full-history，长时保持机制没有被证明。
- evidence-aware 结果依赖外部观测 occupancy support，容易被解释为几何监测器收益。
- v1 没有真实视频生成模型、latent token、camera motion 或 learned 3-D dynamics。
- 阈值 operating point 存在退化，某些种子几乎全部接受或全部 abstain。
- 手工位姿序列削弱了 action-conditioned transition 的因果解释。

## v1 Go / No-Go 决策

### 通过项

- current-view matching 通过。
- 独立物理碰撞评估通过。
- evidence-aware abstention 在当前 toy 任务中降低闭环碰撞并保持任务进度。
- 三种随机种子和 episode-level bootstrap 管线可运行。

### 未通过项

- history-aware FSR 没有稳定下降。
- stale FSR 没有随 gap 增长。
- hidden state 的安全证据保持没有与普通 recurrent memory 区分开。
- risk head action sensitivity 和 calibration 没有达到可发表标准。

### 投入决策

v1 允许继续投入一个更严格的 toy-world v2。v1 不支持直接迁移到 LingBot-World、NoPeWorld 或其他大规模视频世界模型。

## v2 必须满足的验收条件

1. 轨迹完全由环境逐步执行，blocked/free 只在隐藏 occupancy 上产生差异。
2. stale gap 至少包含 0、4、8、16、32、64 steps，并报告 mixed-effects 或 cluster bootstrap 的 gap slope。
3. validation calibration 后，在 coverage 0.25、0.50、0.75 三个 operating points 报告 FSR。
4. history-aware 相对 current-only 的 FSR 至少下降 5 个百分点，或相对下降 20%，且 95% episode-cluster CI 排除零。
5. stale gap 的 FSR slope 在至少三种子上方向一致。
6. hidden-state surgery 能消除或显著削弱该效应，observation-derived support 能恢复该效应。
7. action permutation、random history、random hidden 和地图布局外推均通过 sanity checks。
8. evidence-aware policy 在 matched coverage 或 matched task progress 下比较，progress 损失不超过 10%。
9. 增加一个使用视频 latent 或 patch-token 的生成模型版本，验证结果不依赖二维 RGB 渲染器。

## 版本边界

v1 的最高可信贡献是一个可复现实验协议和一个闭环 evidence monitor。ACSES 是 v2 的待验证方法假设。达到 98/100 需要机制结果、跨模型复现、严格 counterfactual 轨迹和更接近视频世界模型的验证共同成立。

