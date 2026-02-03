# AI 工程实践文档体系 - 开发计划

## 概述
构建系统化的 AI 工程实践知识体系，涵盖从理论基础到架构设计再到实践应用的完整文档集，为 AI 应用开发提供方法论指导和最佳实践参考。

## 任务分解

### Task 1: 理论层文档集（G1 组）
- **ID**: task-1
- **type**: default
- **描述**: 创建 5 个理论基础文档（T-01 至 T-05），涵盖 Agentic Pipeline 时代特征、记忆分类学、1/3 定律、Multi-Agent 价值梯度和具身智能分层架构
- **文件范围**: `个人知识库/20260203/AI-Engineering-Practice/01-Theory/` 目录下所有文档
  - T-01-Agentic-Pipeline-Era.md
  - T-02-Memory-Taxonomy.md
  - T-03-One-Third-Law.md
  - T-04-MultiAgent-Value-Gradient.md
  - T-05-Embodied-AI-Layering.md
- **依赖**: 无（5 个子任务可并行执行）
- **测试命令**: `grep -r "## TL;DR" 个人知识库/20260203/AI-Engineering-Practice/01-Theory/ | wc -l` (应输出 5)
- **测试重点**:
  - 所有文档包含完整的模板结构（6 个必需章节）
  - 每个文档核心内容在 500-1000 字范围内
  - TL;DR 章节提供清晰的一句话核心观点
  - 文档元数据（层级、状态、更新时间）完整
  - 核心概念和金句准确体现任务说明中的要点

### Task 2: 架构层文档集（G2 组）
- **ID**: task-2
- **type**: default
- **描述**: 创建 5 个架构设计文档（A-01 至 A-05），涵盖 SCV 迁移框架、Multi-Agent 模式、同质化 Agent 设计、紧凑记忆架构和数据稀缺策略
- **文件范围**: `个人知识库/20260203/AI-Engineering-Practice/02-Architecture/` 目录下所有文档
  - A-01-SCV-Migration-Framework.md
  - A-02-MultiAgent-Patterns.md
  - A-03-Homogeneous-Agent-Design.md
  - A-04-Compact-Memory-Architecture.md
  - A-05-Data-Scarcity-Strategies.md
- **依赖**: 依赖 task-1（G1 理论层文档集）
  - A-01 依赖 T-01
  - A-02 依赖 T-04, T-05
  - A-03 依赖 T-04
  - A-04 依赖 T-02, T-03
  - A-05 依赖 T-03, T-02
- **测试命令**: `grep -r "## 应用场景" 个人知识库/20260203/AI-Engineering-Practice/02-Architecture/ | wc -l` (应输出 5)
- **测试重点**:
  - 所有文档遵循统一模板结构
  - 文档中包含明确的架构图或映射表说明
  - 关联文档链接正确指向 G1 层依赖文档
  - 核心内容包含决策框架和选择标准
  - 局限与开放问题部分提供清晰边界条件

### Task 3: 实践层文档集（G3 组）
- **ID**: task-3
- **type**: default
- **描述**: 创建 5 个实践应用文档（P-01 至 P-05），涵盖紧凑 Prompt 模板、Agent 角色定义、ClaudeCode Multi-Agent 配置、SCV 迁移检查清单和高价值数据标准
- **文件范围**: `个人知识库/20260203/AI-Engineering-Practice/03-Practice/` 目录下所有文档
  - P-01-Compact-Prompt-Templates.md
  - P-02-Agent-Role-Definitions.md
  - P-03-ClaudeCode-MultiAgent-Setup.md
  - P-04-SCV-Migration-Checklist.md
  - P-05-High-Value-Data-Criteria.md
- **依赖**: 依赖 task-1 (G1) 和 task-2 (G2)
  - P-01 依赖 T-03, A-04
  - P-02 依赖 A-02, A-03
  - P-03 依赖 A-02, P-02
  - P-04 依赖 A-01
  - P-05 依赖 T-03, A-05
- **测试命令**: `grep -r "## 参考" 个人知识库/20260203/AI-Engineering-Practice/03-Practice/ | wc -l` (应输出 5)
- **测试重点**:
  - 所有文档包含可操作的模板、清单或标准
  - P-01 包含至少 3 种场景的完整模板
  - P-02 包含至少 2 个角色集的定义（代码开发 + 创作项目）
  - P-03 包含实际配置示例和排查清单
  - P-04 包含 SCV 三层检查项（每层 5-7 条）
  - P-05 包含 4 条通用判断标准的详细说明
  - 关联文档链接完整覆盖所有依赖

### Task 4: 文档体系验证与交叉引用
- **ID**: task-4
- **type**: default
- **描述**: 验证所有 15 个文档的完整性、一致性和交叉引用准确性，确保文档体系形成闭环
- **文件范围**: `个人知识库/20260203/AI-Engineering-Practice/**/*.md`
- **依赖**: 依赖 task-1, task-2, task-3
- **测试命令**:
  ```bash
  # 检查文档总数
  find 个人知识库/20260203/AI-Engineering-Practice/ -name "*.md" | wc -l
  # 检查所有文档包含必需章节
  grep -r "## TL;DR" 个人知识库/20260203/AI-Engineering-Practice/ | wc -l
  grep -r "## 背景 & 问题" 个人知识库/20260203/AI-Engineering-Practice/ | wc -l
  grep -r "## 核心内容" 个人知识库/20260203/AI-Engineering-Practice/ | wc -l
  grep -r "## 应用场景" 个人知识库/20260203/AI-Engineering-Practice/ | wc -l
  grep -r "## 局限 & 开放问题" 个人知识库/20260203/AI-Engineering-Practice/ | wc -l
  ```
- **测试重点**:
  - 15 个文档全部创建且路径正确
  - 每个文档包含完整的 6 个必需章节
  - 所有"关联文档"链接可达且指向正确
  - 文档元数据一致（状态为 Draft，更新时间为 2026-02-03）
  - G2 层文档正确引用 G1 层依赖
  - G3 层文档正确引用 G1 和 G2 层依赖
  - 核心内容字数符合 500-1000 字要求
  - 不存在死链接或循环引用

### Task 5: 体系索引文档与使用指南
- **ID**: task-5
- **type**: default
- **描述**: 创建体系总览索引文档（README.md）和快速查询指南，提供文档导航和使用场景映射
- **文件范围**:
  - `个人知识库/20260203/AI-Engineering-Practice/README.md`
  - `个人知识库/20260203/AI-Engineering-Practice/QUICK-GUIDE.md`
- **依赖**: 依赖 task-4
- **测试命令**:
  ```bash
  # 检查索引文档存在
  test -f 个人知识库/20260203/AI-Engineering-Practice/README.md && echo "README exists"
  test -f 个人知识库/20260203/AI-Engineering-Practice/QUICK-GUIDE.md && echo "GUIDE exists"
  # 检查所有 15 个文档在 README 中被引用
  grep -o "\[T-0[1-5]\]" 个人知识库/20260203/AI-Engineering-Practice/README.md | wc -l
  grep -o "\[A-0[1-5]\]" 个人知识库/20260203/AI-Engineering-Practice/README.md | wc -l
  grep -o "\[P-0[1-5]\]" 个人知识库/20260203/AI-Engineering-Practice/README.md | wc -l
  ```
- **测试重点**:
  - README.md 包含完整的三层架构说明
  - README.md 列出所有 15 个文档及其一句话描述
  - README.md 提供依赖关系可视化（如 ASCII 图或表格）
  - QUICK-GUIDE.md 包含场景→文档映射表（至少 8 个常见场景）
  - QUICK-GUIDE.md 提供学习路径建议（入门/进阶/专家）
  - 两个文档风格与体系一致，使用中文简体
  - 包含文档更新历史和贡献说明

## 验收标准
- [ ] 15 个核心文档（T-01 至 T-05, A-01 至 A-05, P-01 至 P-05）全部创建
- [ ] 所有文档遵循统一模板结构（6 个必需章节）
- [ ] 每个文档核心内容在 500-1000 字范围内
- [ ] 文档元数据完整（层级、状态、更新时间、关联文档）
- [ ] G2 层文档正确引用 G1 层依赖（7 条依赖关系）
- [ ] G3 层文档正确引用 G1/G2 层依赖（9 条依赖关系）
- [ ] 所有文档使用中文简体
- [ ] 实践层文档包含可操作的模板/清单/标准（P-01 至 P-05）
- [ ] 体系索引文档（README.md 和 QUICK-GUIDE.md）完整
- [ ] 无死链接、循环引用或格式错误
- [ ] 代码覆盖率要求: 不适用（纯文档项目）

## 技术说明
- **文档格式**: Markdown，使用 UTF-8 编码
- **目录结构**: 三层架构（01-Theory / 02-Architecture / 03-Practice）
- **命名规范**:
  - 理论层: T-01 到 T-05
  - 架构层: A-01 到 A-05
  - 实践层: P-01 到 P-05
- **依赖管理**:
  - G1 层无依赖，可并行创建
  - G2 层依赖 G1 层特定文档
  - G3 层依赖 G1 和 G2 层
  - P-03 依赖同层 P-02（需特别注意）
- **质量控制**:
  - 每个文档的核心内容必须包含任务说明中列出的所有要点
  - 金句和关键概念需准确引用
  - 表格、架构图使用 Markdown 表格或 Mermaid 图表
  - 代码示例使用带语言标识的代码块
- **版本控制**:
  - 初始版本状态统一为 "Draft"
  - 最后更新时间统一为 "2026-02-03"
  - 后续更新需同步更新元数据
- **链接规范**:
  - 使用相对路径进行文档间引用
  - 关联文档链接格式: `[T-01](../01-Theory/T-01-Agentic-Pipeline-Era.md)`
- **特殊要求**:
  - P-04 的检查项需与 A-01 的 SCV 框架严格对应
  - P-05 需与 T-03 的 1/3 定律建立明确关联
  - A-02 的四种模式需配合结构说明（文字或图表）
  - T-03 的信息类型分解需提供具体百分比范围
