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
  - Command Line Tool 参考：https://docs.ansible.com/ansible/latest/command_line_tools_for_ansible.html
- **模块索引**（所有内置模块列表）：https://docs.ansible.com/ansible/latest/collections/index.html
  - 常用：`command` / `shell` / `copy` / `template` / `file` / `package` / `service` / `user` / `lineinfile` / `stat` / `uri` / `debug`
- **ansible-doc 速查**：`ansible-doc <模块名>`，如 `ansible-doc copy`，离线可用。

## 官方仓库与示例

- ansible/ansible（源码 + tests 目录里有大量真实用例）：https://github.com/ansible/ansible
- ansible-documentation（文档源文件 rst，可直接对照原文）：https://github.com/ansible/ansible-documentation
- ansible-community（社区集合，如 community.general）：https://github.com/ansible-collections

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

- Ansible 中文社区翻译文档（版本可能滞后，以官方为准）：https://ansibleCN.org（可用性随时间变化）
- 《Ansible 配置管理实战》等纸质书适合系统性学习，但注意版本时效。

## 国内镜像与加速（中国大陆）

- **PyPI 镜像**（安装 ansible-core 用）：
  - 清华：https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple
  - 阿里云：https://mirrors.aliyun.com/pypi/simple
  - 用法：`pip install -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple ansible-core`
- **docs.ansible.com**：无官方国内镜像，访问慢时可配代理；
  应急时可用 `ansible-doc <模块>` 离线查文档（本教程反复强调的随身手册）。
- **GitHub**：访问不稳定时可考虑镜像站（如 gitclone.com 等，注意校验来源可信）；
  克隆 ansible 文档仓库示例：`git clone https://gitclone.com/github.com/ansible/ansible-documentation`。

## 与本教程的对应关系

| 本教程单元 | 推荐官方文档章节 |
|-----------|----------------|
| unit-00 环境搭建 | intro/gettingstarted（install_guide/installation） |
| unit-01 概念 | intro/ansible_core / intro/intro_network_infrastructure |
| unit-02 inventory | inventory_guide/intro_inventory |
| unit-03 ad-hoc | intro/adhoc_commands |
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