# CS527 MP Final Presentation Outline (English first, then Chinese)

## 0) Speaker Assignment (1 person = 1 section)
- Member A — **Milestone 1** (recommended for you)
- Member B — Milestone 2
- Member C — Milestone 3
- Member D — Milestone 4 + Conclusion

**Why I still recommend M1 for you**
- It has a strong “hypothesis → contradiction → refined conclusion” story, which shows reflection quality.
- You can clearly demonstrate scientific thinking: we tested “entity-rich helps,” then corrected the claim with data.

### 中文翻译（分工建议）
- 成员A — **里程碑1**（推荐你讲）
- 成员B — 里程碑2
- 成员C — 里程碑3
- 成员D — 里程碑4 + 结论

**为什么仍推荐你讲M1**
- 这一部分有“假设→被数据反证→修正结论”的完整反思链条。
- 能体现你们不是复述结果，而是在做研究式判断。

---

## Slide 1 — Cover
- CS527 Team Presentation: Milestone Findings & Reflection
- Team members + date (April 30, 2026, before class)

### 中文翻译（封面）
- CS527 团队汇报：里程碑发现与反思
- 组员 + 日期（2026年4月30日，上课前提交）

---

## Slide 2 — Milestone 1: Issue Understanding & Entity Quality (re-reviewed)
**Finding (revised, logically valid)**
- - Original MP1 insight still holds as a practical guideline: clearer issue descriptions help agents start better.
- **Supplementary refinement:** entity richness by count alone is not sufficient; success additionally depends on localization + validation execution quality.

**Evidence (directly aligned with finding)**
- From `issue_entities.json` + status labels in `inefficiency_patterns.json`:
  - gpt-5-mini: avg entity count = **13.5 (resolved)** vs **15.33 (unresolved)**
  - deepseek-v3: avg entity count = **15.0 (resolved, n=1)** vs **13.78 (unresolved)**
- Counterexamples to “more entities => easier resolution”:
  - unresolved but high-entity: `django__django-15973` (23 entities), `sphinx-doc__sphinx-8638` (21)
  - resolved with moderate entities: `django__django-16662` (8)
- Therefore, richness of issue text is useful context, but **not sufficient predictor** of success.

**Logic bridge**
- Entity-rich issue text provides useful starting context, which is consistent with the original MP1 observation.
- Our added analysis narrows the claim: issue clarity helps start, while execution quality determines finish.

**60-second script cue**
- “Our initial intuition was too strong. After checking resolved/unresolved splits, we found entity richness alone is not predictive; transformation from issue understanding to action is the key.”

### 中文翻译（里程碑1，重新审阅）
**发现（在原结论上的补充）**
- 原MP1结论依然成立：问题描述越清晰，通常越有利于任务启动。
- **补充修正：** 仅看“实体数量”仍不足以预测成功，结果还取决于定位与验证执行质量。

**证据（与发现直接对齐）**
- 基于 `issue_entities.json` 与 `inefficiency_patterns.json` 状态：
  - gpt-5-mini：平均实体数 **13.5（已解决）** vs **15.33（未解决）**
  - deepseek-v3：平均实体数 **15.0（已解决，n=1）** vs **13.78（未解决）**
- 对“实体越多越容易解决”的反例：
  - 未解决但实体很多：`django__django-15973`（23），`sphinx-doc__sphinx-8638`（21）
  - 已解决但实体中等：`django__django-16662`（8）
- 因此，issue文本信息丰富是有帮助的上下文，但**不是充分条件**。

**逻辑衔接**
- 实体丰富文本提供了更好的起点，这与原MP1观察一致。
- 新增分析进一步收敛结论：描述质量影响“起步”，执行质量决定“收尾”。

**60秒口播提示**
- “我们最初的直觉过强。对比成功/失败后发现，仅有实体丰富并不能预测成功，关键是能否把理解转化为有效动作。”

---

## Slide 3 — Milestone 2: Tool Use & Workflow Signals (re-reviewed)
**Finding**
- Hard trajectories are dominated by localization/search; verification transition is often weak.

**Evidence**
- `count_tool_use.json` totals:
  - deepseek-v3: view 524, create 50, str_replace 130
  - gpt-5-mini: view 1302, create 6, str_replace 1445, insert 31
- `locate_navigation.json`:
  - deepseek-v3: avg localization steps/case = 6.2 (max 12)
  - gpt-5-mini: avg localization steps/case = 14.7 (max 32)
- `locate_generated_tests.json` + `fail_to_pass.json`: tests/repro scripts appear, but not consistently across all tasks.

**Logic bridge**
- Heavy localization footprint + inconsistent test generation explains why many runs stall before robust validation.

### 中文翻译（里程碑2，重新审阅）
**发现**
- 困难轨迹常被定位/搜索主导，向验证阶段的过渡偏弱。

**证据**
- `count_tool_use.json` 总量：
  - deepseek-v3：view 524，create 50，str_replace 130
  - gpt-5-mini：view 1302，create 6，str_replace 1445，insert 31
- `locate_navigation.json`：
  - deepseek-v3：平均定位步数6.2（最大12）
  - gpt-5-mini：平均定位步数14.7（最大32）
- `locate_generated_tests.json` + `fail_to_pass.json`：测试/复现脚本存在，但跨任务不稳定。

**逻辑衔接**
- 高定位负载 + 测试生成不稳定，会导致很多轨迹停在“找到可能修复”而非“完成可靠验证”。

---

## Slide 4 — Milestone 3: Trajectory Graphs & Inefficiency Patterns (re-reviewed)
**Finding**
- Resolution is strongly associated with shorter trajectories and fewer loops.

**Evidence**
- README averages (resolved vs unresolved):
  - Node Count: 20.20 vs 28.67
  - Temporal Edges: 22.80 vs 37.60
  - Loop Count: 3.20 vs 13.13
  - Avg Loop Length: 3.90 vs 4.39
- Pattern summary:
  - abandonment: 0% (resolved) vs 20% (unresolved)
  - flip_flop appears in both (not purely negative).

**Logic bridge**
- The large loop-count gap directly supports “failed runs spend more time in repetitive low-yield cycles.”

### 中文翻译（里程碑3，重新审阅）
**发现**
- 成功解决与“更短轨迹、更少循环”显著相关。

**证据**
- README均值（已解决 vs 未解决）：
  - Node Count: 20.20 vs 28.67
  - Temporal Edges: 22.80 vs 37.60
  - Loop Count: 3.20 vs 13.13
  - Avg Loop Length: 3.90 vs 4.39
- 模式汇总：
  - abandonment：0%（已解决）vs 20%（未解决）
  - flip_flop：两类都出现（不完全是负面）。

**逻辑衔接**
- 循环次数差距非常大，直接支持“失败轨迹存在重复低收益动作堆积”。

---

## Slide 5 — Milestone 4: Planning Discipline (L-P-V) (re-reviewed)
**Finding**
- Validation compliance is a key differentiator between stronger and weaker outcomes.

**Evidence**
- `plan_compliance.json` (10 tasks/model):
  - deepseek-v3: HasValidation 3/10, SubmitWithoutValidationViolation 6/10
  - gpt-5-mini: HasValidation 9/10, SubmitWithoutValidationViolation 0/10
- PatchBeforeLocalizationViolation is 0/10 for both → the main gap is not initial order, but **completion discipline**.

**Logic bridge**
- Even if localization→patch order is followed, missing validation sharply increases submit risk.

### 中文翻译（里程碑4，重新审阅）
**发现**
- 验证合规性是区分强弱结果的关键因素。

**证据**
- `plan_compliance.json`（每模型10题）：
  - deepseek-v3：HasValidation 3/10，SubmitWithoutValidationViolation 6/10
  - gpt-5-mini：HasValidation 9/10，SubmitWithoutValidationViolation 0/10
- 两者 PatchBeforeLocalizationViolation 都是0/10 → 主要差距不在起始顺序，而在**收尾验证纪律**。

**逻辑衔接**
- 即使遵循了“先定位再补丁”，若缺失验证，提交风险仍显著上升。

---

## Slide 6 — Conclusion: How Next-Generation Agents Should Improve
1. Convert issue entities into action plans (not just extraction)
2. Detect high-cost search loops early
3. Enforce mandatory validation before submit
4. Score trajectory quality, not only patch existence
5. Keep reflection loops but penalize unproductive repetition

### 中文翻译（结论）
1. 将实体信息转成行动计划（而不只提取实体）
2. 早期检测高成本搜索循环
3. 提交前强制验证
4. 评估轨迹质量，而不只看是否产出补丁
5. 保留有效反思循环，惩罚无效重复

---

## Optional pacing (5–7 minutes)
- Cover 30s, M1 70s, M2 60s, M3 70s, M4 70s, Conclusion 50s

### 中文翻译（时间分配）
- 封面30秒，M1 70秒，M2 60秒，M3 70秒，M4 70秒，结论50秒

## Submission checklist (Canvas PDF)
- Export to PDF
- Suggested filename: `CS527_Team5_FinalPresentation.pdf`
- Upload before class on **April 30, 2026**
- All team members present and contributing

### 中文翻译（提交清单）
- 导出PDF
- 文件名建议：`CS527_Team5_FinalPresentation.pdf`
- **2026年4月30日上课前**上传
- 全员到场并参与讲解
