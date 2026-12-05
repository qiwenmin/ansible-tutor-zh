# 参考资料汇总

学习本教程时推荐的权威与优质资源（中国大陆网络环境下访问 docs.ansible.com 与 github.com 可能较慢，建议配置代理）。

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

## 优质第三方资源

- **Jeff Geerling 的 Ansible 系列**（业界公认最佳入门之一）：
  - 视频课（付费，含完整示例项目）：https://learn.jeffgeerling.com/courses/ansible-essentials
  - 其 GitHub 大量示例仓库：https://github.com/geerlingguy
- **Ansible 官方 YouTube 频道**：搜索 "Ansible" 官方演示（demo）视频。
- **Red Hat 博客 Ansible 专题**：https://www.ansible.com/blog

## 中文资源

- Ansible 中文社区翻译文档（版本可能滞后，以官方为准）：https://ansibleCN.org（可用性随时间变化）
- 《Ansible 配置管理实战》等纸质书适合系统性学习，但注意版本时效。

## 与本教程的对应关系

| 本教程单元 | 推荐官方文档章节 |
|-----------|----------------|
| unit-02 inventory | inventory_guide/intro_inventory |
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