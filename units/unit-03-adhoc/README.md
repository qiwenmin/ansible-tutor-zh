# Unit 03 · ad-hoc 命令：不写文件也能自动化

> - **预计时长**：15 分钟
> - **前置要求**：Unit 00 完成
> - **学习目标**：
>   1. 掌握 `ansible` 命令行（ad-hoc）的基本用法
>   2. 区分 `command` 与 `shell` 模块
>   3. 掌握最常用的 5 个模块：command / shell / copy / file / ping
>   4. 知道 `ansible-doc` 是随身的模块手册

---

## 1. 知识：ad-hoc 命令

`ansible` 命令行工具用于执行 **单条、临时** 的任务，不需要写 Playbook：

```text
ansible <主机/组> -m <模块> -a "<模块参数>" [-i inventory] [-e 额外变量] [--become]
```

（上面的尖括号是占位符，不可直接执行；可执行的例子看下面实践 2.2。）

- `-m`：模块名
- `-a`：模块参数（原样传给模块）
- 适合：临时排查、一次性操作、验证模块行为。
- 不适合：多步骤、有顺序依赖的操作——那是 Playbook 的事（unit-04）。

### command vs shell

| 模块 | 特点 |
|------|------|
| `command`（默认） | 不经过 shell，**不支持** 管道 `\|`、重定向 `>`、`&&`、通配符展开。更安全。 |
| `shell` | 经过 `/bin/sh`，支持管道重定向。注入风险略高，参数含用户输入时小心。 |

> **给全栈工程师的类比**：`command` 像 `subprocess.run(list)`（不经 shell 解析），`shell` 像 `subprocess.run(cmd, shell=True)`。默认用前者，需要 shell 特性才用后者。

### 模块速查（今天用的 5 个）

今天用到：`ping`（连通性）、`command`、`shell`、`copy`（写文件）、`file`（目录/权限）。
查文档的方式见下面实践 2.1。

## 2. 实践

### 2.1 先学会查模块文档

下面所有命令都依赖内置模块，遇到不认识的参数先查文档（离线可用）：

```bash
ansible-doc ping        # 查看任意模块文档，离线可用，强烈建议随手查
ansible-doc -l          # 列出所有模块
ansible-doc -s copy     # snippet 模式：只看参数签名，更快
```

### 2.2 跑通 8 条 ad-hoc 命令

以下命令不依赖 lab 目录里的文件（ad-hoc 就是"不写文件也能自动化"，
本单元也没有 lab 目录），在任意目录执行都可以：

```bash
# 1. 连通性测试（ping 模块，注意：不是 ICMP ping）
ansible localhost -m ping -c local
# 返回 pong 即通

# 2. command：读一个文件（cat 的替代）
ansible localhost -m command -a "cat /etc/hostname" -c local

# 3. 观察 command 模块的"护栏"：管道符会失败
ansible localhost -m command -a "cat /etc/hostname | wc -l" -c local
# → FAILED，因为 command 不走 shell。思考：为什么这是特性而不是缺陷？

# 4. shell：同样内容用 shell 模块就成功
ansible localhost -m shell -a "cat /etc/hostname | wc -l" -c local

# 5. copy：把一个文件写到目标（这里是写自己的 tmp 目录）
echo "hello ansible" > /tmp/src.txt
ansible localhost -m copy -a "src=/tmp/src.txt dest=/tmp/dst.txt mode=0644" -c local
cat /tmp/dst.txt

# 6. 再跑一遍第 5 步，观察 changed 字段：第二次是 false 吗？
#    （unit-13 会展开"幂等"，先建立直觉）

# 7. file：确保目录存在
ansible localhost -m file -a "path=/tmp/ansible-lab mode=0755 state=directory" -c local

# 8. 用 inventory 的方式跑（unit-02 的组；在仓库根目录执行）
ansible mybox -m ping -i units/unit-02-inventory/lab/inventory-local.yml
# 注意这里不需要 -c local，因为清单里已声明 ansible_connection=local；
# 目标写清单别名 mybox（组 workstations 里的主机）
```

## 3. 常见坑

1. **`-a` 参数里有空格**：整体加引号；参数本身含空格时注意转义，复杂场景改用 Playbook。
2. **`--become`（提权）**：需要 root 的模块操作加 `--become`，会提示输 sudo 密码。本教程实践都在 /tmp 下进行，不需要。
3. **ad-hoc 的输出是 JSON**：机器处理时加 `-o` 单行输出，或管道给 `jq`。
4. **`-c local` 与清单里的 `ansible_connection`**：命令行 `-c` 优先级最高；两者同时存在时以命令行为准（unit-02 已铺垫）。

## 4. 练习

1. 用 ad-hoc 命令查看本机内核版本（提示：`uname -r`）。
2. 用 `copy` 模块把 `/tmp/lab3/motd` 的内容设为 "managed by ansible"（用 `content` 参数，
   不用 `src`），然后用 `file` 确保 `/tmp/lab3` 存在且权限 0755。
   **先创建文件还是先建目录？为什么？**
3. 用 `ansible-doc file` 查文档，说出 `state` 参数除 `directory` 外的至少两个取值。

<details markdown="block">
<summary>参考答案</summary>

1. `ansible localhost -m command -a "uname -r" -c local`

2. 顺序无所谓：`copy` 模块会自动创建缺失的父目录，但显式先建目录是好习惯——语义清晰、权限可控。

    ```bash
    # 先建目录
    ansible localhost -m file -a "path=/tmp/lab3 state=directory mode=0755" -c local
    # 再写文件
    ansible localhost -m copy -a "content='managed by ansible' dest=/tmp/lab3/motd mode=0644" -c local
    ```

    （注意 copy 可用 `content` 参数直接给内容；`content` 与 `src` 二选一，
    用 `content` 时不要再写 `src=...`。）

3. `state` 常见取值：`absent`（删除文件/目录/链接）、`link`（创建软链接）、`touch`（touch 文件）、`file` 等。详见 `ansible-doc file`。

</details>

---

**下一站**：[Unit 04 · 第一个 Playbook：Hello Ops](../unit-04-first-playbook/README.md)