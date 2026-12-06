# Unit 13 · 幂等性与错误处理：放心重跑

> - **预计时长**：20 分钟
> - **前置要求**：Unit 04、07、09 完成
> - **学习目标**：
>   1. 深入理解幂等：哪些模块天然幂等、哪些容易破坏幂等
>   2. 掌握 `changed_when` / `failed_when` 修正语义
>   3. 掌握 `block/rescue/always` 错误处理
>   4. 掌握调试工具箱：`--check --diff`、`--start-at-task`、`--step`、`--list-tasks`
>   5. 知道 tags 的选择性执行

---

## 1. 知识 I：幂等性

**幂等** = 执行 N 次与执行 1 次对系统的最终影响相同。Ansible 模块大多设计为幂等（声明"期望状态"而非"动作"）：

| 幂等模块（推荐） | 易破坏幂等的写法 |
|----------------|----------------|
| `file: state=directory` | `command: mkdir xxx`（第二次报错） |
| `copy/template`（内容一致则 ok） | `lineinfile` 用错正则导致重复插入 |
| `package`（已装则 ok） | `command: apt install xxx`（每次都可能 changed） |
| `user/group` | `command: useradd xxx`（第二次报错） |
| `service: state=started` | `command: systemctl start xxx` |

**原则：能用状态型模块就不用 command/shell。** 必须用 command 时，主动声明语义：

```yaml
- name: 跑一个总是"有变化"的脚本
  ansible.builtin.command: /opt/scripts/gen-report.sh
  changed_when: true            # 明确告诉 Ansible 这算变更

- name: 检查（永远不算变更）
  ansible.builtin.command: systemctl is-active nginx
  register: svc
  changed_when: false           # 只读操作，别污染 changed 统计
  failed_when: false            # 服务没跑也算"检查成功"，结果自己判断
```

`changed_when` / `failed_when` 接表达式，基于 register 结果判断：

```yaml
- name: 迁移数据（只有真的迁了才算 changed）
  ansible.builtin.command: /opt/migrate.sh
  register: mig
  changed_when: "'migrated' in mig.stdout"
  failed_when: mig.rc not in [0, 2]    # rc=2 视为"已迁移过"，不算失败
```

## 2. 知识 II：错误处理 block/rescue/always

```yaml
- block:                      # try
    - name:  risky task
      ansible.builtin.command: /opt/risky.sh
  rescue:                     # catch
    - name: 失败时补救
      ansible.builtin.debug:
        msg: "risky 失败了，执行回滚"
  always:                     # finally（无论成败都执行）
    - name: 清理
      ansible.builtin.debug:
        msg: "总是执行"
```

- rescue 里可以用 `ansible_failed_task`、`ansible_failed_result` 拿到失败详情。
- 与 `ignore_errors: true` 的区别：ignore 只是"跳过失败继续"，没有补救逻辑；能用 block/rescue 就别用 ignore。
- 主动中断：`ansible.builtin.fail` 模块用于前置校验不通过时立即失败
  （unit-14 的 service.yml 就用它校验 app.conf 已生成）：

```yaml
- name: 配置不存在则报错（前置校验）
  ansible.builtin.fail:
    msg: "app.conf 未生成，检查 config 标签任务"
  when: conf_check.rc != 0
```

## 3. 知识 III：调试工具箱 + tags

```bash
# 干跑 + 差异：改配置前先看"将会改什么"
ansible-playbook site.yml --check --diff
# ⚠️ 两条限制：① command/shell 任务在干跑下不执行，依赖它输出的后续任务可能报
#    undefined；② handler 不执行，所以 --check 看不出"配置变了会不会重启"。
#    结论：--check 用来审查意图，不能代替真跑验收（详见 troubleshooting 第 13 类）。

# 从某个任务继续（上次失败的地方）
ansible-playbook site.yml --start-at-task="渲染应用配置"

# 逐任务确认执行（探索陌生 playbook 神器）
ansible-playbook site.yml --step

# 只列出会跑哪些任务（不执行，看结构用）
ansible-playbook site.yml --list-tasks

# 只跑带某 tag 的任务（tag 写在 task/role 上，可多个）
ansible-playbook site.yml --tags config
ansible-playbook site.yml --skip-tags debug
```

tag 在 task 上的写法（unit-11/14 的 lab 里都用了）：

```yaml
- name: 渲染应用配置
  ansible.builtin.template: ...
  tags: [webapp, config]     # 命中任一 tag 即执行；不命中则**不执行**（RECAP 里不计入 skipped）
```

典型用法：日常全量跑；只改配置时 `--tags config` 快速下发；排查时 `--tags dirs` 单独重建目录。

## 4. 实践

```bash
cd units/unit-13-idempotency/lab

# 1. 幂等体验：连跑两次，对比 RECAP
ansible-playbook -i inventory.yml idempotent.yml
ansible-playbook -i inventory.yml idempotent.yml   # 第二次 changed 应为 0

# 2. changed_when/failed_when 修正语义
ansible-playbook -i inventory.yml semantic.yml

# 3. block/rescue
ansible-playbook -i inventory.yml rescue.yml

# 4. tags 选择执行
ansible-playbook -i inventory.yml idempotent.yml --tags always-do

# 5. 调试工具箱体验
ansible-playbook -i inventory.yml idempotent.yml --check --diff
ansible-playbook -i inventory.yml idempotent.yml --step
```

## 5. 常见坑

1. **`command` + `creates:`/`removes:`** 是另一种幂等技巧（文件存在则跳过），适合跑脚本，但语义不如状态模块精确：

   ```yaml
   # 片段速查：嵌在 task 里看，不是独立文件
   - name: 初始化脚本（已生成过则跳过）
     ansible.builtin.command: /opt/scripts/init.sh
     args:
       creates: /opt/scripts/.initialized    # 该文件存在时任务直接 skipped
   ```

   注意 `creates` 只保证"文件存在就跳过"，**不会** 在脚本更新后重跑——
   真正"内容驱动"的幂等还是应该用 `copy`/`template`。

2. **rescue 吞掉所有错误**：rescue 范围太大 = 掩盖问题。block 只包"真正可能失败的一步"。
3. **`--check` 不是万能**：依赖前序任务产物的模块（如读取刚生成的文件）在 check 模式下行为有限，关键流程仍要真跑验证。
4. **changed 统计失真**：一堆 `changed_when: true` 会让"这次部署到底改了什么"失去信号。changed 是运维雷达，别让它撒谎。
5. **`--tags` 与 `--start-at-task` 叠加使用**：`--start-at-task` 按 **任务名** 定位，
   而过滤掉的任务 **根本不在执行序列里**（注意：不是 `skipped` 状态——
   `skipped` 专指 `when` 条件为假；被 tag 过滤的任务连 task 都不会出现），
   这时定位会失效或跑错位置。两个选项同时用之前，
   先用 `--list-tasks --tags <tag>` 确认过滤后的任务清单。

## 6. 练习

1. 运行 `idempotent.yml` 两次，记录两次 changed 数。然后破坏幂等（把 `file` 任务改成 `command: mkdir -p /tmp/lab13-x` 并用默认 changed 语义），再跑两次观察差异。
2. 给 `semantic.yml` 加一个磁盘检查任务：要求"永远不算变更、命令失败也不中断"，
   并用 register 结果在使用率超过 90% 时打印告警。
   - 用 `df -P /`（POSIX 格式，列数固定）而不是 `df -h /`（列会随文件系统名长度换行）；
   - `stdout_lines[1].split()[4]` 拿到的是带 % 的字符串（如 `42%`），
     比较前先 `| replace('%','') | int` 去掉百分号再转数字；
   - `command` 模块按空格切分参数，`-P` 作为独立参数是安全的；需要管道时才换 `shell`。
3. 思考题：生产部署脚本里，"拉取最新代码"（git pull）这一步应该幂等吗？`changed_when` 怎么定？

<details markdown="block">
<summary>参考答案</summary>

1. 先自己数一遍 `idempotent.yml` 里的 task（含 `Gathering Facts`），再对照 RECAP 的 `ok=` 数字——
   两者应当吻合（unit-04 讲过 RECAP 怎么读）。
   状态模块写法：第一次 `changed=2`（file 建目录 + copy 写文件；另外两个任务
   一个 `changed_when: false`、一个是 debug，都不算变更），第二次全部 `ok`，`changed=0`。
   command 写法（`mkdir -p`）：`mkdir -p` 对已存在的目录不报错，所以 **它每次都报 changed 却不真的改任何东西**——
   这是"changed 撒谎"最典型的例子：RECAP 数字一直在涨，实际系统毫无变化。
   （如果你换成不带 `-p` 的 `mkdir`，第二次会直接 `failed`，那是另一种失真。）
2. `changed_when: false` + `failed_when: false` + register，然后
   `when: df_result.stdout_lines[1].split()[4] | replace('%','') | int > 90` 告警。
3. 语义上"代码更新了"就是变更：`changed_when: git_pull.rc == 0 and 'Already up to date' not in git_pull.stdout`（或直接解析 git 输出的文件变更数）。让 changed 如实反映"这次部署是否带来了新版本"。

</details>

---

**下一站**：[Unit 14 · 综合实战：一套 Web 服务器的完整初始化](../unit-14-final-project/README.md)