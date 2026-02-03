---
层级: Practice
状态: Draft
更新: 2026-02-03
---

## TL;DR
Claude Code 的 Multi-Agent 关键在于：清晰的编排层、可复用的角色卡、标准化交接块。

## 背景问题
多 Agent 若缺少统一配置与路由规则，容易出现重复工作、上下文丢失或循环对话。

## 核心内容
架构示例（最小三层）：
Orchestrator(编排/拆解)
  -> Specialist-A(实现/分析)
  -> Specialist-B(测试/审查)
  -> Reporter(汇总/交付)
Prompt 配置要点（每个 Agent 统一骨架）：
- 角色卡：目标/输入/输出/不做
- 工具权限：允许工具与限制
- 交接块：固定格式传递状态
- 记忆策略：仅保留“决策+约束+证据”
工作流配置（示例）：
1) 编排拆解：任务->子任务->负责人
2) 执行阶段：并行完成->生成交接块
3) 复核阶段：审查/测试->问题回流
4) 汇总交付：统一输出格式
配置片段（示例）：
```
agent: Orchestrator
handoff_format:
  - Goal
  - Constraints
  - Evidence
  - Output
routing:
  - if: task_type == "code"
    to: Specialist-A
  - if: task_type == "review"
    to: Specialist-B
```
排查清单：
- 角色混淆：检查角色卡是否重叠
- 上下文膨胀：精简记忆为“决策/约束/证据”
- 交付不一致：强制交接块格式
- 循环对话：设置最大回合与停止条件
- 工具错误：确认权限与路径

## 应用场景
需要分工协作的代码实现、评审流程、复杂需求拆解与交付。

## 局限
小任务启用多 Agent 有额外编排成本，低复杂度场景收益有限。

## 参考
- [A-02](../02-Architecture/A-02-MultiAgent-Patterns.md)
- [P-02](./P-02-Agent-Role-Definitions.md)
