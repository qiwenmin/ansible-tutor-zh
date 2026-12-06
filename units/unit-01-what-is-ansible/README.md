# Unit 01 · Ansible 是什么：从全栈工程师视角理解

> - **预计时长**：10 分钟（纯概念单元，无动手要求）
> - **前置要求**：无
> - **学习目标**：建立 Ansible 的准确心智模型，知道它擅长什么、不擅长什么，以及和已有工具（shell 脚本、Docker、Terraform、CI/CD）的关系。

---

## 1. 一句话定位

**Ansible = 用声明式 YAML 描述"目标机器的期望状态"，由工具负责把现实变成期望，且可重复执行。**

它属于"配置管理 / 自动运维"工具族，同类还有 Terraform（偏基础设施编排）、Puppet/Chef（偏重、有自己的服务端）、SaltStack。

## 2. 核心概念速览（后面单元逐个展开）

| 概念 | 是什么 | 类比 |
|------|--------|------|
| **Inventory** | 被管理机器的清单（主机、分组、变量） | 服务注册表 / k8s 的 Service 列表 |
| **Module（模块）** | 干具体事的最小单元：装包、拷文件、起服务… | 标准库函数 |
| **Task（任务）** | 调用一个模块 + 参数 | 一次函数调用 |
| **Play（剧本段）** | 一组任务 + 指定作用于哪台（组）机器 | 一个 docker-compose service 的完整定义 |
| **Playbook** | 一个或多个 Play 组成的文件 | docker-compose.yml（声明式的"总图纸"） |
| **Role** | Playbook 的标准化打包复用单元 | npm 包 / monorepo 里的 workspace |
| **Handler** | 被"通知"才执行的任务，通常用于重启服务 | 事件监听器 / 观察者模式 |
| **Fact** | 自动采集的目标机信息（IP、OS、内存…） | `terraform refresh` 读到的远端状态 |
| **Idempotent（幂等）** | 重复执行结果一致，第二次不产生变更 | REST 的 PUT 而非 POST |

## 3. 和 shell 脚本比，解决了什么痛点？

你写过无数 `deploy.sh`，应该遇到过这些痛：

| shell 脚本的痛 | Ansible 的解法 |
|---------------|---------------|
| 命令跑第二遍可能出坏事（重复 append、重复创建用户报错） | 模块设计哲学就是幂等，重复跑安全 |
| 10 台机器要循环 SSH，错误处理自己写 | 天然并发 + 每台机器的独立状态报告 |
| "这脚本只在 CentOS 7 上试过" | `when` 条件按 OS/版本分支，facts 自动感知环境 |
| 密钥、密码硬编码在脚本里 | Vault 加密变量 |
| 没有文档，脚本本身就是（糟糕的）文档 | Playbook 即文档，YAML 可读性接近自然语言 |
| 本地和线上环境各一份脚本，慢慢漂移 | 同一份 Playbook + 不同 inventory/变量 = 环境 |

## 4. Ansible 不擅长什么（诚实清单）

- **复杂应用编排**（服务间依赖、健康检查、回滚）—— 那是 Kubernetes / Helm 的领域；Ansible 管到"把机器准备好、把应用放上去"为止。
- **秒级弹性伸缩** —— 它是推送式（push-based）工具，不是调度器。
- **非 SSH 场景覆盖少** —— Windows 有 winrm 支持但体验一般；网络设备有专门 collection，但生态远小于 Linux。
  （例外：`ansible-pull` 让目标机主动拉取并执行 playbook，适合无法入站的场景，但需额外设计凭据与调度。）
- **高频变更的核心业务逻辑** —— 运维工具不该卷进业务代码仓库的每日发布。

**经验法则**：机器/系统层、部署 glue 层、批量的例行运维（证书、备份、补丁、账号）用 Ansible；应用运行时交给容器平台。

## 5. 在 CI/CD 中的位置

全栈团队最常见的两种用法：

1. **环境供给**：CI 里 `ansible-playbook -i inventory/staging.yml provision.yml`，把测试环境拉起来再跑集成测试。
2. **应用部署**：构建产物推到制品库后，用 Ansible 把产物分发到各机器、改配置、handler 触发 reload。

在 CI 里跑 Ansible，有几个和写本地脚本不一样的地方值得先知道：

| 关注点 | 建议 | 对应章节 |
|--------|------|---------|
| 凭据（SSH key、Vault 密码） | 用 CI 的 secret 注入（`--vault-password-file` 指向流水线生成的临时文件），不要写进仓库 | unit-12 |
| 反复跑同一个 Playbook | 依赖幂等才敢重试，否则一次失败就得手工清理 | unit-13 |
| 日志太长看不清 | 默认只打印任务名不打印结果，排查时加 `-v` / `-vvv` | unit-13 调试工具箱 |
| 只想跑一部分 | 用 `--tags` / `--skip-tags` 让"只改配置"的流水线不重装依赖 | unit-13 知识 III |
| 想先看看会改什么 | `--check --diff` 干跑审查；注意它不是绝对无副作用（见 cheatsheet） | unit-13 知识 III |
| 连不上/报错看不懂 | 按报错关键词查速查表，别从头读日志 | troubleshooting（14 类） |

## 6. 自测

1. 用你自己的话解释"幂等"，并举一个 shell 脚本里不幂等的真实例子。
2. Playbook 和 Play 是什么关系？
3. 你的团队要"给 50 台 Linux 机器统一下发 SSH 加固配置"，这适合 Ansible 吗？为什么？

<details markdown="block">
<summary>参考答案</summary>

1. 幂等 = 执行 N 次和执行 1 次效果相同。典型反例：`echo "xxx" >> /etc/hosts` 每跑一次追加一行；`useradd deploy` 第二次报错；`sed -i` 反复替换可能改坏已改过的内容。
2. Playbook 是文件；一个 Playbook 由一个或多个 Play 组成，每个 Play 指定"作用对象（主机/组）+ 要做的任务列表"。
3. 适合。这正是配置管理的典型场景：一份声明式配置、批量执行、可重复、每台机器有独立结果报告；配合 Vault 管理凭据、配合 handler 触发 sshd reload。

</details>

---

**下一站**：[Unit 02 · Inventory：目标机器清单](../unit-02-inventory/README.md)