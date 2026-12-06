# Unit 00 · 学习环境与快速体验

> - **预计时长**：15 分钟
> - **前置要求**：一台 Linux/macOS 开发机，有 Python 3（建议 3.10+）
> - **学习目标**：
>   1. 安装 ansible-core
>   2. 验证安装成功
>   3. 体验一条 10 秒就能跑通的自动化命令，建立直观感受

---

## 1. 知识：Ansible 的运行形态

Ansible 是一个 **纯 Python 客户端工具**（不像 Jenkins 需要服务端），架构上有三个关键点：

1. **控制节点（你现在的机器）**：安装 ansible-core，Playbook 从这里发起。
2. **被管理节点（目标机器）**：**不需要安装任何 Ansible 软件**，只需要能 SSH 连上（Python 除外，现代 Linux 发行版自带）。
3. **通信方式**：通过 SSH 把 Python 模块推送到目标机执行，然后收回结果——没有 agent、没有常驻进程。
   （本教程用 `local` 连接方式跳过 SSH，原理相同，见下文。）

> **给全栈工程师的类比**：Ansible 控制节点像 `kubectl`（一个二进制，管理远端集群）；
> 被管理节点不需要 agent，像 Serverless——你只管声明要什么，执行细节被托管了。

本教程的所有实践都在 **本机回环** 完成（`connection: local`），所以你现在这台机器既是控制节点也是被管理节点。以后学完概念，同样的 Playbook 指向真实服务器即可。

## 2. 实践：安装

> **路径约定**：本教程所有命令中的相对路径（如 `cd lab`、`-i inventory.yml`）
> 都相对于 **当前单元的 lab/ 目录**（unit-00 除外，它的脚本直接在 lab/ 下；
> unit-03 是纯 ad-hoc，没有 lab 目录，命令任意目录可跑）。
> 每个单元实践小节的开头会给出进入命令。

推荐用 pipx（隔离环境，全栈工程师熟悉的方式）：

```bash
# 方式 A：pipx（推荐）
pipx install ansible-core

# 方式 B：venv
python3 -m venv ~/.venvs/ansible
~/.venvs/ansible/bin/pip install ansible-core

# 方式 C：系统包管理器（版本可能偏旧）
# Ubuntu/Debian: sudo apt install ansible
# Fedora: sudo dnf install ansible-core
# macOS: brew install ansible
```

验证安装：

```bash
ansible --version
# 应看到: ansible [core 2.x.x] ... python version = 3.x ...

# 查看当前生效的配置来源（以后排查"配置为什么没生效"用）
ansible-config dump --only-changed
```

运行本单元下的环境检查脚本（逐项打印 ✅/❌）：

```bash
cd units/unit-00-setup/lab
bash check_env.sh
```

脚本检查 5 项：python3 版本、`ansible`、`ansible-playbook`、localhost 连通、pyyaml。
**前 4 项** 是学本教程的前提；**pyyaml** 只在你想跑仓库自带的校验工具时才需要
（见 [README 的质量工具小节](../../README.md)），它没通过不影响你继续学习。

如果你是在 **没有安装 Ansible 的机器上先读教程**（比如先通读讲义、之后再搭环境），
脚本会在前 4 项报 ❌——这是预期行为，不影响阅读后面的单元。

## 3. 实践：10 秒体验

不用写任何文件，直接在命令行体验"自动化"：

```bash
# 对本机执行一条命令（-c local 表示不经过 SSH）
ansible localhost -m command -a "uptime" -c local

# 输出是一坨 JSON —— 这就是 Ansible 的返回结构
```

看懂输出里的这几个字段：

- `changed: true/false` —— 这次执行是否 **改变了系统状态**（Ansible 核心概念，unit-13 深入）
- `stdout` —— 命令的标准输出
- `rc` —— 退出码（0 = 成功）

## 4. 常见问题

| 问题 | 解决 |
|------|------|
| `ansible: command not found` | 检查 pipx 的 bin 目录是否在 PATH：`pipx ensurepath` |
| 公司网络装不上 | 配置 pip 镜像源，或从内网 PyPI 安装 |
| 提示缺少 `sshpass` 等 | 本教程用 local connection，不需要；真用 SSH 时再装 |
| 中国大陆网络下载慢 | pip 配置国内镜像（清华/阿里云），见 [references 的国内镜像小节](../../resources/references.md) |

## 5. 自测

1. Ansible 需要在被管理节点上安装 agent 吗？为什么？
2. `ansible --version` 显示的 python version 和 `python3 --version` 不一致要紧吗？
3. ad-hoc 输出中 `changed: false` 意味着什么？

<details markdown="block">
<summary>参考答案</summary>

1. 不需要。Ansible 通过 SSH（或 local connection）推送 Python 代码执行，目标机只需系统自带的 Python 解释器。
2. 不要紧。`ansible --version` 里的 `python version` 指的是 **控制节点上运行 ansible 命令的那个解释器**
   （用 pipx/venv 安装时通常就是那个隔离环境的解释器），它只需要满足 ansible-core 的版本要求；
   而 **被管理节点** 用的是它自己的解释器（本教程的 local 连接下就是同一个）。
3. 本次执行没有改变目标系统状态——"幂等"的直接体现（unit-13 会展开）。

</details>

---

**下一站**：[Unit 01 · Ansible 是什么：从全栈工程师视角理解](../unit-01-what-is-ansible/README.md)