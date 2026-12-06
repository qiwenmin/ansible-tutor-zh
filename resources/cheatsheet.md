# Ansible 速记卡（30 秒复习版）

> 一页纸复习全部 15 个单元的核心。适合通勤时扫一遍。
> 路径约定：命令均在对应单元的 `lab/` 目录下执行。

## 命令形态

> 尖括号是占位符（不可直接执行），故标为 text。

```text
ansible <主机/组> -m <模块> -a "<参数>"     # ad-hoc 单任务
ansible-playbook -i <清单> <playbook.yml>   # 执行剧本
ansible-inventory -i <清单> --graph         # 查看清单结构
ansible-inventory -i <清单> --host <主机>   # 看该主机最终变量（仅清单层，不含 playbook vars）
ansible-doc <模块>                          # 模块手册（离线）
```

## 心智模型

| 概念 | 一句话 |
|------|--------|
| Inventory | 作用在哪些机器上（服务注册表） |
| Task | 一次模块调用（函数调用） |
| Play | 主机范围 + 任务列表 |
| Playbook | Play 的容器（docker-compose.yml） |
| Role | 标准化打包复用（npm 包） |
| Handler | changed 才触发的事件监听器 |
| Fact | 自动采集的目标机信息 |
| 幂等 | 跑 N 次 = 跑 1 次 |

## 变量优先级（最常撞车三组）

> 与 unit-05 第 1 节、unit-11 的 role 优先级表用的是同一套口径。

```text
-e  >  host_vars/group_vars  >  role defaults
task vars  >  play vars
role vars  >  group_vars/host_vars
```

边界两条：`group_vars/all` < `group_vars/<组>`；同名变量 `host_vars` > `group_vars`。

## facts 常用字段

> 下面是字段名清单（不是 YAML），用文本格式标注以便速查。

```text
ansible_os_family              # Debian / RedHat / MacOS（跨发行版判断首选）
ansible_memtotal_mb            # 内存 MB（字符串，比较前 | int）
ansible_default_ipv4.address   # 默认网卡 IP
ansible_processor_vcpus        # CPU 核数（模板里按核数拉 worker 用）
```

> 字段名随平台变化，写 Playbook 前先 `ansible <主机> -m setup` 实测，不要背。

## 高频模块

> 签名速查（`→` 后面是取结果的提示），不是可直接粘贴的 Playbook。

```text
ansible.builtin.file:     {path: ..., state: directory|absent|touch, mode: "0755"}
ansible.builtin.copy:     {content/dest 或 src/dest, mode: "0644"}  # 静态；content 与 src 二选一
ansible.builtin.template: {src: x.j2, dest: ...}                     # Jinja2 渲染
ansible.builtin.package:  {name: nginx, state: present}              # 装包
ansible.builtin.service:  {name: nginx, state: started|reloaded}
ansible.builtin.debug:    {msg: "..."}                               # 打印
ansible.builtin.stat:     {path: ...}  → register 后 .stat.exists
ansible.builtin.slurp:    {src: ...}   → 读回文件内容（base64，用 b64decode）
ansible.builtin.lineinfile: {path: ..., line: "...", state: present}  # 确保某行存在（幂等）
```

## when / loop 语法对比

```yaml
# 注意：task 级关键字的速查，不是完整 YAML 文档
- name: 只在生产环境执行
  ansible.builtin.debug:
    msg: ok
  when: env_name == "prod"      # 不要 {{ }}
  loop: "{{ items }}"           # 要 Jinja2 表达式（loop: [a, b, c] 也可直接列表）
  loop_control:
    label: "{{ item.name }}"    # 压缩日志
```

## Handler 链条

```text
task changed=true → notify 登记 → play 末尾统一执行（去重）
task ok（无变化）→ 不登记 → 不执行
task 被 when 跳过 → 不登记 → 不执行
```

## Role 目录约定

```text
roles/<name>/
├── tasks/main.yml       # 入口（必须）
├── defaults/main.yml    # 默认变量（优先级最低，可被覆盖）
├── vars/main.yml        # role 变量（高于 defaults，也高于 group_vars：会覆盖环境配置）
├── templates/           # *.j2 模板
├── files/               # 静态文件
├── handlers/main.yml    # 处理器
└── meta/main.yml        # 依赖声明（可选）
```

引用：site.yml 里 `roles: [webserver]`；约定优于配置，目录名即魔法。

tasks 多时按主题拆分，main.yml 里串起来（unit-11/14 的做法）：

```yaml
# tasks/main.yml：按主题拆分后串起来
- name: 目录结构
  ansible.builtin.include_tasks: dirs.yml
  tags: [webapp, dirs]
- name: 应用配置
  ansible.builtin.include_tasks: config.yml
```

> `include_tasks` 是运行时展开（可配合循环/条件），`import_tasks` 是解析期静态展开。
> 初学用 include_tasks 即可，遇到"需要静态分析 tags/handlers"的场景再换 import。

## 错误处理

```yaml
# 三个关键字都是同一个 task 列表项下的兄弟键
- block:
    - ansible.builtin.command: /opt/risky.sh   # try
  rescue:
    - ansible.builtin.debug: {msg: 执行回滚}    # catch（可用 ansible_failed_task）
  always:
    - ansible.builtin.debug: {msg: 总是执行}    # finally
```

前置校验不通过就主动中断：`ansible.builtin.fail` + `when`；
`ignore_errors: true` 只是跳过失败继续，能用 block/rescue 就别用它。

## 干跑与差异预览

```bash
ansible-playbook -i inventory.yml site.yml --check --diff   # 只报告将发生什么
```

要点：
- `command`/`shell` 任务在干跑下 **不执行**——依赖它 `register` 输出的后续任务会拿到空结果；
- handler 在干跑模式下 **不会执行**，所以 `--check` 看不出"配置变了会不会重启"；
- 带 `validate` 的任务不做校验（校验要真的写文件才能跑）；
- 与 `--diff` 同用才能看到配置差异的具体内容；
- 若任务带 `no_log`，`--diff` 对它无效（unit-12 常见坑）；
- 结论：`--check --diff` 审查的是 **意图**，不能替代真跑一次。
  详见 [troubleshooting 第 13 类](troubleshooting.md)。

## 调试工具箱

> 下面只是 **选项速查**（贴回命令时要接在 `ansible-playbook site.yml` 后面）。

```text
--check --diff              # 干跑 + 差异预览
--step                      # 逐任务确认
--start-at-task="任务名"     # 从某任务续跑（注意：会跳过前面的 notify）
--list-tasks                # 只列任务不执行
-v / -vvvv                  # 详细度
```

## tags 选择执行

```yaml
- name: 渲染配置
  ansible.builtin.template:
    src: app.conf.j2
    dest: /etc/app/app.conf
  tags: [webapp, config]    # 命中任一 tag 即执行
```

```bash
ansible-playbook site.yml --tags config        # 只跑 config
ansible-playbook site.yml --skip-tags debug    # 排除 debug
```

## Vault

```bash
ansible-vault encrypt secrets.yml      # 加密（decrypt/view/edit/rekey 同名子命令）
ansible-playbook site.yml --ask-vault-pass
ansible-playbook site.yml --vault-password-file ./vault_pass.txt   # CI 用
ansible-playbook site.yml --vault-id dev@~/.vault_pass             # 多密码源（按 label 区分环境）
```

约定：密文文件（如 `group_vars/all/vault.yml`）可入库；密码文件绝不入库；
敏感变量与明文配置分文件存放（unit-12 练习 3）。

## 铁律

1. 能用状态模块就不用 command/shell；用了就声明 changed_when/failed_when。
2. when 里不写 `{{ }}`；msg 里写。
3. notify 与 handler 名字逐字符一致。
4. 永远显式 `-i` 指定清单。
5. 密钥进 vault，不进 git；`no_log: true` 防日志泄漏。
6. 每次部署后看 PLAY RECAP：盯 failed 和 unreachable。