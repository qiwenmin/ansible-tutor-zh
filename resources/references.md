# 参考资料汇总

学习本教程时推荐的权威与优质资源。
> 中国大陆网络下访问 docs.ansible.com 与 github.com 可能较慢：
> 本教程的实践全部不依赖联网（模块文档可离线 `ansible-doc` 查），
> 具体加速办法见本页“国内镜像与加速”小节。

## 官方文档（最权威）

- **Ansible 官方文档首页**：https://docs.ansible.com/ansible/latest/index.html
  - Getting Started（入门）：https://docs.ansible.com/ansible/latest/getting_started/index.html
  - Playbook 指南（本教程核心参照）：https://docs.ansible.com/ansible/latest/playbook_guide/index.html
  - Inventory 指南：https://docs.ansible.com/ansible/latest/inventory_guide/index.html
  - Vault 指南：https://docs.ansible.com/ansible/latest/vault_guide/index.html
  - 命令行工具参考：https://docs.ansible.com/ansible/latest/command_guide/command_line_tools.html
  - 配置（ansible.cfg 生效顺序、常用默认值）：https://docs.ansible.com/ansible/latest/installation_guide/intro_configuration.html
- **模块索引**（所有内置模块列表）：https://docs.ansible.com/ansible/latest/collections/index.html
  - 常用：`command` / `shell` / `copy` / `template` / `file` / `package` / `service` / `user` / `lineinfile` / `stat` / `uri` / `debug`
- **ansible-doc 速查**：`ansible-doc <模块名>`，如 `ansible-doc copy`，离线可用。

## 官方仓库与示例

- ansible/ansible（源码 + tests 目录里有大量真实用例）：https://github.com/ansible/ansible
- ansible-documentation（文档源文件 rst，可直接对照原文）：https://github.com/ansible/ansible-documentation
- ansible-collections（社区集合，如 community.general）：https://github.com/ansible-collections
  （找具体某个集合的仓库：GitHub 上搜 `ansible-community` 组织，或先查官方文档的 collections_guide 页）

## Galaxy（角色/集合仓库）

- https://galaxy.ansible.com — 生产项目优先复用成熟 role，而不是自己造轮子。

## 生态工具（学完本教程后的下一步）

- **ansible-lint**：playbook/role 静态检查（unit-14 进阶改造已用到）：
  `pipx install ansible-lint` 或 `pip install ansible-lint`，然后 `ansible-lint <目录>`。
- **ansible-navigator**：官方交互式运行器（比裸 ansible-playbook 更好的输出体验）。
- **molecule**：role 的多平台测试框架（进阶，真实项目需要）。
- 以上都不是本教程必学项，先掌握核心再按需引入。

## 优质第三方资源

- **Jeff Geerling 的 Ansible 系列**（业界公认最佳入门之一）：
  - 视频课（付费，含完整示例项目）：https://learn.jeffgeerling.com/courses/ansible-essentials
  - 其 GitHub 大量示例仓库：https://github.com/geerlingguy
- **Ansible 官方 YouTube 频道**：搜索 "Ansible" 官方演示（demo）视频。
- **Red Hat 博客 Ansible 专题**：https://www.ansible.com/blog

## 中文资源

- 中文翻译文档：这类站点更替频繁，本教程不固定推荐某个域名。
  需要中文时用站内搜索（搜 “ansible <主题> 中文”），并**始终回到官方英文文档核对**
- 《Ansible 配置管理实战》等纸质书适合系统性学习，但注意版本时效。

## 国内镜像与加速（中国大陆）

- **PyPI 镜像**（安装 ansible-core 用）：
  - 清华：https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple
  - 阿里云：https://mirrors.aliyun.com/pypi/simple
  - 用法：`pip install -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple ansible-core`
- **docs.ansible.com**：无官方国内镜像。若访问慢，优先用两条**完全不需要联网**的路：
  ① `ansible-doc <模块>` 离线查模块手册（本教程反复强调的随身手册）；
  ② 克隆文档源仓库后本地看 rst（见下方 GitHub 镜像那条的 clone 命令）。
  配代理是可选方案，本教程的所有实践都不依赖访问文档站。
- **GitHub**：访问不稳定时可考虑镜像站（如 gitclone.com 等，注意校验来源可信）；
  克隆 ansible 文档仓库示例：`git clone https://gitclone.com/github.com/ansible/ansible-documentation`。

## 与本教程的对应关系

> 下表的路径已按**当前在线文档的实际目录结构**核对（v0.10.162 做过一次全量校验，
> 均返回 200）。Ansible 文档改版时会移动路径，若某天链接失效，用站内搜索
> （`site:docs.ansible.com <关键词>`）或 `ansible-doc` 离线查更稳妥。

| 本教程单元 | 推荐官方文档章节（完整 URL 前缀：https://docs.ansible.com/ansible/latest/ ） |
|-----------|----------------|
| unit-00 环境搭建 | installation_guide/intro_installation |
| unit-00/13 配置 | installation_guide/intro_configuration（`ansible.cfg` 生效顺序） |
| unit-01 概念 | index（首页概览）+ tips_tricks/index |
| unit-02 inventory | inventory_guide/index |
| unit-03 ad-hoc | command_guide/intro_adhoc（另有 command_guide/cheatsheet） |
| unit-04 playbook 入门 | playbook_guide/playbooks_intro |
| unit-05 变量 | playbook_guide/playbooks_variables |
| unit-06 facts | playbook_guide/playbooks_vars_facts |
| unit-07 条件 | playbook_guide/playbooks_conditionals |
| unit-08 循环 | playbook_guide/playbooks_loops |
| unit-09 handlers | playbook_guide/playbooks_handlers |
| unit-10 模板 | playbook_guide/playbooks_templating |
| unit-11 roles | playbook_guide/playbooks_reuse_roles |
| unit-12 vault | vault_guide/vault |
| unit-13 调试 | playbook_guide/playbooks_startnstep, playbooks_debugger |
| unit-13 错误处理 | playbook_guide/playbooks_blocks, playbooks_error_handling |
| unit-13 tags | playbook_guide/playbooks_tags |
| unit-14 综合 | 上面全部章节的整合运用 |

### 延伸章节（本教程刻意没展开，进阶时再看）

官方 playbook_guide 下还有这些页，都是本教程**有意收窄范围**没讲的主题——
等你真需要时按名字去找即可（都在 `playbook_guide/` 下）：

| 主题 | 页面 | 为什么本教程没讲 |
|------|------|-----------------|
| 提权 | `playbooks_privilege_escalation` | 本教程全部本机回环、不涉 root，讲 become 会误导 |
| 委托与本地执行 | `playbooks_delegation` | 单机场景用不上 |
| 异步与轮询 | `playbooks_async` | 属于"长时间任务"进阶话题 |
| 交互提示 | `playbooks_prompts` | 与 CI 自动化目标相反 |
| 执行策略 | `playbooks_strategies` | 多机编排才需要 |
| lookup 插件 | `playbooks_lookups` | 见下方说明 |
| 模板未定义处理 | `playbooks_templating_undef` | unit-05/10 的 `default()` 过滤器已够日常用 |
| 变量校验 | `playbooks_variables_validation` | 需要 `ansible-core` 2.11+ 的 validate 模块，属团队规范话题 |
| 敏感信息屏蔽 | `playbooks_secret_masking` | unit-12 的 `no_log` 是最常用的一种 |

> **关于 `lookup`**：本教程**有意不教** `lookup`（如 `lookup('file', ...)`、
> `lookup('env', ...)`）。原因是它会打破"模板/变量都在 inventory 与仓库里"的边界，
> 让配置的来源变得隐蔽，是团队协作里的常见事故源。等你明确需要"读控制机本地文件/环境变量"
> 时再学，并优先想清楚是否该改用 `vars_files` / `-e` 这类显式来源。