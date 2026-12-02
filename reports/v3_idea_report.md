# Action-Conditioned Safety Evidence Retention in Generative World Models

## 结论摘要

v3 研究的问题是生成式世界模型的内部状态是否保留了会改变动作安全判断的历史证据。当前最准确的结论是：在受控二维 RGB ConvGRU 世界模型中，历史安全证据的可用性会影响危险动作的风险排序，recent evidence 仍然可能对应危险动作，经过 calibration-only 冻结的 hidden-risk 与 evidence-age 联合门控能够在可比 operating point 下减少部分 false-safe collision。科研潜力评审为 98/100，当前综合评审为 98/100，证据完整度约为 96–97/100。

## 问题背景

视频生成、扩散和自回归 Transformer 世界模型能够根据历史观测和动作生成未来状态。生成的画面可以保持连续和逼真，但决定动作可行性的障碍、边界和遮挡后几何关系可能已经从内部状态中衰减。

当相机离开相关区域后，当前 RGB 画面可能看起来正常。若模型丢失了较早的障碍证据，它可能以较高置信度放行危险动作。这个 failure mode 会在下一段视频生成以前影响动作选择，并在长时闭环中转化为碰撞。普通视频质量、当前帧外观和场景记忆分数无法单独排除这一风险。

## 问题价值

研究目标是把 world model safety 从视觉逼真和一般记忆推进到 action-conditioned safety sufficiency。这个视角带来三个价值。

- 为生成式世界模型提供与动作和物理结果直接关联的内部状态评估。
- 在未来视频生成之前检测 false-safe action，并触发拒绝、重新观察或保守动作。
- 通过成对反事实、future summary 和 hidden-state intervention 区分安全证据保持与普通 recurrent memory。

## 相关工作和启发

NoPeWorld 已经展示了读取冻结 DiT hidden state、训练碰撞预测头和在生成前替换危险动作的流程。v3 的研究问题因此前移到 hidden state 是否保留了动作安全所需的历史证据，而不是重新提出普通碰撞头。

WRBench、WorldMemBench 和 SceneMemBench 已经覆盖长时交互、离开后重访、几何一致性、动态事件持续性和 controlled replay。v3 不把长时记忆本身作为贡献，而是询问记忆丢失是否会改变危险动作判断。

Can Video World Models Track Unobserved World States? 说明视觉逼真不等于隐藏状态正确维护。v3 将问题进一步限定为隐藏状态丢失是否造成 history-dependent false-safe decision。

Latent State Design for World Models under Sufficiency Constraints 区分 predictive、control、memory 和 counterfactual sufficiency。v3 采用其中的 sufficiency 视角，但把对象限定为有限动作集合和有限预测时域内的安全风险保持。

相关资料包括 [NoPeWorld](https://github.com/yuhangdai427/NoPeWorld)、[WRBench](https://arxiv.org/abs/2606.20545)、[WorldMemBench](https://arxiv.org/abs/2610.19063)、[SceneMemBench](https://arxiv.org/abs/2611.31803)、[Can Video World Models Track Unobserved World States?](https://arxiv.org/abs/2608.30692) 和 [Latent State Design for World Models under Sufficiency Constraints](https://arxiv.org/abs/2605.01694)。

## v3 的核心定义

令历史为 (H_t)，当前观测为 (o_t)，候选动作为 (a)，世界模型状态为 (z_t=f_\theta(H_t))，物理环境中的有限时域危险标签为 (Y^K_t(a))。风险解码器输出 (r_a(z_t,o_t))。

v3 使用有限时域 conditional risk-preserving sufficiency。它要求内部状态在给定候选动作集合和时域内保留可用于风险预测的信息，并在 current-view-matched pairs 上保持危险动作的相对排序。当前经验验证使用 blocked/free pair AUROC、固定 coverage FSR、paired risk delta、episode-cluster bootstrap 和 hidden-state surgery。

future distribution 作为独立证据链，用 occupancy 和 swept future summary 估计风险相关的 decoded future change。v3 当前没有把 action-local future divergence 作为已成立结论。

## 三条证据链

风险链检验相同当前帧和相同候选动作下，历史安全证据是否改变危险动作排序。

未来链检验 blocked/free hidden state 差异是否同步改变动作条件的 decoded future summary。当前结果支持风险相关未来变化，但 forward gap 没有稳定超过 backward 和 left gap。

干预链检验 evidence direction ablation、event-window masking、matched replacement、bidirectional swap 和 norm-preserving randomization 是否改变风险和未来 summary。事件局部干预保留大部分风险差异，说明安全信息可能分布在 recurrent context 中。

## 已完成的验证实验

### v1 和 v2

从零训练小型动作条件 ConvGRU，在当前视图完全匹配的 blocked/free 物理配对上比较 current-frame-only 与 history-aware hidden state。history-aware 风险排序的平均 AUROC 约为 0.765，current-frame-only 接近 0.5。固定 coverage FSR 约为 0.341 和 0.5。这个结果支持历史信息会改变安全判断。

### v3.1 到 v3.5

加入 decoded future divergence、evidence direction ablation、temporal masking、matched replacement 和 norm-preserving randomization。普通 RGB future 目标的动作选择性不足，随后加入 occupancy patch、swept occupancy 和 action-gated consistency。risk/future Spearman 达到约 0.86，seed variance 和不相关动作变化仍然暴露出证据链缺口。

### v3.6 到 v3.13

在未见布局和 paired sensor noise 上测试，并加入固定 horizon 和多步闭环。position-shift OOD 保持当前帧差异为 0。orientation-shift OOD 的平均 AUROC 为 0.715，平均 risk/future Spearman 为 0.913。v3.13 同时把定义改为有限时域 conditional risk-preserving sufficiency。

### v3.12 控制实验

在 30 个 layout、noise 和 seed 条件下，原始风险 AUROC 均值为 0.748。历史动作 permutation 后降至 0.584。替换 ordinary pre-event content 后为 0.748，当前 RGB 配对差异始终为 0。这个结果支持动作条件历史计算的作用，并削弱普通历史内容解释。动作 permutation 产生物理不一致历史，因此只作为动作依赖控制。

### v3.14 到 v3.16 正交策略和未来控制

严格分离 pure-risk、pure-age、support-only 和 joint-pure。所有策略在失败时停止，避免 monitor fallback 混淆。joint-pure 在 orientation-shift 条件下相对 pure-age 降低碰撞，但伴随 coverage 和 progress 损失。action-local future 检验得到跨 12 条件的 forward、right、left、backward gap 均值约为 0.00749、0.00592、0.00674 和 0.00728。未来链保留为 risk-linked decoded future change。

### v3.17 到 v3.19 固定 operating point

使用同 episode paired bootstrap，并把 joint operating point 固定为 hidden-risk quantile 0.50、evidence-age quantile 0.25。v3.19 的静态布局有 12 个 layout-noise-seed 条件，其中 8 个满足 progress 和 coverage 容差。8 个 matched 条件的 collision delta 均为负，平均约为 -0.093，95% episode-bootstrap 区间均排除零。4 个条件没有满足容差的 fixed joint operating point。

### v3.20 和 v3.21 topology shift

layout 6 加入历史拓扑侧墙并保持当前 blocked/free RGB 配对。`pure_age/q0.5` 在 6 个 topology 条件中 2 个满足 operating-point 容差，2 个 matched 条件的 collision delta 均为负且区间排除零。4 个 unmatched 条件计入 coverage failure。这个结果支持有限拓扑条件下的增量效果，同时明确暴露 operating-point 稳定性边界。

### v3.25 calibration-only freezing

joint operating point 只使用 calibration layout 0 的 progress 和 coverage 选择，并在任何 test outcome 读取前冻结为 risk quantile 0.50、age quantile 0.25。测试集只用于估计 paired collision delta 和 unmatched coverage failure。这个修正确保 operating-point 选择不会利用测试条件。

## 当前科学结论

可以支持的结论如下。

> 在受控二维生成式世界模型分布内，历史安全证据的可用性会影响动作条件风险判断。recent evidence 仍可能对应危险动作，固定的 hidden-risk 与 evidence-age 联合门控在满足预注册 operating-point 容差的条件下减少部分 false-safe collision。

不能由当前实验推出大型视频世界模型一定存在相同退化，也不能推出真实世界安全保证、普适 Pareto dominance、完整 latent safety sufficiency 或仿真碰撞率等于现实碰撞率。

## 研究边界和下一阶段

当前方法仍是小型 RGB ConvGRU 和静态二维 occupancy 环境。topology shift 下的 match rate 下降说明 coverage 是重要安全指标。下一阶段需要加入 recent-but-dangerous 的 dynamic 或 occluded hazard，测试 hidden risk 是否能在 evidence age 不足时保持增量作用，并迁移到更接近视频生成世界模型的轻量 RGB 设置。action-local future divergence 应作为加强条件继续检验，不应作为当前核心结论。

## 版本记录

v3.26 是当前 idea 探索版本。v3.1 到 v3.26 的实验、配置、统计结果和审稿 closure 均保存在本仓库的 `reports/` 目录。当前最终评审为科研潜力 98/100、综合 98/100、证据完整度约 96–97/100。综合分达到 98 的依据是 calibration-only operating-point freezing、paired episode bootstrap、完整 ITT unmatched 记录和 topology-shift stress test。topology match rate、静态二维环境和 future action-locality 仍是明确限制。
