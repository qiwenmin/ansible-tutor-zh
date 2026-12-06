# Unit 02 · Inventory：目标机器清单

> - **预计时长**：20 分钟
> - **前置要求**：Unit 00 完成（ansible 已安装）
> - **学习目标**：
>   1. 掌握 inventory 的 INI 与 YAML 两种写法
>   2. 掌握主机分组与组变量
>   3. 会用 `ansible-inventory` 查看解析结果
>   4. 理解 localhost 的特殊性

---

## 1. 知识：Inventory 是什么

Inventory（清单）回答一个问题：**"这次操作，作用在哪些机器上？每台机器有什么特征（变量）？"**

它是 Ansible 的"服务注册表"。同一个 Playbook，换一份 inventory 就换了作用对象——这就是"一套代码、多套环境"的基础。

两种格式：

- **INI**：简单直观，小项目常用
- **YAML**：支持嵌套组、组变量更自然，中大项目推荐

### INI 写法（lab/inventory.ini）

```ini
# 分组用中括号
[webservers]
web1.example.com
web2.example.com ansible_host=10.0.0.11 http_port=8080

[dbservers]
db1.example.com ansible_user=ops

# 嵌套组：组也能当"父组"（:children 后面跟子组名，不加引号）
[production:children]
webservers
dbservers

# :vars 段定义组变量
[production:vars]
env_name=production
```

### YAML 写法（lab/inventory.yml，与上面的 INI 等价）

```yaml
all:
  children:
    webservers:
      hosts:
        web1.example.com:
        web2.example.com:
          ansible_host: 10.0.0.11
          http_port: 8080
    dbservers:
      hosts:
        db1.example.com:
          ansible_user: ops
    production:
      children:
        webservers:
        dbservers:
      vars:
        env_name: production
```

### 关键内置变量

| 变量 | 作用 |
|------|------|
| `ansible_host` | SSH 实际连接的主机名/IP（清单名可以是个别名） |
| `ansible_user` | SSH 用户 |
| `ansible_port` | SSH 端口 |
| `ansible_connection` | 连接方式：`ssh`（默认）/ `local`（本机直跑，不走 SSH） |

### localhost 的特殊性

`localhost` 和 `127.0.0.1` 是 Ansible 内置的特殊主机名（不在任何清单里也能用）。
默认情况下对它们的任务是 **模拟远程**（仍起 Python 子进程，表现得像远程）。
想真正本地直跑，设 `ansible_connection=local`。

本教程的做法：清单里定义主机别名 `mybox` 并声明 `ansible_connection: local`，
比直接写 localhost 更接近真实清单的形状（别名 → 真实主机只是换个名字）。
两种方式都合法，理解区别即可。

## 2. 实践

### 2.1 查看解析结果（不用连接机器）

```bash
cd lab

# 图形化展示整个清单结构（YAML 版）
ansible-inventory -i inventory.yml --graph

# INI 版同样可解析（扩展名不同但格式由内容决定）
ansible-inventory -i inventory.ini --graph

# 导出解析后的 JSON（所有主机展开分组与变量）
ansible-inventory -i inventory.yml --list | head -40
```

> 注意：本 lab 的清单里是占位主机名（不存在的机器），`--graph` / `--list` 只做解析不做连接，所以能正常输出。这正是 inventory 工具的用途之一：**上线前先检查清单写对了没**。

### 2.2 对真实可连的机器跑 ping

```bash
# 对本机用 local 连接方式跑 ping 模块（连通性测试的标准动作）
# 注意：目标写 localhost（清单外的内置主机），-e 强制 local 连接；
# inventory.yml 里的占位主机名不可连，不要拿它们做这个实验
ansible localhost -m ping -e "ansible_connection=local"
```

### 2.3 用组的方式组织

`inventory-local.yml` 已经把本机组织进 `workstations` 组（别名 mybox，local 连接），直接用它：

```bash
# 对组里的主机操作（组里唯一的别名是 mybox；目标也可写 workstations）
ansible mybox -m command -a "hostname" -i inventory-local.yml

# 查看所有主机的清单
ansible-inventory -i inventory-local.yml --graph
```

## 3. 常见坑

1. **INI 里组变量容易写错位置**：`[webservers:vars]` 段里的才是组变量；写在主机行后面的是主机变量。
2. **YAML inventory 忘了 `all:` 根节点** → 解析为空。用 `--graph` 第一时间能看出来。
3. **清单名带下划线开头** 没问题，但主机名尽量用可解析的名字，方便日志排查。

## 4. 练习

1. 用 YAML 格式重写 `inventory.ini`（新建文件 `lab/exercise.yml`，自己写，不要直接抄答案），保持分组结构一致。
2. 用 `ansible-inventory --list` 验证你的 YAML 版本解析结果与原 INI 一致。
   注意对比口径：**只比结构与变量，不比逐字节**——
   - `lab/exercise.yml`（你写的）应当与 `lab/inventory.ini` 一致，这是本题的对照；
   - `lab/inventory.yml` 是讲义里的另一份示例（同样的分组形状），
     可以拿它当"第三种写法"参考，但它的注释更多、不是你要交的答案。
3. 思考题：如果 web1 和 web2 是同一台机器在不同环境（测试/生产）的角色，你会怎么组织 inventory？

<details markdown="block">
<summary>参考答案</summary>

1. 见 `lab/exercise-answer.yml`。
2. `ansible-inventory -i lab/inventory.yml --list` 与 `-i lab/exercise-answer.yml --list` 输出对比（键顺序可能不同，语义一致即可）。
3. 常见做法：按环境分组（`staging` / `production`），组内再按角色分组；机器复用时用 `ansible_host` 区分实例，用组变量区分配置。环境差异尽量用"组变量 + host_vars"表达，而不是复制整份清单。

</details>

---

**下一站**：[Unit 03 · ad-hoc 命令：不写文件也能自动化](../unit-03-adhoc/README.md)