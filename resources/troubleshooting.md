# 常见报错速查表

按"你在输出里看到的关键词"组织。Ansible 的报错信息通常比较啰嗦，抓关键词即可定位。

> 共 14 类：1\~11 是 **执行中报错**，12 是 **从本机 lab 迁到真实服务器**，
> 13\~14 是 **干跑与选择性执行带来的"假故障"**（看起来像 bug，其实是预期行为）。

---

## 1. `Could not match supplied host pattern` / `provided hosts list is empty`

**原因**：`hosts:` 写的组/主机在 inventory 里不存在，或忘了 `-i` 指定清单。
**修法**：
- `ansible-inventory -i <清单> --graph` 看清单到底解析出了什么；
- 检查组名拼写、YAML 清单是否有 `all:` 根节点；
- 注意本教程的主机别名是 `mybox`（组 `workstations`），不是 localhost。
- 真实报错形如：`[WARNING]: Could not match supplied host pattern, ignoring: prod`，
  后面紧跟 `provided hosts list is empty, only localhost is available`。

## 2. `Syntax Error while loading YAML` / `mapping values are not allowed here`

**原因**：缩进错误、Tab 字符、冒号后漏空格。
**修法**：
- 报错会给出文件与行号；
- 编辑器开启"显示空白字符"，YAML 只用空格缩进；
- 值以 `{`、`[`、`*`、`%` 开头时必须加引号。

## 3. `'xxx' is not a module / couldn't resolve module action`

**原因**：模块名拼错，或该模块不在 ansible-core 里（属于某个 collection）。
**修法**：
- `ansible-doc -l | grep xxx` 确认模块存在；
- collection 模块要写全名（如 `community.general.xxx`）并安装对应 collection：
  `ansible-galaxy collection install community.general`。

## 4. `The task includes an option with an undefined variable`

**原因**：变量没定义、拼错、或定义位置的作用域覆盖不到（task vars 不跨 task）。
**修法**：
- 用 `ansible-inventory -i <清单> --host <主机>` 看该主机最终生效的变量；
- 可能不存在的变量用 `| default(...)` 兜底，或先 `is defined` 判断（unit-05 引用语法、unit-07 条件判断）。

## 5. `Attempting to decrypt but no vault secrets found`

**原因**：执行带 vault 加密文件的 playbook 时没提供 vault 密码（unit-12）。
**修法**：
- 加 `--ask-vault-pass`（交互）或 `--vault-password-file <文件>`；
- CI 环境没有 tty，必须用文件/环境变量方式。

## 6. `Failed to connect / UNREACHABLE`

**原因**：SSH 连不上目标机（网络、密钥、用户、主机名错）。
**修法**：
- 先手动 `ssh <用户>@<主机>` 排除 Ansible 因素；
- 检查 inventory 里 `ansible_host` / `ansible_user` / `ansible_port`；
- 本教程的 lab 全部用 `ansible_connection: local`，不会出现这个问题——
  如果你在自己加机器时遇到，说明连接配置还没对。

## 7. `Using a variable while the value looks like a string but ...` / 比较行为诡异

**原因**：数字与字符串类型混淆（facts 或 vars 读进来是字符串）。
**修法**：显式转换 `| int` / `| bool`，例如 `when: mem_mb | int > 4096`。

## 8. playbook 卡住不动 / 循环巨慢

**原因**：目标机响应慢、SSH 超时、或循环项太多每个都是独立 task。
**修法**：
- `ansible-playbook ... -vvvv` 看卡在哪一步；
- SSH 层：`ansible.cfg` 里调 `timeout`，启用 `pipelining = True`；
- 大规模并发：`forks = 20`（ansible.cfg）；
- 循环本身慢：考虑模块级批量参数或拆策略。

## 9. `changed` 数字不符合预期

**原因**：用了 command/shell 但没声明语义；或模板/文件内容真的变了。
**修法**：unit-13 的 `changed_when` / `failed_when`；先 `--check --diff` 确认到底哪里在变。

## 10. handler 没有被触发

**原因**：`notify` 与 handler 的 `name` 字符串不完全一致；或被通知的 task 结果是 ok（无变化）。
**修法**：
- 名字逐字符比对（含空格大小写）；
- 确认 task 真的 changed：`-v` 看输出里的 `changed:` 标记；
- 检查是否有同名 handler 互相覆盖（同名只保留一个）。

## 11. `Found variable ... but the value contains embedded newline` / 奇怪的空格

**原因**：YAML 值里混入了不可见字符（Tab、全角空格、从网页复制的空白）。
**修法**：
- 用 `cat -A <文件>` 检查不可见字符（Tab 显示为 ^I）；
- 从网页/聊天工具复制 YAML 时先过一遍纯文本编辑器；
- 本教程 lab 均经过校验，若你自建文件出现此问题，优先怀疑复制粘贴。

## 12. 迁移到真实服务器时常见的三个新问题

本教程 lab 全部用 `ansible_connection: local`；换成真实机器时会多出来自 SSH/提权的坑：

1. **首次连接问主机指纹**：交互终端会问 yes/no；自动化场景在 inventory 或
   `ansible.cfg` 里设 `host_key_checking = False`（内网可信环境）或预分发 known_hosts。
2. **sudo 要密码**：加 `become: true` 后默认要密码；免密需要目标机配 NOPASSWD，
   或用 `-K`（--ask-become-pass）交互输入。
3. **Python 解释器路径**：目标机没有 ansible 自带的 Python 时，在 inventory 里
   指定 `ansible_python_interpreter: /usr/bin/python3`。

排查顺序：先 `ansible <主机> -m ping` 验证连通，再跑 playbook；报错时用 `-vvvv` 看完整连接过程。

## 13. `--check` 干跑时报错或结果与真跑不一致

**原因**：`--check` 模式不会真正执行，某些任务的行为与真跑不同。
**修法**：
- `command` / `shell` 任务在干跑下 **不会执行**，所以依赖它输出的后续任务会拿到空结果
  （`register` 变量的 `stdout` 为空），进而可能报 undefined；
- handler 在干跑下不执行，别指望 `--check` 告诉你"服务会不会重启"；
- 有些任务（如带 `validate` 的 template）在干跑下不做校验；
- 结论：`--check --diff` 用来 **审查意图**，不能代替真跑一次验收。

## 14. 任务被 `--tags` / `--start-at-task` 跳过后，handler 没执行

**原因**：这两个选项都会让"原本该 notify 的任务"根本没跑，handler 队列因此是空的。

> 术语提醒：被 tag 过滤掉的任务是 **不在执行序列里**，输出中不会出现它的 TASK 行，
> RECAP 的 `skipped` 也不会 +1；`skipped` 专指 `when` 条件为假的任务。
> 所以"RECAP 里 skipped=0"不代表所有任务都跑了——要看 TASK 行是否出现。

**修法**：
- 这是预期行为，不是 bug（unit-09 常见坑 #5、unit-13 常见坑都有记录）；
- 需要"改配置但只跑配置"时，把 notify 的任务与需要它执行的范围放进同一批 tag；
- 或者干脆跑完整流程，用 tags 只影响耗时长的部分。

---

## 调试命令备忘

```bash
ansible-playbook site.yml -v          # 详细一点
ansible-playbook site.yml -vvvv       # 非常详细（连接、模块参数全披露）
ansible-playbook site.yml --step      # 逐任务确认
ansible-playbook site.yml --check --diff   # 干跑 + 差异
ansible-playbook site.yml --start-at-task="任务名"   # 从某任务续跑（名字要与 TASK 输出逐字符一致；会跳过前面的 notify）
ansible-playbook site.yml --list-tasks       # 只列出会跑哪些任务（不执行）
ansible localhost -m debug -a "var=hostvars[inventory_hostname]"  # 看某主机全部变量
ansible-doc -s copy                  # 模块参数速查（snippet 模式，例：copy）
```