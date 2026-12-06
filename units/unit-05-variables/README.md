# Unit 05 · 变量与优先级：配置从哪来

> - **预计时长**：20 分钟
> - **前置要求**：Unit 04 完成
> - **与 Unit 06 的分工**：本单元讲 **你显式定义的变量**（inventory、vars 文件、命令行…）；Unit 06 讲 **Ansible 自动采集的 facts**。两者都叫"变量"，但来源不同。
> - **学习目标**：
>   1. 掌握变量定义与引用语法 `{{ }}`
>   2. 背下"最常撞车三组"优先级，并会用一条命令验证它
>   3. 会用 `group_vars` / `host_vars` 做环境化配置
>   4. 会用 `-e` 在命令行临时覆盖

---

## 1. 知识：变量从哪来（优先级）

同一变量可能在多处定义，**高优先级覆盖低优先级**。官方有 20+ 级，完整表见
官方文档 `playbook_guide/playbooks_variables`；日常只需要记住 **三组最常撞车的比较**
（本仓库各处、cheatsheet、unit-11 用的都是这三组的口径，保持一致）：

| # | 比较（左 > 右） | 什么时候会用到 |
|---|----------------|---------------|
| 1 | `-e`（extra-vars） > `host_vars` / `group_vars` | CI 里临时改环境而不改仓库 |
| 2 | `task vars` > `play vars` | 同一段 task 想在两个 play 里用不同的值 |
| 3 | `role vars` > `group_vars` / `host_vars` | role 作者硬性钉死某个值（**慎用**，见 unit-11） |

> **核心直觉**：越靠近"本次执行的意图"（`-e`、task 参数）优先级越高；
> 而 role 的 `defaults/main.yml` 是 **最低** 的一档——它是"作者给使用方的契约"，
> 设计上就是等着被 inventory / group_vars 覆盖的。

**两条容易记错的边界**：

- `group_vars/all.yml` 与 `group_vars/<组>.yml` 都算 inventory 层；同名时 `all` 最低、
  具体组更高。
- `host_vars` 与 `group_vars` 都定义同一个变量时，**主机层赢**（离主机更近）。
  但这会让后人分不清生效来源，团队里建议 **一个变量只在一处定义**。

### 引用语法

> 下面是片段速查（嵌在 task 里看），不是独立文件；task 完整写法见 unit-04。

```yaml
- name: 演示引用语法
  ansible.builtin.debug:
    msg: "端口是 {{ http_port }}"        # 插值（也可写 "{{ 'a' if flag else 'b' }}" 这类表达式）
  when: http_port is defined           # 测试（tests）；when 里不加 {{ }}，见 unit-07
```

常用过滤器（unit-10 模板里也会用，先混脸熟）：`default`、`upper/lower`、`join`、
`int/float`、`trim`、`list`、`to_json`、`basename/dirname`（从路径取文件名/目录名）。

> 过滤器很多，别试图记全。**随查随用** 的两条路：
> ① 模块手册底部的 `SEE ALSO` / 示例里常带过滤器用法（`ansible-doc copy`）；
> ② 官方文档的两页：[playbooks_templating](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_templating.html)
> 讲模板语法与常用过滤器，[playbooks_filters](https://docs.ansible.com/ansible/latest/playbook_guide/playbooks_filters.html)
> 是过滤器完整清单（两条 URL 都已实测可访问）。
> 本教程用到的过滤器都在讲义里出现过实际例子，遇到没见过的先搜本仓库。

> 想把表达式结果存成变量复用（而不是在多处重复写长表达式），用 `ansible.builtin.set_fact`：
>
> ```yaml
> - name: 把拼出来的路径存成变量
>   ansible.builtin.set_fact:
>     app_dir: "{{ deploy_root }}/{{ env_name }}"
> ```
>
> 它与 `vars:` 的区别：`set_fact` 是 **运行时** 赋值（能引用 register/facts 结果），
> 作用域为当前主机 + 当前 play。unit-07 里也用它拆过复杂条件。

> 变量与 facts 的关系：vars 是你显式定义的，facts 是 Ansible 自动采集的（unit-06），
> 两者在引用语法上完全一样，区别只在来源与优先级层。

`{{ }}` 是 Jinja2 模板语法——Ansible 的模板引擎，前端同学写 Vue/Jinja/Handlebars 都会很快上手。

## 2. 实践

```bash
cd units/unit-05-variables/lab

# 1. 基础：变量在 vars 段定义并引用
ansible-playbook -i inventory.yml vars-basic.yml

# 2. group_vars：目录约定，inventory 里同名组自动加载
ansible-playbook -i inventory.yml vars-groups.yml
# 注意 group_vars/workstations.yml 没有在任何地方"引用"——按目录约定自动生效

# 3. 命令行覆盖：同一份 Playbook，不同 -e 得到不同行为
ansible-playbook -i inventory.yml vars-basic.yml -e "app_name=overridden-name"
# ↑ 覆盖后输出里的应用名变成什么？这就是最高优先级的 extra-vars。

# 4. 查看某台机器最终生效的所有变量（调试神器）
ansible-inventory -i inventory.yml --host mybox | head -30
```

打开三个文件对照阅读：

- `vars-basic.yml`：task 级 vars 与 play 级 vars
- `vars-groups.yml`：group_vars 的自动加载
- `inventory.yml`：mybox 属于 `workstations` 组

## 3. 常见坑

1. **`-e` 传含空格/引号的值**：整体加引号 `-e 'msg="hello world"'`，或写 JSON `-e '{"a": 1}'`。
2. **group_vars 文件名拼错**（如目录名和组名不一致）→ 静默不加载。用 `--host` 查看最终变量确认。
3. **在 YAML 里写 `{{ }}` 时值以 `{` 开头** → 整个值要加引号，否则 YAML 解析歧义。
4. **变量作用域错觉**：`vars:` 定义在 play 里，role 内部也能用；但定义在 task 里只有该 task 可见。
5. **`host_vars/` 与 `group_vars/` 同名** → 主机层赢（离主机更近）；但两处都定义同一个变量时
   很容易让后人误判生效来源，团队里建议"一个变量只在一处定义"（第 1 节末尾也提过）。

## 4. 练习

1. 运行 `vars-groups.yml`，输出里的 `env_name` 来自哪里？把它临时改成 `staging` 再跑（用 -e），验证优先级结论。
   **进阶验证（推荐做）**：跑 `ansible-inventory -i inventory.yml --host mybox`，看 `env_name` 是否出现在里面；
   再加 `-e "env_name=staging"` 跑 playbook，看输出是否变。**两个工具各能"看到"哪一层变量**，
   是本练习真正想让你建立的直觉（见下方提示框）。
2. 创建 `exercise.yml`：定义一个变量 `deploy_dir`，让 `file` 模块创建 `{{ deploy_dir }}` 目录；
   然后用 `-e` 覆盖成 `/tmp/lab5-override`，验证目录建在了覆盖后的位置。
   两个注意点：① YAML 里 `path: "{{ deploy_dir }}"` 的 **引号必须保留**（以 `{` 开头的值不加引号会解析歧义，见常见坑 3）；
   ② 建完用 `ls -d /tmp/lab5 /tmp/lab5-override` 确认两次分别建在了不同位置——
   "目录真的建到覆盖后的路径了"才算验证成功，光看输出不够。
3. 思考题：CI 里想临时把"部署环境"从 staging 改成 canary，但不改代码仓库，最佳做法是什么？

> 验证优先级的小技巧：`ansible-inventory -i inventory.yml --host mybox` 看到的是
> **清单层** 的变量（inventory + group_vars/host_vars），**不包含** playbook 里的 `vars:`。
> 想看 play/task 层定义的值，得在 playbook 里用 `debug` 把它打印出来（本 lab 就是这么做的）。
> 所以：`--host` 能看到 → 说明它在清单层；`--host` 看不到但 playbook 输出里有 → 它在 play/task 层。

<details markdown="block">
<summary>参考答案</summary>

1. `env_name` 来自 `group_vars/workstations.yml`（目录约定自动加载）。`-e "env_name=staging"` 后输出变为 staging——命令行 extra-vars 优先级高于 group_vars。
   注意 `--host` 的输出里 `env_name` 是 `development`（清单层原值），而 playbook 输出里是 `staging`（`-e` 覆盖后）——这正好说明两个命令看的是不同的层。
2. 见 `lab/exercise-answer.yml`。运行 `ansible-playbook -i inventory.yml exercise.yml` 建出 `/tmp/lab5`；再 `-e "deploy_dir=/tmp/lab5-override"` 建出覆盖路径。
3. 用 `-e`（extra-vars）传入：`ansible-playbook -i inv.yml deploy.yml -e "env_name=canary"`。这正是 extra-vars 设计出来最高频的用途：代码不动、清单不动，执行时注入。

</details>

---

**下一站**：[Unit 06 · Facts：让 Playbook 感知目标机器](../unit-06-facts/README.md)
