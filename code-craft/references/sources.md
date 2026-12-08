# 调研引用与取舍

检索日 2026-12-07。本文件只给修改 `code-craft` 时核对来源、许可证和已拒绝设计。普通开发、调试、重构和审查不读本文件。

正文里的规则以 `SKILL.md` 为准。这里不重复那些规则，也不收录上游技能正文。事实与判断分开写。

## 检索边界

合格来源必须能打开规范、仓库文件或本地全文。博客和目录页只用来发现线索。镜像和浅层 fork 并入上游。

第二轮补到 Sentry 与 Khasky 后，没有出现新的生命周期阶段，检索停止。未覆盖私有技能、排行榜上的全部仓库，以及移动端、内核和数据工程等专用技能。Cursor、Codex 与 VS Code 文档当时只核对了检索摘录。因此“相关技能”不是绝对穷尽。

## 来源

| 来源 | 位置 | 提交或版本 | 日期 | 许可证 | 本次核对 |
| --- | --- | --- | --- | --- | --- |
| Agent Skills 规范 | https://agentskills.io/specification.md ；https://github.com/agentskills/agentskills | `83021e2be457` | 提交 2026-11-04 | 仓库 SPDX 为 Apache-2.0；README 写明代码 Apache-2.0、文档 CC-BY-4.0 | 规范页全文 |
| Grok Skills | 本机用户指南 `08-skills.md` | 无版本号 | 阅读 2026-12-07 | 未标 | 格式与 frontmatter |
| OpenAI | https://developers.openai.com/codex/skills ；https://developers.openai.com/api/docs/guides/tools-skills ；https://github.com/openai/codex/blob/1a9a11d16852eb4f7b6782e3d0af9f0f91987220/docs/skills.md | 旧实验文档 `1a9a11d` | 摘录 2026-12-07 | 未单列 | 检索摘录。旧文档把 description 限制为 500 字符；现行 API 文档改称遵循规范 |
| Cursor | https://cursor.com/docs/skills | 未标 | 摘录 2026-12-07 | 未标 | 检索摘录 |
| VS Code / Copilot | https://code.visualstudio.com/docs/agents/reference/agent-skills-reference | 页面标 2026-11-30 | 摘录 2026-12-07 | 未标 | 检索摘录 |
| anthropics/skills | https://github.com/anthropics/skills/tree/c82f95bc9d46/skills/skill-creator | `c82f95bc9d46` | 2026-12-04 | `skill-creator` 为 Apache-2.0；仓库级 SPDX 为空 | README、许可证和写作结构 |
| obra/superpowers | https://github.com/obra/superpowers/tree/22f0b463e7a5/skills | `22f0b463e7a5`，说明为 v7.0.2 | 提交 2026-11-03 | MIT | 调试、验证、计划、TDD、请求审查 |
| addyosmani/agent-skills | https://github.com/addyosmani/agent-skills/tree/57d90c8b288b | `57d90c8b288b`，插件 0.6.19 | 2026-12-03 | MIT | 审查、增量、调试、简化、计划 |
| mattpocock/skills | https://github.com/mattpocock/skills/tree/b2fb44151ea2/skills/engineering | `b2fb44151ea2` | 2026-12-07 | MIT | 审查与模块设计全文；其余看了结构 |
| getsentry/skills | https://github.com/getsentry/skills/tree/a582c51ee29d | `a582c51ee29d` | 2026-11-14 | Apache-2.0 | 三个技能的开头 |
| khasky/awesome-agent-skills | https://github.com/khasky/awesome-agent-skills/tree/b731bd3ef968 | `b731bd3ef968` | 2026-12-07 | MIT | 缺陷修复、架构审计、代码审查的开头 |
| Google eng-practices | https://google.github.io/eng-practices/ ；https://github.com/google/eng-practices/blob/3bb3ec25b3b0/review/developer/small-cls.md | `3bb3ec25b3b0`；仓库已归档 | 提交 2024-09-19 | 站点写 CC-BY 3.0；GitHub SPDX 为 `NOASSERTION` | 许可页、小变更前 80 行、审查关注点摘录 |
| Impy | 本机 `impy/` | 无版本文件 | 阅读 2026-12-07 | 未找到 LICENSE | `SKILL.md` 与四份 references |
| 数据结构原则 | https://lwn.net/Articles/193245/ | 邮件 2006-06-27 | 页面核对 2026-12-07 | 邮件存档 | 核对了“围绕数据结构及其关系设计”这一句 |
| 特殊情况原则 | https://github.com/mkirchner/linked-list-good-taste | 未再取提交 | 检索 2026-12-07 | 未重取 | 2016 TED 访谈的二手转述，未打开官方转录 |

排除且未当作合格正文：未合并的 brooks-lint PR，superpowers 的浅层 fork，只见到摘录的语言大全型审查技能，以及营销聚合页。

## 取舍

以下是根据上表作出的判断，不是上游原文。

采用的思想：证据先于修改；新鲜命令先于完成声明；一次自洽且最小的完整变更；审查只读、允许零发现；项目约定优先；用数据结构表达不变量，把偶然特殊情况并入正常情况。

调整后留下的：有测试就补最窄测试，不强制先写失败测试。规格和实现都要看，但不拆子代理。100 行、1000 行只作为 Google 文档中的经验事实，不写进正文。

拒绝加回正文的设计：

- 多代理、技能互相调用、脚本、状态库、HTML 报告和评测循环。
- 强制红绿、四阶段仪式、固定行数、气味百科和危险形状手册。
- React、Django、包管理器、测试命令或目录结构。
- 默认撰写 ADR 或架构图，以及五轨道架构审计。
- 品味评级用词和攻击性表达。
- 直接复用 MIT、Apache 或 CC 正文。改技能时重写规则，不粘贴上游段落。

许可证约束：MIT 与 Apache-2.0 允许在遵守许可证时复制，本技能仍然只吸收思想。Google 材料按站点所述为 CC-BY 3.0，转述想法时保留本文件里的出处即可。Impy 没有许可证，只作本地对照。

## 开放式问题与 Linus 式审查

以下正文在后续评估中读过，判断写在这里，规则仍以 `SKILL.md` 为准。

| 来源 | 提交 | 日期 | 许可证 | 核对 |
| --- | --- | --- | --- | --- |
| https://github.com/UditAkhourii/adhd/blob/2323530f91cf/skills/adhd/SKILL.md | `2323530f91cf` | 2026-12-05 | MIT | 全文 |
| https://github.com/ayghri/i-have-adhd/blob/cac5dd3efd9e/skills/i-have-adhd/SKILL.md | `cac5dd3efd9e` | 2026-12-06 | MIT | 全文 |
| https://github.com/webbrain-one/adhd-and-47-tabs/blob/277de5964229/adhd-and-47-tabs/SKILL.md | `277de5964229` | 提交 2026-08-05 | MIT | 结构与元数据；元数据写明改编自上一份 |

判断：开放式问题收成一个符合结构标准的推荐。Linus 式审查是结构标准的只读用法，不模仿真实人物，不引入评级用词或攻击性表达。继续拒绝并行认知框架、按新颖度打分、多代理发散，也拒绝会话级输出模式、交给读者执行的步骤、时间估计和列表条数上限。

后续用户明确要求为 `code-craft` 增加独立人格“波子”，并以称呼触发；这取代先前“不引入人格”的取舍。人格仅定义称呼和表达风格，工程流程仍以正文为准。
