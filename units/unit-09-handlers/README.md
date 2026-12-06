# Unit 09 · Handlers：只在变化时触发

> - **预计时长**：15 分钟
> - **前置要求**：Unit 04、Unit 05 完成（handlers 是 task 的一种，结构相同；
> - 变量用于 notify 消息与 handler 内容）
> - **学习目标**：
>   1. 理解 handler 的"通知-触发"模型与执行时机
>   2. 掌握 `notify` 与 handler 的对应关系
>   3. 理解"多次通知只执行一次"的去重语义
>   4. 知道 handler 与 `changed_when` 的配合（unit-13 深入）

---

## 1. 知识：事件驱动的任务

**问题**：改了 nginx 配置后需要 reload nginx——但配置没变时不该 reload。手写要"比较文件是否变化"，Ansible 用 handler 解决了这个经典问题：

```yaml
tasks:
  - name: 下发配置
    ansible.builtin.template:
      src: nginx.conf.j2
      dest: /etc/nginx/nginx.conf
    notify: reload nginx        # 通知（不是立即执行！）

handlers:
  - name: reload nginx          # 名字必须与 notify 完全一致
    ansible.builtin.service:
      name: nginx
      state: reloaded
```

语义要点：

1. **notify 只是登记**：task 执行且 `changed=true` 时，才把对应 handler 加入"待触发队列"。
2. **执行时机**：默认在 **当前 play 的所有 task 跑完之后** 统一执行（不是 task 后立即执行）。
3. **去重**：同一 handler 被通知 10 次也只执行 1 次。
4. **只有 changed 才触发**：task 结果是 ok（无变化）时不通知。——这正是"配置没改就不重启服务"的保证。

> **给全栈工程师的类比**：`notify` ≈ 发布事件（event bus），handler ≈ 订阅者；
> play 结束 ≈ 一个事务提交点，提交后统一消费事件。
> 也像 webpack 的 watch：源文件变了才触发 rebuild，没变不动。

### 执行顺序细节

- 多个 handler 按 **handlers 段中定义的顺序** 执行（不是 notify 的顺序）。
- handler 里也可以 notify 别的 handler（链式，少用，易绕晕）。
- `listen` 关键字：一个 handler 可以被多个不同的 notify 名字触发（一对多广播，
  如 `listen: "restart services"`），大项目里比重复 notify 名字更不易出错。
- `meta: flush_handlers` 可以在 play 中间强制提前触发（需要"改完配置立刻重启再做下一步"时用）：

```yaml
  tasks:
    - name: 下发配置
      ansible.builtin.template: ...
      notify: reload nginx
    - name: 立刻触发 handler（不等到 play 末尾）
      ansible.builtin.meta: flush_handlers
    - name: 后续任务（此时服务已 reload）
      ansible.builtin.debug: ...
```

## 2. 实践

本 lab 用"文件变化"模拟"配置变化"，不需要真的装 nginx：

```bash
cd units/unit-09-handlers/lab

# 1. 第一次运行：创建文件 → changed → 触发 handler
ansible-playbook -i inventory.yml handlers.yml

# 2. 立刻再运行一次：文件已存在且内容相同 → ok → 不触发
#    观察两次 RECAP 的 changed 与 RUNNING HANDLER 段
ansible-playbook -i inventory.yml handlers.yml

# 3. 修改内容触发变化：把 config_version 改掉再跑
ansible-playbook -i inventory.yml handlers.yml -e "config_version=2"
```

重点观察第二次运行输出里 **没有** `RUNNING HANDLER` 段——这就是 handler 的价值。

## 3. 常见坑

1. **notify 的名字和 handler 名字不完全一致** → 静默不触发（不报错！）。名字就是字符串匹配，复制粘贴最稳。
2. **handler 里的 task 总是 changed**：比如 `command: systemctl reload nginx` 永远报告 changed。用 `changed_when` 修正或换用 `service`/`systemd` 模块（unit-13 展开）。
3. **指望 handler 在 task 后立即执行** → 默认不是。需要即时性用 `meta: flush_handlers`。
4. **task 用了 `changed_when: false` 伪装成无变化** → handler 永远不会被它触发。语义要想清楚。
5. **`--start-at-task` 跳过了 notify 的任务** → 队列为空，handler 不会跑。用 handler 模拟
   “改了配置就重启”的流程时，从中间续跑可能造成“配置已改但服务未 reload”的不一致状态。

## 4. 练习

1. 运行三次 lab（两次默认 + 一次 `-e config_version=2`），把三次的 RECAP 中 changed 数字和 handler 是否执行记下来，解释为什么。
2. 修改 `handlers.yml`，做三件事：
   - 加一个 `restart-marker` handler：用 `copy` 把 `/tmp/lab9/marker.txt` 的内容设为 `"restarted at version {{ config_version }}"`；
   - 让上面那个 `copy` 任务 **同时** notify 这两个 handler（`notify` 的值可以是列表）；
   - 跑两次（默认 + `-e config_version=2`），验证版本不变时 `restart-marker` 也不执行。

   提示：notify 的名字必须与 handler 的 `name` 逐字符一致；想确认是否真的触发，看输出里的 `RUNNING HANDLER` 段。
   另外注意 `copy` 的 `dest` 与 `content` 是常用组合（本 lab 已有示例）。
3. 思考题：如果两个不同的 task 都 notify 同一个 handler，handler 执行几次？如果两个 handler 名字相同呢？

<details markdown="block">
<summary>参考答案</summary>

1. 第 1 次：file 建目录 changed=1 + copy 创建文件 changed=1，handler 执行
   （handler 里的 debug 也算 changed，RECAP changed=3）。
   第 2 次：目录和文件都无变化，changed=0，handler 不执行。
   第 3 次（-e config_version=2）：copy 内容变了 changed=1，handler 执行（changed=2）。
   ——handler 完全跟随"被 notify 的 task 是否 changed"。
2. `handlers` 段里加一项 `- name: restart-marker`，任务体是
   `ansible.builtin.copy: {dest: /tmp/lab9/marker.txt, content: "restarted at version {{ config_version }}\n"}`；
   再把那个 `copy` 任务的 `notify` 从单值改成列表：
   `notify: [reload app, restart-marker]`。
   验证：默认跑两次，第二次应看到 `RUNNING HANDLER` 段 **消失**（两个 handler 都不跑）；
   `-e config_version=2` 跑一次，两个 handler 都应执行。
   （注意 handler 之间按 `handlers` 段里的定义顺序执行，与 notify 的书写顺序无关。）
3. 一次（去重）。两个同名 handler：官方行为是同名 handler 只保留一个（后定义的会覆盖先定义的），这是个容易踩的坑——handler 名字要有全局区分度。排查“handler 没跑”时，先用 `-v` 确认名字匹配与重复情况。

</details>

---

**阶段二完成。** 接下来进入阶段三：工程化。
**下一站**：[Unit 10 · 模板 Jinja2：配置文件动态生成](../unit-10-templates/README.md)