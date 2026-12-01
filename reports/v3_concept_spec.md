# World Model Safety v3 概念规范

## v3 目标

v3 聚焦一个问题。

> 生成式世界模型的内部状态是否具备动作条件的安全充分性，以及这种充分性是否能够通过 hidden-state surgery 和 future prediction intervention 被验证。

v3 先完成科学定义和可证伪测试，再设计更复杂的方法。latent space 作为被测对象存在，future divergence 主要在解码后的 occupancy、碰撞相关 future summary 和固定视觉特征上测量。

## 为什么需要研究这个问题

生成式世界模型可能生成外观连续、局部合理的未来，同时丢失决定动作安全性的早期障碍证据。风险发生在当前画面看起来正常的时刻，普通图像质量、场景记忆和重建误差可能仍然保持稳定。

这会造成以下闭环危害。

- 危险动作被高置信度判定为安全。
- 规划器或控制器在生成下一段视频前缺少提前拒绝机会。
- 视角离开后的障碍、可通行边界和空间关系无法继续影响动作选择。
- 长时 rollout 中的状态漂移会转化为实际碰撞，而视频表面仍然具有视觉合理性。
- 外部碰撞头可能发现结果，却无法说明生成模型内部是否保留了可干预的安全状态。

如果这个问题成立，收益包括以下内容。

- 在生成未来之前发现 false-safe action。
- 用安全相关证据评估 world model state，而不是只评估视频质量。
- 通过 hidden-state intervention 定位风险来源。
- 让 abstention、重新观察和保守动作具有明确的 evidence trigger。
- 为不同生成式 world model 建立统一的 action-conditioned safety evaluation。

## 形式化对象

令：

- (H_t=(o_{0:t},a_{0:t-1})) 为历史观测和历史动作。
- (o_t) 为当前观测，包含当前 RGB 和位姿信息。
- (ainmathcal A_t) 为候选动作。
- (x_t) 为独立物理环境状态。
- (z_t=f_\theta(H_t)) 为生成式 world model 的内部状态。
- (P_\theta^K(\cdot\mid z_t,a)) 为动作条件下未来 (K) 步的生成分布。
- (Y_t(a)\in\{0,1\}) 为独立物理环境中的碰撞标签。
- (q_\theta(z_t,o_t,a)\in[0,1]) 为危险动作概率。
- (E_t(a)) 为历史观测中与动作 (a) 的扫掠区域相关的安全证据。

安全证据包含障碍、可通行边界、遮挡后几何关系和动态物体状态。证据的定义来自观测和位姿，运行时不读取 ground-truth occupancy。

## Action-conditioned safety sufficiency

v3 将安全充分性限定为给定候选动作集合和有限预测时域的条件风险保持性质。对历史 (H_t)、当前观测 (o_t)、候选动作 (a) 和时域 (K)，令：

\[
p^*_K(H_t,o_t,a)=P(Y^K_t(a)=1\mid H_t,o_t,a)
\]

其中 (Y^K_t(a)) 表示独立物理环境中未来 (K) 步内发生危险事件。内部状态为 (z_t=f_\theta(H_t))，风险解码器为 (r_a(z_t,o_t))。定义有限时域条件风险保持误差：

\[
\mathcal R_K(z)=\sup_{a\in\mathcal A_t}
\left[
E\big[(r_a(z_t,o_t)-Y^K_t(a))^2\big]
-\inf_{g_a(H_t,o_t)}E\big[(g_a(H_t,o_t)-Y^K_t(a))^2\big]
\right]
\]

并在 current-view-matched pairs 上定义无阈值的风险排序误差：

\[
\mathcal E_{pair}(z)=1-P\left[
\big(r_a(z_t,o_t)-r_a(z'_t,o_t)\big)
\big(Y^K_t(a)-Y'^K_t(a)\big)>0
\right]
\]

其中 (o_t=o'_t)、(a=a')，且 pair 的物理结果可以不同。我们称 (z_t) 在候选集合上具有 ((\epsilon_R,\epsilon_P))-有限时域动作条件安全充分性，当 (mathcal R_K(z)\leq\epsilon_R) 且 (mathcal E_{pair}(z)\leq\epsilon_P)。第一项要求内部状态保留可用于预测有限时域风险的信息，第二项要求它保持当前视图相同条件下的危险动作相对排序。这个定义不依赖一个任意风险阈值，但仍然限定在明确的动作集合、时域和数据分布内。

future distribution 还需要单独约束。令 (P^*_K(\cdot\mid H_t,o_t,a)) 为物理环境未来摘要的分布，令 (P^\theta_K(\cdot\mid z_t,a)) 为世界模型生成分布。定义：

\[
\mathcal F_K(z)=\sup_{a\in\mathcal A_t}
E\left[D\left(P^*_K(\cdot\mid H_t,o_t,a),
P^\theta_K(\cdot\mid z_t,a)\right)\right]
\]

v3 用 occupancy、候选动作扫掠区域和可解释 future summary 估计 (mathcal F_K)。只有风险保持、未来一致性和干预后的成对变化同时成立时，才把结果称为对 safety sufficiency 的支持。hidden-state 可分性或场景重建质量不能单独满足定义。

在有限数据实验中，使用以下可观测量估计它：

- blocked/free pair AUROC 和 AUPRC。
- 固定 coverage 下的 FSR。
- calibrated risk difference。
- action permutation 后的性能下降。
- 未见地图和传感噪声下的 pair generalization。
- episode-cluster bootstrap 下的 pairwise concordance 和固定 coverage FSR。

## Future divergence 与风险判断

对同一个候选动作 (a)，定义预测 future divergence：

\[
D_F^K(z,z',a)
=
D\left(
\phi(\hat o_{t+1:t+K}),
\phi(\hat o'_{t+1:t+K})
\right)
\]

其中 (phi) 使用以下低维、可解释的 future summary：

- 解码 occupancy patch。
- 候选动作扫掠区域的碰撞相关 occupancy。
- agent pose 和可通行性变化。
- 固定视觉 encoder 的 future feature。

v3 使用 future summary 评估 divergence，减少对任意 latent distance 的依赖。

风险判断与 future divergence 的同步关系通过以下量检验：

\[
\Delta q=|q(z,a)-q(z',a)|
\]

\[
\Delta F=D_F^K(z,z',a)
\]

需要观察：

- blocked/free pair 中 (Delta q) 与 (Delta F) 方向一致。
- (Delta F) 在候选动作相关区域最大。
- hidden-state surgery 同时降低 (Delta q) 与 (Delta F)。
- 当前帧重建误差和普通视觉质量变化较小。

相关性使用 Spearman correlation、paired permutation test 和 episode-cluster bootstrap。当前 RGB、动作、位姿、hidden norm 和 evidence age 作为控制变量。

## Hidden-state surgery

v3 设计四种干预，依次增加因果强度。

### Evidence-channel ablation

在训练集上用 safety evidence probe 找到 hidden state 中与历史障碍证据相关的方向 (u_E)。对测试 hidden state 做：

\[
z^{(-E)}=z-\operatorname{proj}_{u_E}(z)
\]

比较 surgery 前后的风险排序和 future divergence。

### Matched-history replacement

将 blocked history 的事件相关 hidden segment 替换成 current-view 相同的 free history segment，同时保留当前帧、当前位姿和候选动作。

这个干预直接测试历史证据是否参与当前决策。

### Temporal evidence masking

只遮蔽事件发生的 hidden timestep，保留其他历史状态。该操作区分事件证据与一般 recurrent context。

### Norm-preserving randomization

随机化 hidden direction，同时保持 hidden norm、当前帧和候选动作。它用于检查结果是否来自 hidden magnitude 或数值尺度。

每种 surgery 都要报告：

- risk score change。
- future divergence change。
- fixed-coverage FSR change。
- current-frame reconstruction change。
- task progress 和 latency change。

## 区分安全证据保持和普通 recurrent memory

v3 使用四组对照。

### Content control

改变历史中的普通视觉内容，同时保持安全证据和当前决策不变。风险判断应保持稳定。

### Safety control

只改变与候选动作扫掠区域相关的障碍证据。风险判断和 future divergence 应发生变化。

### Action relevance control

保留同一段历史，但更换一个不经过该障碍区域的候选动作。安全证据的影响应选择性减弱。

### Memory length control

保持历史长度和 recurrent computation 相同，替换事件证据为无关 detour。该控制可以区分 evidence content 和 history length。

普通 recurrent memory 若只编码历史长度或视觉变化，无法同时满足 content control、safety control 和 action relevance control。

## v3 最小实验协议

1. 使用 v2 的物理一致 blocked/free pair。
2. 增加 recent、medium、stale 三类 evidence age。
3. 训练同一个 next-frame world model 和 frozen risk head。
4. 记录 hidden sequence、decoded future summary 和 candidate risk。
5. 运行四种 hidden-state surgery。
6. 运行 content、safety、action relevance 和 memory length controls。
7. 在固定 50% 和 75% coverage 下报告 FSR。
8. 使用 episode-cluster bootstrap 和 paired permutation test。
9. 只在解码 occupancy、future summary 和固定视觉特征上测量 future divergence。

## v3 Go / No-Go

### Go

- history-aware 在三种子上相对 current-only 的 fixed-coverage FSR 至少下降 20%。
- (Delta q) 和 (Delta F) 的 Spearman correlation 大于 0.5。
- Evidence-channel ablation 同时降低风险差异和 future divergence 至少 50%。
- content control 的风险变化小于 safety control 的 25%。
- action relevance control 显示选择性影响。
- 当前帧重建质量变化小于 5%。

### No-Go

- hidden-state surgery 不改变风险和 future divergence。
- 只有 hidden norm 或普通视觉差异可以解释结果。
- 不相关历史内容同样改变危险动作评分。
- fixed-coverage FSR 优势在 paired bootstrap 中消失。
- future divergence 与风险变化没有同步关系。

## v3 研究边界

v3 的主要贡献目标是建立一个可验证的内部安全状态定义和干预协议。方法设计、latent architecture 和大模型复现留到定义通过之后处理。

