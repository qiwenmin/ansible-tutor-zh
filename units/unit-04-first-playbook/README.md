# Unit 04 · 第一个 Playbook：Hello Ops

> - **预计时长**：20 分钟
> - **前置要求**：Unit 00、Unit 02 完成
> - **学习目标**：
>   1. 写出能运行的第一个 Playbook
>   2. 理解 Play 的结构：hosts + tasks
>   3. 掌握任务命名、`debug` 模块、执行输出解读
>   4. 掌握 `--check` 预演（干跑）

---

## 1. 知识：Playbook 的最小结构

```yaml
- name: 第一个 Play            # Play 的名字（可选但推荐）
  hosts: mybox                 # 作用对象：主机名/组/正则，如 all、'web*'（本 lab 用 mybox）
  become: false                # 是否提权（sudo；本教程全程不需要，真实项目改系统配置时才用）
  tasks:                       # 任务列表，顺序执行
    - name: 任务必须有名字      # 强烈建议：名字就是运行日志
      ansible.builtin.debug:
        msg: "hello ansible"
```

要点：

- **YAML 列表**：`-` 开头是列表项；缩进敏感（2 空格，禁止 Tab）。
- **模块全名**：`ansible.builtin.debug` 是完整写法，简写 `debug` 也等价（内置模块）。养成写全名的习惯，跨版本更稳。
- **每个 task 调用一个模块**，模块名下的缩进块就是它的参数。
- **执行顺序**：tasks 从上到下；同一 Play 内无并发（并发发生在"多台主机之间"）。
- **文件开头可加 `---`**（YAML 文档分隔符，本仓库 lab 都带）。它是可选的，
  但加上能避开一个经典解析坑：不带 `---` 时，如果上一行是注释且内容形如 `key: value`，
  YAML 会误判文档类型。统一带 `---` 最省心。

### 执行输出怎么读

```text
PLAY [Hello Ops] *********************************************************

TASK [Gathering Facts] ***************************************************
ok: [mybox]                          ← ok = 无变更成功；changed = 有变更成功

> Gathering Facts 是默认开启的 facts 采集步骤（hello.yml 里 gather_facts: true），
> 它也算一个 task，所以 RECAP 里 ok=5 = 它 + 后面 4 个任务。unit-06 展开 facts。

TASK [打招呼] ********************************************************
ok: [mybox] => {
    "msg": "Hello, Ops! 这是 mybox 上的第一个 Playbook"
}

TASK [显示 Ansible 版本（来自 facts）] ************************************
ok: [mybox] => { ... }

TASK [显示目标机主机名] ************************************************
ok: [mybox] => { ... }

TASK [打印主机名] ******************************************************
ok: [mybox] => { ... }

PLAY RECAP *************************************************************
mybox    : ok=5  changed=0  unreachable=0  failed=0  skipped=0  rescued=0  ignored=0
```

> 输出里的主机名是清单里的名字（mybox），不是你机器的真实 hostname。
> 想确认真实主机名，看本单元 lab 里的 `command: hostname` 任务输出。

**PLAY RECAP 是每次执行的体检报告**，重点盯 `failed` 和 `unreachable`。

## 2. 实践

```bash
cd units/unit-04-first-playbook/lab

# 直接运行
ansible-playbook -i inventory.yml hello.yml

# 干跑（check 模式）：不真正执行，只报告"将会发生什么"
ansible-playbook -i inventory.yml hello.yml --check

# 详细输出（排查时加 -v，更细加 -vv）
ansible-playbook -i inventory.yml hello.yml -v
```

打开 `hello.yml` 对照阅读，然后做两个小实验：

1. 把 `hosts: mybox` 改成 `hosts: nonexistent`，再运行，观察报错形态。
2. 把某个 task 的模块名故意写错（如 `debub`），观察报错——学会读 Ansible 的报错，它通常直接告诉你在哪个文件哪一行。
3. 在 `hello.yml` 末尾加一个 `debug` 任务，打印本单元 lab 里已经用过的 facts 之一：
   `ansible_processor_vcpus`（CPU 核数）。目的不是记住字段名，而是体验 unit-06 会教的方法：
   **字段名不确定时先跑 `ansible mybox -m setup` 实测，不要背**。

   **怎么写**：用 `debug` 模块，`msg` 里用 `{{ }}` 引用变量：

   ```yaml
   - name: 打印 CPU 核数
     ansible.builtin.debug:
       msg: "CPU 核数：{{ ansible_processor_vcpus }}"
   ```

## 3. 常见坑

1. **缩进用了 Tab** → YAML 直接报错。编辑器设置"显示不可见字符"。
2. **`hosts` 写了清单里不存在的组** → `Could not match supplied host pattern`，不是语法错，是清单没对上。
3. **忘记 `-i`** → 只用默认清单（就是 localhost 一台），组变量全丢。永远显式指定 inventory。
4. **YAML 值里出现 `: `（冒号+空格）或特殊字符没加引号** → 解析错乱。
   养成习惯：含冒号、`#`、`{`、`[` 开头的值一律加引号。

## 4. 练习

1. 运行 `hello.yml`，记下 PLAY RECAP 里 `ok` 的数字（应当是 5，见上方"执行输出怎么读"）；
   然后在 `hello.yml` 末尾加一个 `debug` task，打印 `ansible_processor_vcpus`（CPU 核数），再跑，`ok` 应该 +1。
   注意别选 `ansible_version.string`——`hello.yml` 里 **已经** 有一个打印它的任务，
   再加一遍等于抄作业。（facts 在 unit-06 展开，这里先会用。）
2. 创建 `exercise.yml`：包含两个 task——先用 `file` 确保 `/tmp/lab4` 存在，再用 `copy` 写入一个文件。运行两次，观察第二次的 RECAP 中 `changed` 变化。
3. 思考题：为什么 task 名字值得花心思写？

<details markdown="block">
<summary>参考答案</summary>

1. `debug` 里打印任意 facts 字段即可让 `ok` +1（`msg` 要用 `{{ }}` 包裹）。
   注意 `ansible_version.string` 这个字段 `hello.yml` 里 **已经用过**，
   所以你的新任务应换一个字段（如 `ansible_processor_vcpus` 或 `ansible_nodename`），
   否则等于把已有任务抄了一遍。（facts 在 unit-06 展开，这里先会用。）
2. 见 `lab/exercise-answer.yml`。第一次运行 `changed=2`；第二次运行两个任务都是 `ok`（幂等！），`changed=0`。这是 Ansible 最有价值特性的第一次亲身体验。
3. 名字是"人话日志"：出问题时 RECAP 和逐任务输出里你最先看到的就是名字；`--start-at-task`、tags 过滤也都靠名字定位。写"做什么+为什么"，不要写"调用什么模块"。

</details>

---

**下一站**：[Unit 05 · 变量与优先级：配置从哪来](../unit-05-variables/README.md)