# AI-Engineering-Practice 文档体系

> 基于 2025 H2 AI 工程实践总结的系统化知识体系

## 三层架构说明

| 层级 | 目录 | 定位 |
|------|------|------|
| **理论层** | 01-Theory/ | 定义范式、原则与思维框架 |
| **架构层** | 02-Architecture/ | 将理论转为可复用的结构与模式 |
| **实践层** | 03-Practice/ | 将架构落地为模板、清单与配置 |

## 文档清单（15 个）

### 理论层 (01-Theory/)
| 编号 | 文档 | 一句话描述 |
|------|------|-----------|
| T-01 | [Agentic-Pipeline-Era](01-Theory/T-01-Agentic-Pipeline-Era.md) | 从模型中心到流水线中心的范式迁移 |
| T-02 | [Memory-Taxonomy](01-Theory/T-02-Memory-Taxonomy.md) | AI 记忆三层分类：上下文/外置/偏好 |
| T-03 | [One-Third-Law](01-Theory/T-03-One-Third-Law.md) | 对话高价值信息约占 1/3 的经验定律 |
| T-04 | [MultiAgent-Value-Gradient](01-Theory/T-04-MultiAgent-Value-Gradient.md) | Multi-Agent 价值与复杂度的关系 |
| T-05 | [Embodied-AI-Layering](01-Theory/T-05-Embodied-AI-Layering.md) | 具身智能的认知/战术/控制分层 |

### 架构层 (02-Architecture/)
| 编号 | 文档 | 一句话描述 |
|------|------|-----------|
| A-01 | [SCV-Migration-Framework](02-Architecture/A-01-SCV-Migration-Framework.md) | State/Constraint/Verify 跨领域迁移框架 |
| A-02 | [MultiAgent-Patterns](02-Architecture/A-02-MultiAgent-Patterns.md) | 四种协作模式：流水线/对抗/分层/委员会 |
| A-03 | [Homogeneous-Agent-Design](02-Architecture/A-03-Homogeneous-Agent-Design.md) | 同质模型 + 异构角色的设计原则 |
| A-04 | [Compact-Memory-Architecture](02-Architecture/A-04-Compact-Memory-Architecture.md) | 记忆压缩四问：何时记/记什么/谁改/怎么失效 |
| A-05 | [Data-Scarcity-Strategies](02-Architecture/A-05-Data-Scarcity-Strategies.md) | 数据稀缺场景的四种获取策略 |

### 实践层 (03-Practice/)
| 编号 | 文档 | 一句话描述 |
|------|------|-----------|
| P-01 | [Compact-Prompt-Templates](03-Practice/P-01-Compact-Prompt-Templates.md) | 不同场景的信息压缩 Prompt 模板 |
| P-02 | [Agent-Role-Definitions](03-Practice/P-02-Agent-Role-Definitions.md) | Agent 角色定义模板与接口规范 |
| P-03 | [ClaudeCode-MultiAgent-Setup](03-Practice/P-03-ClaudeCode-MultiAgent-Setup.md) | Claude Code Multi-Agent 配置指南 |
| P-04 | [SCV-Migration-Checklist](03-Practice/P-04-SCV-Migration-Checklist.md) | SCV 迁移完整检查清单 |
| P-05 | [High-Value-Data-Criteria](03-Practice/P-05-High-Value-Data-Criteria.md) | 高价值数据的四条判断标准 |

## 依赖关系图

```
┌─────────────────────────────────────────────────────────┐
│                    理论层 (G1)                          │
│   T-01    T-02    T-03    T-04    T-05                 │
│     │       │       │       │       │                   │
└─────┼───────┼───────┼───────┼───────┼───────────────────┘
      │       │       │       │       │
      ▼       ▼       ▼       ▼       ▼
┌─────────────────────────────────────────────────────────┐
│                    架构层 (G2)                          │
│   A-01    A-02    A-03    A-04    A-05                 │
│  (T-01) (T-04,05)(T-04) (T-02,03)(T-02,03)             │
└─────┼───────┼───────┼───────┼───────┼───────────────────┘
      │       │       │       │       │
      ▼       ▼       ▼       ▼       ▼
┌─────────────────────────────────────────────────────────┐
│                    实践层 (G3)                          │
│   P-01    P-02    P-03    P-04    P-05                 │
│ (T-03,A-04)(A-02,03)(A-02,P-02)(A-01)(T-03,A-05)       │
└─────────────────────────────────────────────────────────┘
```

## 核心金句

- *"AI 正在从内容生成工具进化为可被审计、可被约束、可被复用的生产系统"*
- *"模型不是大脑，是 CPU；记忆应该是 RAM + Disk"*
- *"对话是人类的界面；文档才是 AI 的世界"*
- *"Multi-Agent 价值 ∝ 任务结构复杂度 × 迭代轮次"*

## 更新记录

| 日期 | 变更 |
|------|------|
| 2026-02-03 | 初始版本，创建 15 个核心文档 + 2 个索引文档 |
