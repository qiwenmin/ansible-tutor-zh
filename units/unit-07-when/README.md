# Unit 07 · 条件判断 when：按情况执行

> - **预计时长**：15 分钟
> - **前置要求**：Unit 05、Unit 06 完成
> - **学习目标**：
>   1. 掌握 `when` 的表达式写法
>   2. 掌握常用判断：比较、`is defined`、`in/not in`、逻辑组合
>   3. 理解 when 与 `block` 的组合（条件写在 block 上，内部任务共享）
>   4. 知道 `failed_when` / `changed_when` 的区别（unit-13 深入）

---

## 1. 知识

`when` 给 task 加执行条件，**条件为假则跳过（skipped），不算失败**：

```yaml
- name: 只在生产环境执行
  ansible.builtin.debug:
    msg: "production only"
  when: env_name == "production"
```

### 表达式语法要点

- `when` 后面的表达式 **不需要** `{{ }}`（写了也兼容，但官方风格是不写）。
- 底层是 Jinja2 表达式 + Ansible 测试：

```yaml
when: ansible_os_family == "Debian"        # facts 字段（unit-06）
when: deploy_dir is not defined            # 变量可能不存在
when: item in ["a", "b", "c"]
when: (env_name == "prod" or env_name == "canary") and tier == "web"
when: ansible_memtotal_mb | int > 4096     # 注意类型：facts 有时是字符串
when: http_result.status_code == 200       # register 结果参与判断（register 见 unit-06）
# ↑ 注：status_code 来自 uri 模块（本教程未展开），这里只为说明"register 结果可以逐字段判断"；
#   unit-07 lab 里实际演示的是 stat 模块的 .stat.exists。
```

### 为什么 when 不用 `{{ }}`

`when` 的值整体被当作表达式解析。加 `{{ }}` 会把表达式变成"字符串插值"，某些复杂表达式（含 `|`、`is`）会出错。**记住：`msg:` 里用 `{{ }}`，`when:` 里不用。**

### 多条条件：列表 = and

```yaml
# 完整形态：一个 task 下只写一个 when，值是条件列表
- name: 只给 web 层的 prod 环境做一件事
  ansible.builtin.debug:
    msg: hit
  when:
    - env_name == "prod"
    - tier == "web"
# 等价于 and；or 要在单条表达式里用括号写
```

## 2. 实践

```bash
cd units/unit-07-when/lab

# 1. 基础条件
ansible-playbook -i inventory.yml when-basic.yml

# 2. 覆盖变量看分支切换
ansible-playbook -i inventory.yml when-basic.yml -e "env_name=production"

# 3. 条件组合 + register
ansible-playbook -i inventory.yml when-register.yml

# 4. block 包裹：一组任务共享同一条件
ansible-playbook -i inventory.yml when-block.yml
```

## 3. 常见坑

1. **`when` 里写了 `{{ }}` 又套引号** → 表达式变字符串比较，永远为假。
2. **数字 vs 字符串**：`when: count > 5` 中 count 若是字符串 `"10"`，比较行为异常。用 `| int` 显式转换。
3. **undefined 变量直接参与比较** → 报错中断。先 `is defined` 再比较，或用 `| default('')` 兜底。
4. **when 作用于整个 task**：它不能"部分执行"模块。需要分支多个动作时，写多个带 when 的 task，或用 block。
5. **条件表达式太长，一行读不动**：把复杂判断拆成变量再比：

   ```yaml
   - name: 先算出布尔量，再用于条件
     ansible.builtin.set_fact:
       needs_restart: "{{ (config_changed.rc == 0) and (env_name == 'production') }}"

   - name: 再用这个布尔量决定跳不跳
     ansible.builtin.debug:
       msg: restarting
     when: needs_restart
   ```

   （`set_fact` 在本教程其余章节没有再用到，这里当作"可读性技巧"提前让你混个脸熟：
   它把表达式的结果存成变量，作用域是 **当前主机 + 当前 play**，不会跨 play 传播。）

## 4. 练习

1. 运行 `when-basic.yml` 两次（默认 / `-e env_name=production`），确认 skipped 数量变化。
2. 写 `exercise.yml`：仅当 `/tmp/lab7-marker` 存在时才打印其内容。
   做法：`stat` + `register` + `when: marker.stat.exists`；读文件内容用 `slurp` 模块
   （它把内容 base64 读回，打印前要 `| b64decode`）。
   **验证要覆盖两个分支**：先 `touch /tmp/lab7-marker` 并写入一点内容，跑一次看"存在分支"；
   再 `rm` 掉它跑一次，看后面的任务是否 `skipped`、"不存在分支"的提示是否打印。
   只验证其中一个分支等于没验证——`when` 的 bug 恰恰藏在"假"的那一侧。
3. 思考题：`when` 判断为假的任务在 RECAP 里计入哪个计数？这对"巡检类 Playbook 的健康判断"有什么意义？

<details markdown="block">
<summary>参考答案</summary>

1. 默认 `env_name=development` 时，production 分支 skipped；`-e` 覆盖后变为执行，skipped 减少。
2. 见 `lab/exercise-answer.yml`。要点：`stat` 本身永远 ok（检查不存在也不报错），然后用 `when: marker.stat.exists` 控制后续。
   `slurp` 模块把目标文件内容读回来（base64 编码），所以打印前要 `b64decode`。
3. 计入 `skipped`。意义：巡检 Playbook 里大量任务按条件跳过是 **正常状态**，监控"failed/unreachable"才是告警依据；如果把 skipped 当失败处理会产生噪音。

</details>

---

**下一站**：[Unit 08 · 循环 loop：批量重复的正确姿势](../unit-08-loops/README.md)