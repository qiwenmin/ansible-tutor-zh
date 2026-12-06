# Unit 11 · Roles：项目结构化的标准答案

> - **预计时长**：25 分钟（本教程信息量最大的单元，可拆两次学）
> - **前置要求**：Unit 04、05、09、10 完成
> - **学习目标**：
>   1. 理解 role 要解决的痛点（playbook 膨胀、无法复用）
>   2. 掌握 role 的标准目录结构与各目录的加载约定
>   3. 会写一个最小可用 role 并在 playbook 中引用
>   4. 理解 role 变量（defaults）与覆盖关系

---

## 1. 知识：为什么需要 Role

单文件 playbook 的膨胀路径你一定似曾相识：

```text
hello.yml (50 行) → deploy.yml (300 行) → 三个项目共享一半任务 →
复制粘贴 → 修复 bug 要改三处 → 没人敢动
```

**Role = 把"一类机器的完整配置"打包成标准目录结构**，可被多个 playbook 引用、可跨项目复用、社区还有海量现成 role（Galaxy）。

### 标准目录结构（本单元只学最小集）

```text
roles/
└── webserver/                 # role 名
    ├── tasks/
    │   └── main.yml           # 入口任务文件（必须叫 main.yml）
    ├── defaults/
    │   └── main.yml           # 默认变量（优先级最低，最常被覆盖）
    ├── vars/
    │   └── main.yml           # role 变量（优先级高于 defaults，少用）
    ├── templates/             # Jinja2 模板放这里
    │   └── app.conf.j2
    ├── files/                 # 静态文件放这里（copy 模块的 src 相对此目录）
    ├── handlers/
    │   └── main.yml           # handlers 定义
    ├── meta/
    │   └── main.yml           # 元数据/依赖（延伸阅读）
    └── README.md              # role 文档（习惯）
```

**约定优于配置**：`tasks/main.yml` 是入口；`templates/`、`files/`、`handlers/main.yml`、`defaults/main.yml` 按名字自动被识别，无需 import。

### 引用 role

```yaml
# site.yml（本教程 lab 用 workstations 组；这里用 webservers 演示通用形态，
#          它是 unit-02 教学清单里的组名——本单元的清单里没有这个组，别直接照抄运行）
- hosts: webservers
  roles:
    - webserver                 # 按顺序执行 role 的 tasks
    - role: common
      vars:                     # 引用时可传变量，覆盖 role 默认值
        common_pkg: htop
```

### 变量优先级中的 role 位置（接 unit-05）

沿用 unit-05 的"最常撞车三组"口径，只看与 role 相关的两条：

| 比较 | 含义 |
|------|------|
| `role vars`（`vars/main.yml`） > `group_vars` / `host_vars` | role 作者硬性钉死的值，**会覆盖环境配置**，所以只在"这个值不该被改"时用 |
| `-e` / `group_vars` / `host_vars` > `role defaults`（`defaults/main.yml`） | defaults 是最低一档，设计上等着被覆盖 |

一句话：**通用 role 把变量全放 `defaults`，让使用方去覆盖**；只有确实"不该被改"的才放 `role vars`。

**设计意图**：role 的 `defaults/main.yml` 是"作者给的使用契约"——用的人通过 inventory/group_vars 覆盖它，而不是改 role 源码。这就是为什么写通用 role 时变量全放 defaults。

> **给全栈工程师的类比**：role ≈ 一个 npm 包 / monorepo workspace：
> `defaults` ≈ 包的默认配置（可被调用方覆盖），`tasks/main.yml` ≈ 包的入口，
> Galaxy ≈ npm registry。

## 2. 实践

```bash
cd units/unit-11-roles/lab

# 1. 查看结构
tree roles/ 2>/dev/null || find roles -type f | sort

# 2. 运行引用了 role 的 playbook
ansible-playbook -i inventory.yml site.yml

# 3. 用 -e 覆盖 role 默认变量（defaults 优先级最低，-e 最高）
ansible-playbook -i inventory.yml site.yml -e "app_port=9999"
cat /tmp/lab11/app.conf | head -5

# 4. 只跑 role 中标记了 tag 的任务（tags 写法见 unit-13）
ansible-playbook -i inventory.yml site.yml --tags config
```

> 注意：lab 里 `handlers/main.yml` 已经存在（模板变化时打印 reload 信息），
> 所以练习 2 不是“从零创建”，而是“读懂并验证它”——见下方练习说明。

逐文件阅读 `roles/webserver/` 下每个文件，对照上面的结构表理解"约定"。

### 延伸阅读：tasks 拆分与 meta 依赖

真实 role 的 tasks 往往很多，`tasks/main.yml` 常用 `include_tasks` 按主题拆分
（unit-14 的 lab 就是这么做的）：

```yaml
# roles/webapp/tasks/main.yml
- name: 目录结构
  ansible.builtin.include_tasks: dirs.yml
- name: 应用配置
  ansible.builtin.include_tasks: config.yml
```

role 间依赖用 `meta/main.yml` 声明（被依赖的 role 先执行）：

```yaml
# roles/webapp/meta/main.yml
dependencies:
  - role: common
```

> 简单项目的 role 列表顺序 + 注释就能胜任；依赖关系复杂时才上 meta。

## 3. 常见坑

1. **roles 目录位置**：playbook 同级的 `roles/` 会被自动查找；也可以用 `-r/roles/path` 指定或用 `collections/` 机制（团队大项目用 Galaxy collections）。
2. **`tasks/main.yml` 文件名错** → `no file named main.yml` 报错。
3. **role 里引用 `templates/xxx.j2`**：路径相对于 role 的 templates 目录，写文件名即可，不要写全路径。
4. **`defaults` vs `vars` 混用**：可覆盖的"用户配置"放 defaults；role 内部固定逻辑值放 vars（或干脆写死在 task 里）。
5. **role 之间隐式依赖**：A role 用了 B role 创建的目录但没声明依赖 → 换机器/换顺序就坏。用 `meta/main.yml` 的 `dependencies` 或调整 roles 列表顺序并写注释。
6. **role 名字与目录名不一致**：`roles:` 里写的是目录名（不是 role 的内部标题）；
   从 Galaxy 拉的 role 目录常带 `名称-version` 后缀，`roles:` 要写完整目录名。

## 4. 练习

1. 运行 `site.yml` 三次：默认、`-e app_port=9999`、改 `group_vars/workstations.yml` 里的 `app_port` 后运行。比较三次 `/tmp/lab11/app.conf` 的端口，排出变量来源优先级。
2. lab 已提供 `handlers/main.yml` 并在 template task 上挂了 `notify`。
   你的任务：① 连跑两次 `site.yml`，观察第二次 handler 不触发；
   ② 用 `-e "app_port=7777"` 触发一次变化，确认 handler 执行；
   ③ 然后自己给 role 新增一个 handler（如 `warn-port`，当端口不是 8080 时打印警告的 debug），
   挂在模板任务上验证——把 unit-09 的知识在 role 环境里用活。
3. 思考题：什么信号表明"该把一段 tasks 抽成 role 了"？（至少说出两个。）

> 练习 1 的提示：想看到 role 的 `defaults` 真正生效，最干净的办法是临时注释掉
> `group_vars/workstations.yml` 里的 `app_port`（跑完再改回来），而不是去改 role 源码。

<details markdown="block">
<summary>参考答案</summary>

1. 默认 → defaults 的值（但注意：group_vars/workstations.yml 已把 app_port 设为 8080，
   它优先级高于 defaults，所以默认运行也是 8080——想看到 defaults 生效，
   需临时注释掉 group_vars 里的 app_port）；`-e` → 最高优先级 9999；
   group_vars → 高于 defaults 低于 -e。
2. ① 第二次全部 ok、无 RUNNING HANDLER 段；② 模板内容变了 → changed → handler 执行；
   ③ 新 handler 名字与 notify 逐字符一致即可触发。
3. 信号包括：① 第二个 playbook 开始复制粘贴这段 tasks；② tasks 超过 \~100 行、需要分主题阅读；③ 这段逻辑需要带自己的变量契约/模板/文件；④ 想发布给其他团队/项目用（此时进一步考虑打包成 Galaxy collection）。

</details>

---

**下一站**：[Unit 12 · Vault 与密钥管理：不要明文提交密码](../unit-12-vault/README.md)