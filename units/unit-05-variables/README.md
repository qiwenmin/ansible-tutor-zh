# Unit 05 · 变量与优先级：配置从哪来

> **预计时长**：20 分钟
> **前置要求**：Unit 04 完成
> **与 Unit 06 的分工**：本单元讲**你显式定义的变量**（inventory、vars 文件、命令行…）；Unit 06 讲 **Ansible 自动采集的 facts**。两者都叫"变量"，但来源不同。
> **学习目标**：
> 1. 掌握变量定义与引用语法 `{{ }}`
> 2. 理解变量来源的优先级（至少记住最常撞车的几个）
> 3. 会用 `group_vars` / `host_vars` 做环境化配置
> 4. 会用 `-e` 在命令行临时覆盖

---

## 1. 知识：变量从哪来（优先级）

同一变量可能在多处定义，**高优先级覆盖低优先级**。下表是官方优先级的“日常够用版”
（官方共 20+ 级，完整表见官方文档 playbook_guide/playbooks_variables）。
**同一列内数字越小优先级越高；不同列之间按“变量定义在哪一层”整体比较：**

| 层 | 来源（优先级低 → 高） |
|----|----------------------|
| inventory 层 | 主机行内变量 < `group_vars/all` < `group_vars/<组>` < `host_vars/<主机>` |
| play/role 层 | role defaults < inventory 各层 < play vars < role vars < task vars |
| 执行层 | playbooks 中 `vars_files` < role 参数（roles: 段传入的 vars） < task 参数 |
| 命令行 | `--extra-vars (-e)` 最高，覆盖一切 |

> **核心直觉：越靠近“本次执行的意图”（-e、task），优先级越高；
> 而 role defaults 设计为“可被任何环境配置覆盖的默认值”。**
> 日常最常撞车的三组：`-e` > `host_vars/group_vars` > `role defaults`；
> `task vars` > `play vars`；`role vars` > `group_vars`。记住这三组就够应对 95% 场景。

### 引用语法

> 下面是片段速查（嵌在 task 里看），不是独立文件；task 完整写法见 unit-04。

```yaml
- name: 演示引用语法
  ansible.builtin.debug:
    msg: "端口是 {{ http_port }}"        # 插值（也可写 "{{ 'a' if flag else 'b' }}" 这类表达式）
  when: http_port is defined           # 测试（tests）；when 里不加 {{ }}，见 unit-07
```

常用过滤器（unit-10 模板里也会用，先混脸熟）：`default`、`upper/lower`、`join`、
`int/float`、`trim`、`list`、`to_json`。完整清单用 `ansible-doc <模块>` 查模块文档底部。

> 想把表达式结果存成变量复用（而不是在多处重复写长表达式），用 `ansible.builtin.set_fact`：
>
> ```yaml
> - name: 把拼出来的路径存成变量
>   ansible.builtin.set_fact:
>     app_dir: "{{ deploy_root }}/{{ env_name }}"
> ```
>
> 它与 `vars:` 的区别：`set_fact` 是**运行时**赋值（能引用 register/facts 结果），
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
5. **`host_vars/` 与 `group_vars/` 同名**：主机变量会赢（离主机更近）；
   但两处都定义同一个变量时很容易让后人误判生效来源，团队里建议“一个变量只在一处定义”。

## 4. 练习

1. 运行 `vars-groups.yml`，输出里的 `env_name` 来自哪里？把它临时改成 `staging` 再跑（用 -e），验证优先级结论。
2. 创建 `exercise.yml`：定义一个变量 `deploy_dir`，让 `file` 模块创建 `{{ deploy_dir }}` 目录；然后用 `-e` 覆盖成 `/tmp/lab5-override`，验证目录建在了覆盖后的位置。
3. 思考题：CI 里想临时把“部署环境”从 staging 改成 canary，但不改代码仓库，最佳做法是什么？

> 验证优先级的小技巧：`ansible-inventory -i inventory.yml --host mybox` 看到的是
> **清单层**的变量（inventory + group_vars/host_vars），**不包含** playbook 里的 `vars:`。
> 想看 play/task 层定义的值，得在 playbook 里用 `debug` 把它打印出来（本 lab 就是这么做的）。

<details>
<summary>参考答案</summary>

1. `env_name` 来自 `group_vars/workstations.yml`（目录约定自动加载）。`-e "env_name=staging"` 后输出变为 staging——命令行 extra-vars 优先级高于 group_vars。
2. 见 `lab/exercise-answer.yml`。运行 `ansible-playbook -i inventory.yml exercise.yml` 建出 `/tmp/lab5`；再 `-e "deploy_dir=/tmp/lab5-override"` 建出覆盖路径。
3. 用 `-e`（extra-vars）传入：`ansible-playbook -i inv.yml deploy.yml -e "env_name=canary"`。这正是 extra-vars 设计出来最高频的用途：代码不动、清单不动，执行时注入。

</details>

---
**下一站**：[Unit 06 · Facts：让 Playbook 感知目标机器](../unit-06-facts/README.md)