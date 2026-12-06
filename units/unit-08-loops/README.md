# Unit 08 · 循环 loop：批量重复的正确姿势

> - **预计时长**：15 分钟
> - **前置要求**：Unit 07 完成
> - **学习目标**：
>   1. 掌握 `loop` 的基本用法与 `item` 变量
>   2. 会用字典/嵌套结构做"参数化循环"
>   3. 知道 `loop_control`（label、pause）的作用
>   4. 建立"循环 vs 复制粘贴 task"的审美

---

## 1. 知识

```yaml
- name: 创建多个用户
  ansible.builtin.user:
    name: "{{ item }}"
    state: present
  loop:
    - alice
    - bob
    - carol
```

- `loop` 是一个 **列表**，每个元素在当前轮次绑定到 `item`。
- 元素可以是任意类型：字符串、数字、字典、列表的列表。
- **每一轮是一次完整的模块调用**——这决定了幂等性、错误处理都是"按轮"独立生效的。

### 字典循环（参数化的核心技巧）

```yaml
- name: 按规格建目录
  ansible.builtin.file:
    path: "{{ item.path }}"
    mode: "{{ item.mode }}"
    state: directory
  loop:
    - { path: /tmp/lab8/bin, mode: "0755" }
    - { path: /tmp/lab8/conf, mode: "0750" }
```

> **给全栈工程师的类比**：`loop` ≈ JS 的 `array.map()` / Python 的列表推导，但每轮迭代之间由引擎托管（结果收集、错误、并发控制）。`loop` 字典元素 ≈ 传对象而不是传原始值。

### loop_control

```yaml
- name: 长输出循环
  ansible.builtin.command: "echo {{ item }}"
  loop: [a, b, c]
  loop_control:
    label: "{{ item }}"        # 日志里显示什么（默认显示整个 item）
    pause: 1                   # 每轮之间暂停秒数（限流场景）
```

### 什么时候不用 loop

- 模块本身支持批量参数时，优先一次调用（如 `package` 装多个包）——减少往返。
- 复杂的多阶段流水线（循环里套条件套注册）→ 考虑拆成独立 task 或 role，可读性优先。

## 2. 实践

```bash
cd units/unit-08-loops/lab

# 1. 基础循环
ansible-playbook -i inventory.yml loop-basic.yml

# 2. 字典参数化循环
ansible-playbook -i inventory.yml loop-dict.yml

# 3. 循环 + 条件组合（真实运维最常见形态）
ansible-playbook -i inventory.yml loop-combined.yml

# 4. 观察 loop_control.label 对日志的影响
ansible-playbook -i inventory.yml loop-basic.yml -v
```

## 3. 常见坑

1. **`item` 是魔法变量**：嵌套循环（循环里再循环）时内层 `item` 会覆盖外层！需要 `loop_control: loop_var: outer_item` 改名（外层用 outer_item，内层仍用 item），或拆 task。**能拆就拆，别嵌套。**
2. **字典循环忘写 `item.` 前缀** → undefined。
3. **`with_items` 已废弃**：新代码统一用 `loop`。老教程里的 `with_items`/`with_dict` 都能工作但别学。
4. **循环大列表的性能**：每轮一个 task 记录，1000 项的循环会让输出爆炸——用 `loop_control.label` 压缩日志，或考虑模块级批量能力。
5. **`loop` 与 `when` 同时存在时**，`when` 对 **每一轮** 生效（不满足的轮次单独显示 skipped），
   而不是整个 task 一刀切；想“整段跳过”就把 `when` 提到 `block` 上。

## 4. 练习

1. 运行三个 lab，注意 `loop-combined.yml` 里"哪些轮次被执行、哪些被跳过"。
2. 写 `exercise.yml`：用字典循环创建 `/tmp/lab8-ex/logs` 和 `/tmp/lab8-ex/data` 两个目录，
   mode 分别 `0755` / `0700`；再用同一个列表循环，给每个目录写一个同名 `.conf` 文件，
   内容为对应目录名。
   提示：① 字典循环用 `item.path` / `item.mode` 取值；② 从路径取文件名用 `item.path | basename`
   （unit-10 会展开这个过滤器，这里先会用）；③ `copy` 的 `content` 参数可以直接拼字符串；
   ④ `mode` 记得加引号（`"0755"`），否则 YAML 会当成八进制整数以外的东西处理。
3. 思考题：为什么"循环里每一轮独立调用模块"对幂等性重要？举一个"如果循环不独立会怎样"的反例。

<details markdown="block">
<summary>参考答案</summary>

1. 见输出：条件为假的轮次显示 skipped。
2. 见 `lab/exercise-answer.yml`。
3. 幂等的粒度是"单次模块调用"。如果循环不独立（比如共享状态、上一轮结果影响下一轮且不可重入），重跑时状态错位就会出坏事。独立调用保证了"每个 item 的期望状态各自声明、各自收敛"。

</details>

---

**下一站**：[Unit 09 · Handlers：只在变化时触发](../unit-09-handlers/README.md)