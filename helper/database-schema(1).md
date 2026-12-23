# 数据库表结构总览

> 共 **19 张表 / 232 个字段**；由 `scripts/dump_schema.py` 从 SQLAlchemy 元数据 + 开发库实际行数生成。
> 结构以代码为准（`Base.metadata`），与 `alembic upgrade head` 后的库一致；重新生成：`python scripts/dump_schema.py`
> **字段“说明”列是手工维护的数据字典**（`scripts/dump_schema.py` 的 `FIELD_DOC`）；模型里若写了 `comment=` 则优先用模型的。

## 0. 一眼看全（按业务域）

| 业务域 | 表 | 行数 | 字段数 | 主键 |
|---|---|---|---|---|
| 身份与仓库 | `github_repos` | 2 | 10 | `id` |
| 身份与仓库 | `project_merge_policies` | 8 | 11 | `id` |
| 身份与仓库 | `users` | 16 | 8 | `id` |
| PR 与审查 | `pull_requests` | 4 | 14 | `id` |
| PR 与审查 | `pull_request_versions` | 8 | 17 | `id` |
| PR 与审查 | `ai_review_reports` | 7 | 16 | `id` |
| PR 与审查 | `ai_review_findings` | 3 | 13 | `id` |
| 审批与合并 | `approval_records` | 4 | 10 | `id` |
| 审批与合并 | `merge_execution_records` | 3 | 12 | `id` |
| 异步与审计 | `audit_logs` | 139 | 11 | `id` |
| 异步与审计 | `outbox_events` | 182 | 10 | `id` |
| 异步与审计 | `worker_jobs` | 9 | 14 | `id` |
| RAG 索引 | `code_call_edges` | 4,069 | 11 | `id` |
| RAG 索引 | `code_symbols` | 794 | 14 | `id` |
| RAG 索引 | `knowledge_queries` | 110 | 18 | `id` |
| RAG 索引 | `rag_sources` | 4 | 10 | `id` |
| RAG 索引 | `symbol_glossary` | 171 | 11 | `id` |
| RAG 索引 | `rag_file_manifests` | 286 | 10 | `id` |
| RAG 索引 | `rag_index_snapshots` | 9 | 12 | `id` |

```mermaid
erDiagram
    github_repos ||--o{ pull_requests : "github_repo_id"
    users ||--o{ pull_requests : "creator_id"
    rag_sources ||--o{ rag_file_manifests : "source_id"
    rag_sources ||--o{ rag_index_snapshots : "source_id"
    pull_requests ||--o{ pull_request_versions : "pull_request_id"
    users ||--o{ pull_request_versions : "created_by"
    pull_request_versions ||--o{ ai_review_reports : "version_id"
    pull_request_versions ||--o{ approval_records : "version_id"
    users ||--o{ approval_records : "approver_id"
    pull_request_versions ||--o{ merge_execution_records : "version_id"
    pull_request_versions ||--o{ worker_jobs : "version_id"
    ai_review_reports ||--o{ ai_review_findings : "report_id"
```

## 身份与仓库

### `github_repos`

纳管仓库（GitHub App 安装、项目路径、保护分支）（当前 **2** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 仓库主键 |
| `github_repo_id` | BIGINT | 否 | — | UNIQUE | GitHub 仓库 ID（唯一，Webhook 用它定位仓库） |
| `installation_id` | BIGINT | 是 | — | — | GitHub App 安装 ID（换 token 用；为空说明安装已被撤销） |
| `project_path` | VARCHAR(255) | 否 | — | — | 仓库全名 owner/repo |
| `local_project_id` | BIGINT | 否 | — | INDEX | 内部项目 ID（与业务 side 的 project_id 对应） |
| `default_target_branch` | VARCHAR(255) | 否 | main | — | 默认目标分支（创建 PR 时未指定则用它） |
| `protected_branches` | JSONB | 否 | callable | — | 受保护分支列表（JSON 数组），这些分支的合并需走审批 |
| `status` | VARCHAR(20) | 否 | ACTIVE | — | 仓库状态：ACTIVE 纳管中 / DISABLED 停用 |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间 |

- 唯一约束：`（自动命名）`(github_repo_id)
- 检查约束：`ck_github_repos_status`: status IN ('ACTIVE', 'DISABLED')
- 索引：`idx_github_repos_installation`(installation_id)；`ix_github_repos_local_project_id`(local_project_id)

### `project_merge_policies`

项目合并策略（门禁阈值、版本号，按项目分版本）（当前 **8** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 策略主键 |
| `project_id` | BIGINT | 否 | — | — | 所属项目 ID（同一项目可有多版本策略，只有 enabled 的最新版生效） |
| `policy_version` | INTEGER | 否 | 1 | — | 策略版本号（每次改策略 +1，审批记录会快照当时的版本） |
| `severity_rules` | JSONB | 否 | — | — | 各严重级别的处置规则（JSON，如 BLOCKER=BLOCK / WARNING=WARN） |
| `approval_mode` | VARCHAR(20) | 否 | QUORUM | — | 审批模式：ALL 全员 / ANY 任一 / QUORUM 满额 |
| `quorum_count` | INTEGER | 否 | 2 | — | QUORUM 模式所需审批人数 |
| `approvers` | JSONB | 否 | — | — | 指定审批人列表（JSON 数组） |
| `timeout_policy` | JSONB | 否 | — | — | 审批超时策略（JSON，如超时自动拒绝/提醒） |
| `enabled` | BOOLEAN | 否 | True | — | 是否为当前生效策略（同项目应有且仅有一条 true） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间 |

- 唯一约束：`uq_project_policy_version`(project_id, policy_version)
- 检查约束：`ck_policy_approval_mode`: approval_mode IN ('ALL', 'ANY', 'QUORUM')
- 索引：`uq_project_active_policy`(project_id, unique)

### `users`

系统用户（含 github_user_id / 系统账号）（当前 **16** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 用户主键 |
| `username` | VARCHAR(64) | 否 | — | — | 登录名（GitHub 账号或系统账号，唯一性由业务保证） |
| `email` | VARCHAR(255) | 否 | — | — | 联系邮箱 |
| `github_user_id` | BIGINT | 否 | — | UNIQUE | GitHub 数字用户 ID（唯一；审批权限以它为准） |
| `github_role_cache` | JSONB | 是 | callable | — | GitHub 仓库角色缓存（admin/maintain/write/read），用于免频繁调 API |
| `status` | VARCHAR(20) | 否 | ACTIVE | — | 账号状态：ACTIVE 可用 / SUSPENDED 停用 |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间（UTC） |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间（UTC） |

- 唯一约束：`（自动命名）`(github_user_id)
- 检查约束：`ck_users_status`: status IN ('ACTIVE', 'SUSPENDED')

## PR 与审查

### `pull_requests`

PR 主表（编号、状态、当前版本指针、目标分支）（当前 **4** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | PR 主键 |
| `project_id` | BIGINT | 否 | — | INDEX | 所属项目 ID |
| `github_repo_id` | BIGINT | 否 | — | FK→github_repos.id | 所属仓库（FK → github_repos.id） |
| `pr_number` | BIGINT | 否 | — | — | 仓库内 PR 编号（与 github_repo_id 组成唯一键） |
| `mr_url` | TEXT | 否 | — | — | PR 页面链接 |
| `title` | VARCHAR(512) | 否 | — | — | PR 标题 |
| `description` | TEXT | 是 | — | — | PR 描述 |
| `source_branch` | VARCHAR(255) | 否 | — | — | 源分支（待合入） |
| `target_branch` | VARCHAR(255) | 否 | — | — | 目标分支（被合入） |
| `creator_id` | BIGINT | 否 | — | FK→users.id | 创建人（FK → users.id） |
| `current_version_id` | BIGINT | 是 | — | — | 当前生效版本 ID（指向 pull_request_versions.id；普通列未建外键，避免与版本表互相引用） |
| `status` | VARCHAR(24) | 否 | OPEN | — | PR 状态：OPEN/IN_PROGRESS/CHANGES_REQUESTED/APPROVED/MERGING/MERGED/CANCELLED |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间 |

- 唯一约束：`uq_repo_pr_number`(github_repo_id, pr_number)
- 检查约束：`ck_pull_requests_status`: status IN ('OPEN', 'IN_PROGRESS', 'CHANGES_REQUESTED', 'APPROVED', 'MERGING', 'MERGED', 'CANCELLED')
- 索引：`ix_pull_requests_project_id`(project_id)

### `pull_request_versions`

PR 版本（每个 head commit 一行，审查与合并都针对版本）（当前 **8** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 版本主键 |
| `pull_request_id` | BIGINT | 否 | — | FK→pull_requests.id | 所属 PR |
| `version_no` | INTEGER | 否 | — | — | 版本序号（同 PR 内递增，1 起） |
| `source_sha` | VARCHAR(64) | 否 | — | — | 源分支 head commit |
| `target_sha` | VARCHAR(64) | 否 | — | — | 目标分支 head commit |
| `merge_base_sha` | VARCHAR(64) | 否 | — | — | 共同祖先 commit（diff 的基准） |
| `diff_hash` | VARCHAR(64) | 否 | — | — | diff 内容哈希（判断同一版本内容是否变化） |
| `status` | VARCHAR(24) | 否 | CREATED | — | 版本状态：CREATED/CONFLICT_CHECKING/CONFLICTED/REVIEWING/REVIEW_FAILED/QUALITY_GATE/QUALITY_FAILED/WAITING_APPROVAL/REJECTED/APPROVED/STALE/MERGING/MERGED/MERGE_FAILED/CANCELLED |
| `validity_status` | VARCHAR(16) | 否 | ACTIVE | — | 有效性：ACTIVE 有效 / STALE 已过期（分支被推进）/ EXTERNAL_MERGED 已在 GitHub 侧合并 |
| `frozen_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 冻结时间（进入审批后内容不可变） |
| `fencing_token` | INTEGER | 否 | 1 | — | 租约令牌（防旧 worker 在版本被替换后继续写） |
| `policy_snapshot` | JSONB | 是 | — | — | 审查/审批时使用的策略快照（JSON） |
| `workflow_thread_id` | VARCHAR(64) | 是 | — | — | 工作流线程 ID（异步编排关联用） |
| `wait_type` | VARCHAR(32) | 是 | — | — | 预留：当前等待类型（APPROVAL / CI / MERGE_QUEUE 等；现有代码未写入） |
| `wait_deadline_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 等待截止时间（超时触发超时策略） |
| `created_by` | BIGINT | 否 | — | FK→users.id | 版本创建人 |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |

- 唯一约束：`uq_pr_version_no`(pull_request_id, version_no)
- 检查约束：`ck_pr_version_status`: status IN ('CREATED', 'CONFLICT_CHECKING', 'CONFLICTED', 'REVIEWING', 'REVIEW_FAILED', 'QUALITY_GATE', 'QUALITY_FAILED', 'WAITING_APPROVAL', 'REJECTED', 'APPROVED', 'STALE', 'MERGING', 'MERGED', 'MERGE_FAILED', 'CANCELLED')；`ck_pr_version_validity`: validity_status IN ('ACTIVE', 'STALE', 'EXTERNAL_MERGED')
- 索引：`idx_prv_status_created`(status, created_at)

### `ai_review_reports`

一次审查的汇总报告（门禁结果、finding 计数、模型信息）（当前 **7** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 报告主键 |
| `version_id` | BIGINT | 否 | — | FK→pull_request_versions.id | 被审查的版本 |
| `review_no` | INTEGER | 否 | 1 | — | 第几次审查（同版本可多次审查，从 1 起） |
| `model_name` | VARCHAR(64) | 否 | — | — | 审查使用的模型名 |
| `prompt_version` | VARCHAR(64) | 否 | — | — | 提示词版本（便于回溯“为什么这次判得不一样”） |
| `input_hash` | VARCHAR(64) | 否 | — | — | 审查输入哈希（diff + 上下文），相同输入可复用结果 |
| `review_status` | VARCHAR(20) | 否 | PENDING | — | 审查状态：PENDING/RUNNING/SUCCEEDED/FAILED/PARTIAL（PARTIAL=部分分片失败） |
| `review_coverage` | VARCHAR(16) | 否 | FULL | — | 审查覆盖度：FULL 全量 / PARTIAL 部分 / TRUNCATED 上下文被截断 |
| `summary` | TEXT | 是 | — | — | 审查结论摘要（人读） |
| `finding_count` | INTEGER | 否 | 0 | — | 发现条数 |
| `gate_result` | VARCHAR(16) | 否 | ERROR | — | 门禁结论：PASSED 通过 / FAILED 被拦 / ERROR 审查出错（保守处理） |
| `gate_blocked_count` | INTEGER | 否 | 0 | — | 阻断级问题数（决定是否拦合并） |
| `gate_warning_count` | INTEGER | 否 | 0 | — | 警告级问题数 |
| `gate_policy_snapshot` | JSONB | 是 | — | — | 门禁判定时的策略快照（JSON） |
| `started_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 审查开始时间 |
| `completed_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 审查结束时间（未完成则为空） |

- 唯一约束：`uq_report_version_review_no`(version_id, review_no)
- 检查约束：`ck_report_coverage`: review_coverage IN ('FULL', 'PARTIAL', 'TRUNCATED')；`ck_report_status`: review_status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'PARTIAL')；`ck_gate_result`: gate_result IN ('PASSED', 'FAILED', 'ERROR')

### `ai_review_findings`

审查发现明细（行号、严重级别、证据三要素）（当前 **3** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 发现主键 |
| `report_id` | BIGINT | 否 | — | FK→ai_review_reports.id | 所属报告 |
| `shard_index` | INTEGER | 否 | 0 | — | 属于第几个分片（大 PR 会切分审查） |
| `file_path` | TEXT | 否 | — | — | 问题所在文件 |
| `start_line` | INTEGER | 否 | — | — | 起始行号（证据三要素之一，必须真实存在于该版本 diff/文件中） |
| `end_line` | INTEGER | 否 | — | — | 结束行号 |
| `severity` | VARCHAR(10) | 否 | — | — | 严重级别：CRITICAL/HIGH/MEDIUM/LOW（门禁按 severity_rules 决定拦不拦） |
| `category` | VARCHAR(40) | 否 | — | — | 问题类别：NPE/CONCURRENCY/TX/SQL/SECURITY/PERFORMANCE/LOGIC |
| `title` | VARCHAR(255) | 否 | — | — | 一句话标题 |
| `description` | TEXT | 否 | — | — | 问题说明 |
| `evidence` | TEXT | 否 | — | — | 证据片段（必须能在文件中按行号找到，否则审查报告会被剔除该条） |
| `suggestion` | TEXT | 是 | — | — | 修复建议 |
| `confidence` | NUMERIC(3, 2) | 否 | — | — | 模型置信度 0~1 |

- 检查约束：`ck_finding_severity`: severity IN ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')；`ck_finding_cat`: category IN ('NPE', 'CONCURRENCY', 'TX', 'SQL', 'SECURITY', 'PERFORMANCE', 'LOGIC')
- 索引：`idx_finding_report_severity`(report_id, severity)

## 审批与合并

### `approval_records`

审批记录（谁在哪个版本上批准/否决）（当前 **4** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 审批记录主键 |
| `version_id` | BIGINT | 否 | — | FK→pull_request_versions.id | 被审批的版本（FK → pull_request_versions.id） |
| `approver_id` | BIGINT | 否 | — | FK→users.id | 审批人（FK → users.id） |
| `round_no` | INTEGER | 否 | 1 | — | 审批轮次（版本被作废后重新审批会 +1） |
| `decision` | VARCHAR(16) | 否 | — | — | 决定：APPROVED 通过 / REJECTED 拒绝（改票/撤回靠 invalidated_at 标记旧票失效） |
| `comment` | TEXT | 是 | — | — | 审批意见 |
| `policy_version` | INTEGER | 否 | — | — | 审批时依据的策略版本号（快照，便于追溯） |
| `github_role_snapshot` | VARCHAR(32) | 否 | — | — | 审批时该用户在本仓库的角色快照 |
| `approved_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 审批时间 |
| `invalidated_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 失效时间（版本作废后，历史审批一并失效） |

- 唯一约束：`uq_approval_version_user_round`(version_id, approver_id, round_no)
- 检查约束：`ck_approval_decision`: decision IN ('APPROVED', 'REJECTED')
- 索引：`uq_approval_records_active_decision`(version_id, approver_id, unique)

### `merge_execution_records`

合并执行记录（状态机 + 幂等键）（当前 **3** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 合并记录主键 |
| `version_id` | BIGINT | 否 | — | FK→pull_request_versions.id | 被合并的版本 |
| `idempotency_key` | VARCHAR(128) | 否 | — | UNIQUE | 幂等键（唯一；重复点击/重放只会执行一次合并） |
| `source_sha` | VARCHAR(64) | 否 | — | — | 合并时源分支 head |
| `target_sha` | VARCHAR(64) | 否 | — | — | 合并时目标分支 head（用于检测并发推进） |
| `merge_status` | VARCHAR(16) | 否 | PENDING | — | 合并状态：PENDING/RUNNING/SUCCEEDED/FAILED/UNKNOWN（UNKNOWN=调用超时，需人工核对） |
| `attempt_count` | INTEGER | 否 | 0 | — | 尝试次数 |
| `merge_commit_sha` | VARCHAR(64) | 是 | — | — | 合并产生的 commit（成功后写入） |
| `response_redacted` | JSONB | 是 | — | — | GitHub 响应摘要（脱敏后保存，便于排障） |
| `error_message` | TEXT | 是 | — | — | 失败原因 |
| `started_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 开始时间 |
| `completed_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 完成时间（未完成则为空） |

- 唯一约束：`（自动命名）`(idempotency_key)
- 检查约束：`ck_merge_status`: merge_status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'UNKNOWN')
- 索引：`uq_merge_record_success_per_version`(version_id, unique)；`uq_merge_record_pending_per_version`(version_id, unique)

## 异步与审计

### `audit_logs`

审计日志（谁做了什么，不可变）（当前 **139** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 日志主键 |
| `project_id` | BIGINT | 否 | — | — | 所属项目 |
| `pull_request_id` | BIGINT | 是 | — | — | 关联 PR（可空） |
| `version_id` | BIGINT | 是 | — | — | 关联版本（可空） |
| `actor_type` | VARCHAR(20) | 否 | — | — | 操作者类型：USER 人 / SYSTEM 系统 / RECONCILER 对账守护 |
| `actor_id` | BIGINT | 否 | — | — | 操作者 ID（SYSTEM/RECONCILER 为系统账号 ID） |
| `action` | VARCHAR(50) | 否 | — | — | 动作：CREATE/APPROVE/REJECT/BYPASS/FREEZE/UNFREEZE/RECONCILE/MERGE/EXTERNAL_MERGED |
| `before_state` | JSONB | 是 | — | — | 变更前状态快照（JSON） |
| `after_state` | JSONB | 是 | — | — | 变更后状态快照（JSON） |
| `detail` | JSONB | 是 | — | — | 附加信息（JSON，如失败原因） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 发生时间 |

- 检查约束：`ck_audit_action`: action IN ('CREATE', 'APPROVE', 'REJECT', 'BYPASS', 'FREEZE', 'UNFREEZE', 'RECONCILE', 'MERGE', 'EXTERNAL_MERGED')；`ck_audit_actor_type`: actor_type IN ('USER', 'SYSTEM', 'RECONCILER')
- 索引：`idx_audit_action_created`(action, created_at)；`idx_audit_project_created`(project_id, created_at)；`idx_audit_pr_created`(pull_request_id, created_at)

### `outbox_events`

事务性发件箱（业务事务内写事件，worker 消费）（当前 **182** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 事件主键 |
| `event_type` | VARCHAR(32) | 否 | — | — | 事件类型（如 REVIEW_REQUESTED / VERSION_STALE） |
| `aggregate_type` | VARCHAR(32) | 否 | — | — | 聚合根类型（如 PULL_REQUEST / VERSION） |
| `aggregate_id` | BIGINT | 否 | — | — | 聚合根 ID |
| `payload` | JSONB | 否 | callable | — | 事件载荷（JSON） |
| `dedupe_key` | VARCHAR(128) | 否 | — | UNIQUE | 去重键（唯一；同一业务事实只发一次） |
| `status` | VARCHAR(16) | 否 | PENDING | — | 状态：PENDING 待发 / SENT 已发 / DEAD_LETTER 死信 |
| `retry_count` | INTEGER | 否 | 0 | — | 重试次数 |
| `next_retry_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 下次重试时间 |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间（业务事务内写入，保证与业务同生共死） |

- 唯一约束：`（自动命名）`(dedupe_key)
- 检查约束：`ck_outbox_status`: status IN ('PENDING', 'SENT', 'DEAD_LETTER')
- 索引：`idx_outbox_status_retry`(status, next_retry_at)

### `worker_jobs`

异步任务（索引/审查/合并；fencing token + 幂等键）（当前 **9** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 任务主键 |
| `task_type` | VARCHAR(50) | 否 | — | — | 任务类型：PR_REVIEW_PIPELINE 审查 / INDEX_BRANCH 建索引 / EXECUTE_MERGE 执行合并 |
| `aggregate_id` | BIGINT | 否 | — | — | 聚合根 ID（配合 task_type 唯一定位一条活跃任务） |
| `version_id` | BIGINT | 是 | — | FK→pull_request_versions.id | 关联版本（可为空） |
| `status` | VARCHAR(20) | 否 | QUEUED | — | 任务状态：QUEUED/RUNNING/RETRY_WAIT/SUCCEEDED/FAILED/DEAD_LETTER |
| `fencing_token` | INTEGER | 否 | 1 | — | 租约令牌（租约被回收后，旧 worker 的写入会被拒绝） |
| `idempotency_key` | VARCHAR(128) | 否 | — | UNIQUE | 幂等键（唯一；同一业务动作不会重复入队） |
| `payload` | JSONB | 否 | callable | — | 任务参数（JSON） |
| `attempt_count` | INTEGER | 否 | 0 | — | 已尝试次数 |
| `max_attempts` | INTEGER | 否 | 3 | — | 最大尝试次数（超过进 DEAD_LETTER） |
| `lease_until` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 租约到期时间（过期可被 Reconciler 回收） |
| `heartbeat_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 最近心跳时间（判断 worker 是否还活着） |
| `next_retry_at` | TIMESTAMP WITH TIME ZONE | 是 | — | — | 下次重试时间（指数退避） |
| `last_error` | TEXT | 是 | — | — | 最近一次错误摘要 |

- 唯一约束：`（自动命名）`(idempotency_key)
- 检查约束：`ck_job_status`: status IN ('QUEUED', 'RUNNING', 'RETRY_WAIT', 'SUCCEEDED', 'FAILED', 'DEAD_LETTER')
- 索引：`idx_worker_jobs_status_retry`(status, next_retry_at)；`uq_worker_jobs_active_task`(aggregate_id, task_type, unique)；`idx_worker_jobs_lease_running`(lease_until)

## RAG 索引

### `code_call_edges`

调用边（caller 符号 → callee 名字，含已解析符号 id）（当前 **4,069** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 边主键 |
| `source_id` | BIGINT | 否 | — | INDEX | 所属数据源 |
| `branch_name` | VARCHAR(255) | 否 | — | — | 分支名 |
| `index_generation` | INTEGER | 否 | — | — | 所属代际 |
| `caller_symbol_id` | BIGINT | 否 | — | — | 调用方符号（指向 code_symbols.id） |
| `caller_file_key` | VARCHAR(512) | 否 | — | — | 调用方文件键（冗余，便于按文件查） |
| `caller_method` | VARCHAR(255) | 否 | — | — | 调用方方法名（冗余） |
| `callee_name` | VARCHAR(255) | 否 | — | — | 被调用方法名（原始词面，可能解析不到，如 JDK/框架调用） |
| `callee_symbol_id` | BIGINT | 是 | — | — | 解析到的被调符号（指向 code_symbols.id；为空表示 unresolved） |
| `resolved` | BOOLEAN | 否 | False | — | 是否已解析（顺序：排除自身 → 全代唯一 → 同包唯一 → import 唯一；仍不唯一则保持 false，宁缺毋滥） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |

- 唯一约束：`uq_code_call_edges_item`(caller_symbol_id, callee_name)
- 索引：`ix_code_call_edges_source_id`(source_id)；`idx_code_call_edges_lookup`(source_id, branch_name, index_generation, callee_name)

### `code_symbols`

符号表（类/方法 + 行区间，供调用图与覆盖判定）（当前 **794** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 符号主键 |
| `source_id` | BIGINT | 否 | — | INDEX | 所属数据源 |
| `branch_name` | VARCHAR(255) | 否 | — | — | 分支名 |
| `index_generation` | INTEGER | 否 | — | — | 所属代际 |
| `file_key` | VARCHAR(512) | 否 | — | — | 所属文件键 |
| `file_path` | VARCHAR(1024) | 否 | — | — | 文件路径 |
| `class_name` | VARCHAR(512) | 否 | — | — | 类名（内部类形如 Outer$Inner） |
| `method_name` | VARCHAR(255) | 否 | — | — | 方法名 |
| `package_name` | VARCHAR(512) | 否 | — | — | 包名 |
| `signature` | TEXT | 否 | — | — | 方法签名（含注解与参数，人读用） |
| `start_line` | INTEGER | 否 | — | — | 方法起始行（覆盖判定按行区间包含） |
| `end_line` | INTEGER | 否 | — | — | 方法结束行 |
| `content_hash` | VARCHAR(64) | 否 | — | — | 文件级内容哈希（同文件所有符号相同，用于与本代校验） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |

- 唯一约束：`uq_code_symbols_item`(source_id, branch_name, index_generation, file_key, start_line)
- 索引：`idx_code_symbols_lookup`(source_id, branch_name, index_generation, method_name)；`ix_code_symbols_source_id`(source_id)

### `knowledge_queries`

RAG 查询记录（缓存、证据快照、trace、token/延迟）（当前 **110** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 查询主键 |
| `project_id` | BIGINT | 否 | — | INDEX | 提问所属项目 |
| `source_id` | BIGINT | 否 | — | — | 命中的数据源 |
| `branch_name` | VARCHAR(255) | 否 | — | — | 查询的分支 |
| `index_generation` | INTEGER | 否 | — | — | 查询时的索引代际 |
| `query_hash` | VARCHAR(64) | 否 | — | — | 缓存键（唯一；含 CACHE_KEY_VERSION/question/mode/top_k/detail_level/audience） |
| `question` | TEXT | 否 | — | — | 原始问题 |
| `mode` | VARCHAR(16) | 否 | agentic | — | 检索模式：fast / agentic / plan |
| `status` | VARCHAR(16) | 否 | RUNNING | — | 状态：RUNNING / OK / DEGRADED / PARTIAL / FAILED |
| `answer` | TEXT | 是 | — | — | 渲染后的答案（含整体架构/编号流程；business 版为业务语言） |
| `confidence` | NUMERIC(3, 2) | 是 | — | — | 置信度 0~0.95（按“答案被证据支撑的比例”计算） |
| `evidence` | JSONB | 否 | callable | — | 证据快照（JSON 数组：file_path/行区间/类名/方法名/内容/分数/ref） |
| `trace` | JSONB | 否 | callable | — | 执行轨迹（JSON 数组：hints/docs/plan/tool/decide/pack/synthesize/verify + 耗时） |
| `tokens` | INTEGER | 是 | — | — | 本次消耗 token（含 hints/analyze/plan/synthesize） |
| `latency_ms` | INTEGER | 是 | — | — | 本次耗时（缓存命中时为当次耗时） |
| `truncated` | BOOLEAN | 否 | False | — | 上下文是否被截断/压缩（true 表示答案可能只看到部分代码） |
| `created_by` | BIGINT | 是 | — | — | 提问人 user_id（可空；系统/匿名调用不填） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | INDEX | 创建时间 |

- 检查约束：`ck_knowledge_query_mode`: mode IN ('fast', 'agentic', 'plan')；`ck_knowledge_query_status`: status IN ('RUNNING', 'OK', 'DEGRADED', 'FAILED', 'PARTIAL')
- 索引：`idx_kq_project_time`(project_id, created_at)；`ix_knowledge_queries_created_at`(created_at)；`ix_knowledge_queries_project_id`(project_id)；`uq_knowledge_queries_hash`(query_hash, unique)

### `rag_sources`

RAG 数据源（仓库 + 分支，一个分支一行）（当前 **4** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 数据源主键 |
| `project_id` | BIGINT | 否 | — | INDEX | 所属项目 ID（同时是向量库的租户隔离键） |
| `source_type` | VARCHAR(32) | 否 | GIT_REPO | — | 来源类型：GIT_REPO（当前只有仓库来源；与 project_id/source_uri/branch_name 组成唯一键） |
| `source_uri` | VARCHAR(512) | 否 | — | — | 仓库地址（如 https://github.com/owner/repo） |
| `branch_name` | VARCHAR(255) | 否 | — | — | 分支名（一个分支一行，索引按分支独立） |
| `visibility` | VARCHAR(16) | 否 | PRIVATE | — | 可见性：PRIVATE / PUBLIC |
| `enabled` | BOOLEAN | 否 | True | — | 是否启用（停用后不再参与检索与索引） |
| `last_synced_sha` | VARCHAR(64) | 是 | — | — | 最后一次同步的分支 head commit |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间 |

- 唯一约束：`uq_rag_sources_identity`(project_id, source_type, source_uri, branch_name)
- 索引：`ix_rag_sources_project_id`(project_id)

### `symbol_glossary`

项目级业务词典（代码标识符 → 业务说法）（当前 **171** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 词条主键 |
| `project_id` | BIGINT | 否 | — | INDEX | 所属项目（词典是项目级的） |
| `source_id` | BIGINT | 是 | — | — | 生成时使用的数据源（可空） |
| `term` | VARCHAR(255) | 否 | — | — | 被解释的标识符：Class#method / Class / fieldName |
| `alias` | VARCHAR(255) | 否 | — | — | 业务说法（渲染 business 版时替换进去） |
| `description` | TEXT | 是 | — | — | 补充说明（一句话，可空） |
| `kind` | VARCHAR(20) | 否 | method | — | 类型：class / method |
| `origin` | VARCHAR(16) | 否 | auto | — | 来源：auto 自动生成 / manual 人工校订（manual 不会被重新生成覆盖） |
| `derived_from` | VARCHAR(20) | 是 | — | — | 别名的出处：javadoc / comment / name_rule（可信度参考） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |
| `updated_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 最后更新时间 |

- 唯一约束：`uq_symbol_glossary_term`(project_id, term)
- 索引：`idx_symbol_glossary_lookup`(project_id, kind)；`ix_symbol_glossary_project_id`(project_id)

### `rag_file_manifests`

文件清单（file_key ↔ 内容哈希，用于强校验与漂移检测）（当前 **286** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 清单主键 |
| `source_id` | BIGINT | 否 | — | FK→rag_sources.id | 所属数据源 |
| `branch_name` | VARCHAR(255) | 否 | — | — | 分支名 |
| `index_generation` | INTEGER | 否 | — | — | 所属代际 |
| `file_key` | VARCHAR(512) | 否 | — | — | 文件唯一键（repo{id}:path 形式，向量库 payload 里同名） |
| `file_path` | VARCHAR(1024) | 否 | — | — | 仓库内路径 |
| `content_hash` | VARCHAR(64) | 否 | — | — | 文件内容哈希（强校验：检索结果必须与本代哈希一致，否则丢弃） |
| `chunk_count` | INTEGER | 否 | — | — | 该文件切出的块数 |
| `status` | VARCHAR(20) | 否 | ACTIVE | — | 状态：ACTIVE / DELETED（本代已删除的文件） |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |

- 唯一约束：`uq_rag_file_manifest_item`(source_id, branch_name, index_generation, file_key)
- 检查约束：`ck_manifest_status`: status IN ('ACTIVE', 'DELETED')

### `rag_index_snapshots`

索引代际快照（BUILDING→VALIDATING→ACTIVE，含 commit、文件/块计数）（当前 **9** 行）

| 字段 | 类型 | 可空 | 默认 | 键 | 说明 |
|---|---|---|---|---|---|
| `id` | BIGINT | 否 | — | PK | 快照主键 |
| `source_id` | BIGINT | 否 | — | FK→rag_sources.id | 所属数据源 |
| `project_id` | BIGINT | 否 | — | — | 所属项目（冗余，便于按项目查询与隔离） |
| `branch_name` | VARCHAR(255) | 否 | — | — | 分支名 |
| `commit_sha` | VARCHAR(64) | 否 | — | — | 本代索引对应的 commit（回答可追溯到具体版本） |
| `index_generation` | INTEGER | 否 | — | — | 代际号（同分支递增；缓存键与向量库 filter 都用它） |
| `embedding_model` | VARCHAR(64) | 否 | — | — | 向量模型名（换模型必须换代） |
| `vector_dimension` | INTEGER | 否 | — | — | 向量维度（与集合定义一致） |
| `status` | VARCHAR(20) | 否 | BUILDING | — | 状态：BUILDING 构建中 / VALIDATING 强校验中 / ACTIVE 生效 / FAILED / SUPERSEDED 被新代取代 |
| `total_files` | INTEGER | 否 | 0 | — | 本代文件数 |
| `total_chunks` | INTEGER | 否 | 0 | — | 本代切块数 |
| `created_at` | TIMESTAMP WITH TIME ZONE | 否 | callable | — | 创建时间 |

- 检查约束：`ck_snapshot_status`: status IN ('BUILDING', 'VALIDATING', 'ACTIVE', 'FAILED', 'SUPERSEDED')
- 索引：`idx_rag_snapshot_lookup`(source_id, branch_name, status)；`uq_rag_snapshots_active_generation`(source_id, branch_name, unique)

---

## 附 A：部分唯一索引（真正的业务不变量都在这里）

普通唯一索引只保证「列值不重复」，下面这些 **partial unique index**（带 `WHERE`）才保证了业务上「只能有一个」：

| 索引 | 谓词 | 保证的不变量 |
|---|---|---|
| `project_merge_policies.uq_project_active_policy` | `enabled = true` | 一个项目**同时只有一份生效策略** |
| `approval_records.uq_approval_records_active_decision` | `invalidated_at IS NULL` | 同一版本同一审批人**只有一张有效票**（改票/撤回后旧票失效，可重新投） |
| `merge_execution_records.uq_merge_record_success_per_version` | `merge_status = 'SUCCEEDED'` | 一个版本**最多成功合并一次**（重复合并被数据库挡住） |
| `worker_jobs.uq_worker_jobs_active_task` | `status IN ('QUEUED','RUNNING','RETRY_WAIT')` | 同一聚合同类任务**只有一个活跃**（不会重复排队） |
| `rag_index_snapshots.uq_rag_snapshots_active_generation` | `status = 'ACTIVE'` | 每个分支**同时只有一代 ACTIVE 索引** |

## 附 B：几处值得记住的约束

| 约束 | 为什么重要 |
|---|---|
| `pull_requests`（github_repo_id, pr_number）唯一 | 同一仓库 PR 编号唯一，Webhook 重放不会造重复 PR |
| `pull_request_versions.uq_pr_version_no`（pull_request_id, version_no） | 版本号在 PR 内唯一；**同一 commit 不重复建版本是靠应用层查询保证的（无 DB 唯一约束）** |
| `merge_execution_records.idempotency_key` 唯一 | 合并是危险动作，必须幂等 |
| `worker_jobs.fencing_token` | 防止旧 worker 在任务被回收后继续写（见 runbook 的租约回收） |
| `rag_index_snapshots`（source_id, branch, index_generation）唯一 | 代际号唯一，配合附 A 保证每分支一个 ACTIVE |
| `code_symbols.uq_code_symbols_item`（source_id, branch_name, index_generation, file_key, start_line） | 同一代同一文件的同一行只能有一个符号；**行区间是符号身份的一部分**（同名方法在不同类/不同行是不同符号） |
| `code_call_edges.uq_code_call_edges_item`（caller_symbol_id, callee_name） | 同一调用点的同一条边不重复 |
| `symbol_glossary.uq_symbol_glossary_term`（project_id, term） | 一个项目里一个标识符只有一个业务说法 |
| `knowledge_queries.query_hash` 唯一 | 同参数查询并发互斥 + 缓存命中（hash 含 CACHE_KEY_VERSION/mode/top_k/detail_level/audience） |
