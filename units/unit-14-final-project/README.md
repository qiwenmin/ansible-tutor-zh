# Unit 14 · 综合实战：一套 Web 服务器的完整初始化

> - **预计时长**：30 分钟
> - **前置要求**：Unit 00 \~ 13 全部完成
> - **学习目标**：把前 13 个单元的技能整合成一个"生产形状"的小项目：
> - inventory + group_vars + role + 模板 + handlers + tags + 幂等验证

---

## 1. 项目目标

构建一个 `webapp` role 的完整版本，对本机（模拟服务器）完成：

1. 创建应用目录结构（bin/conf/logs/data，全部在 `base_dir` 下，默认 `/tmp/lab14`）
2. 按环境渲染 `app.conf`（模板 + 条件 + 循环）
3. 部署一个 systemd 风格的"启动脚本"占位（模拟服务管理）
4. 配置变化时触发 handler "重启服务"
5. 支持 `--tags` 分阶段执行、`--check` 干跑
6. 最终验证：**连跑两次，第二次 changed=0**

## 2. 项目结构（lab/ 下）

```text
lab/
├── inventory.yml              # mybox（local 连接）
├── group_vars/
│   └── workstations.yml       # 环境参数（可被 -e 覆盖）
├── site.yml                   # 入口 playbook
└── roles/
    └── webapp/
        ├── defaults/main.yml  # 变量契约
        ├── tasks/main.yml     # 入口（include 分主题文件）
        ├── tasks/dirs.yml     # 目录
        ├── tasks/config.yml   # 配置渲染
        ├── tasks/service.yml  # "服务"部署
        ├── handlers/main.yml
        └── templates/
            ├── app.conf.j2
            └── start-app.sh.j2
```

> 注意 tasks 拆分成了 dirs/config/service 三个文件——真实项目就该这样，
> `main.yml` 用 `ansible.builtin.include_tasks` 串起来（unit-11 延伸阅读的内容，这里直接用到）。

## 3. 实战步骤

> **注意**：`service.yml` 里的 pid 文件任务故意含时间戳（每次都会 changed）——
> 这是留给你用 unit-13 的 `changed_when`/内容稳定化技能去修的"讨论点"。
> 验收步骤 2 之前请先修掉它（提示：两种修法都行——去掉内容里的时间戳，
> 或用 `changed_when` 如实表达“只有文件新建/内容变了才算变更”）。

```bash
cd units/unit-14-final-project/lab

# 步骤 1：先读懂结构，跑一遍默认配置
ansible-playbook -i inventory.yml site.yml

# 步骤 2：幂等验证（本项目的"验收标准"）
ansible-playbook -i inventory.yml site.yml
# 第二次必须 changed=0（handler 不触发、所有 task ok）
# ⚠️ 前提：先按上方提示修好 pid 文件任务的时间戳问题，
#    否则它每次运行都会 changed，验收永远不过

# 步骤 3：模拟“改配置上线”：换环境变量再跑
ansible-playbook -i inventory.yml site.yml -e "app_env=production app_port=9090"
cat /tmp/lab14/conf/app.conf        # 注意：配置文件在 base_dir/conf/ 下

# 步骤 4：分阶段执行
ansible-playbook -i inventory.yml site.yml --tags config     # 只更新配置
ansible-playbook -i inventory.yml site.yml --tags service    # 只动服务

# 步骤 5：干跑审查
ansible-playbook -i inventory.yml site.yml --check --diff -e "app_env=staging"

# 步骤 6：清理
rm -rf /tmp/lab14
```

## 4. 验收清单

- [ ] 步骤 2 第二次运行 `changed=0`
- [ ] 步骤 3 后 `/tmp/lab14/conf/app.conf` 中 `env = production`、`port = 9090`，
      且 **去掉了** development 分支的 `log_level = debug`、出现了 `log_level = warn` 与 `ssl = true`
      （模板里用 `app_env != 'development'` 分支控制；`[upstreams]` 段来自 group_vars 的列表循环）
- [ ] 步骤 4 的 `--tags config` 只执行了 config 相关任务。看 TASK 输出时注意：
      三个入口任务 `目录结构` / `应用配置` / `服务部署` 都会出现在 TASK 行里
      （`include_tasks` 这个动作本身不算被 tag 过滤掉），但只有 `应用配置` 下面的
      两个 `渲染…` 子任务真正执行；`创建应用目录` 与 pid/服务检查相关的任务
      都不应执行（它们没打 `config` 标签）。
- [ ] 步骤 5 的 `--diff` 显示了配置差异预览

## 5. 进阶改造（选做）

1. 给 role 加 `meta/main.yml`，声明依赖一个 `common` role（自己建，装个 motd 模板）。
2. 用 `ansible-lint` 检查整个 lab（`pipx install ansible-lint`），修掉所有 warning。
3. 把 `group_vars/workstations.yml` 里的敏感项（比如一个假的 api_token）挪进 vault 文件（unit-12 技能）。
4. 修正 `service.yml` 中 pid 文件的 changed 语义：要么让内容稳定（去掉时间戳），要么用 `changed_when` 如实表达。
5. 写一个 Makefile 封装常用命令：`make deploy`、`make check`、`make lint`。
   形状很简单：先定义变量 `ANSIBLE := ansible-playbook -i inventory.yml site.yml`，
   再让 `deploy` / `check` / `lint` 三个目标各自调用它（`check` 目标加 `--check --diff`）。
   **唯一容易踩的坑**：Makefile 的命令行 **必须以 Tab 开头**，写成空格会报
   `missing separator`——很多编辑器会把 Tab 自动转成空格，改完记得检查。

## 6. 结业自测

1. 为什么步骤 2 的第二次运行 handler 不触发？完整说出链条。
2. 如果这套配置要应用到 50 台真实服务器，你需要改动哪些文件、不需要改动哪些？
3. `--check` 模式下步骤 3 的模板任务会真正写文件吗？为什么你还需要真跑一次？

<details markdown="block">
<summary>参考答案</summary>

1. 模板/复制任务的源内容没变 → 任务结果 ok（非 changed）→ notify 不登记 → handler 队列空 → 不执行。链条：内容一致 → changed=false → 无通知 → 无执行。
2. 改动：inventory（50 台主机清单）、可能新增 group_vars（分环境/分机房）。不改：role 源码、模板、tasks 逻辑、site.yml——这正是"一套代码多套环境"的含义。
3. 不会真写。`--check` 只报告差异。仍然需要真跑一次，是因为干跑模式没覆盖这些副作用：
   **handler 不会执行**（所以"配置改了会不会重启"看不出来）、
   **`command`/`shell` 任务不执行**（依赖它输出的后续任务可能行为不同）、
   带 `validate` 的任务不做校验。详见 [troubleshooting 第 13 类](../../resources/troubleshooting.md)。

</details>

---

🎉 **恭喜！完成本单元即走完了全部教程。**

下一步建议：
- 回看 [README](../../README.md) 的学习路线，把跳过的单元补上；
- 用 [resources/references.md](../../resources/references.md) 深入官方文档对应章节；
- 用 [resources/cheatsheet.md](../../resources/cheatsheet.md) 做一页纸复习；
- 用 [resources/troubleshooting.md](../../resources/troubleshooting.md) 第 12 类把 lab 迁到真实测试机
  （改 inventory 的 ansible_host/ansible_user，去掉 ansible_connection: local），
  跑一遍同样的验收流程；
- 如果你是来 fork/修改本教程的：跑一遍仓库自带的质量工具
  （`tools/validate_lab.py` + `tools/check_links.py`），见 README 的"质量工具"小节。