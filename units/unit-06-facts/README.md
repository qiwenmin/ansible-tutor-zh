# Unit 06 · Facts：让 Playbook 感知目标机器

> - **预计时长**：15 分钟
> - **前置要求**：Unit 04、Unit 05 完成
> - **与 Unit 05 的分工**：Unit 05 的变量是你定义的；本单元的 facts 是 **Ansible 在 play 开始时自动采集** 的目标机信息（OS、内核、IP、内存、磁盘…），存进 `ansible_*` 变量。
> - **学习目标**：
>   1. 理解 facts 的采集时机与 `gather_facts`
>   2. 会用常用 facts 变量做跨发行版适配
>   3. 会用 `register` 把任务结果变成变量
>   4. 知道 `setup` 模块与子集采集

---

## 1. 知识：facts 基础

- Play 默认执行第一个任务前采集 facts（可用 `gather_facts: false` 关闭以提速）。
- 采集结果是一棵 `ansible_facts` 字典，同时展开为 `ansible_` 前缀变量。
  （网上老教程里的 `ansible_local_facts`、以及"不展开的 `ansible_` 写法"已逐步废弃，
  新代码直接用 `ansible_facts.xxx` 或展开后的 `ansible_xxx` 即可。）
- 常用字段（以本机实际值为准）：

| 变量 | 含义 |
|------|------|
| `ansible_distribution` | 发行版名，如 `Ubuntu`、`CentOS` |
| `ansible_distribution_major_version` | 主版本号（`show-facts.yml` 里用的是带小版本的 `ansible_distribution_version`）|
| `ansible_os_family` | 家族：`Debian` / `RedHat` / `MacOS`（macOS 也是合法目标）——写跨发行版 Playbook 的关键 |
| `ansible_kernel` | 内核版本 |
| `ansible_processor_vcpus` | CPU 核数 |
| `ansible_memtotal_mb` | 总内存 MB |
| `ansible_default_ipv4.address` | 默认网卡 IPv4 |
| `ansible_nodename` | 主机名（内核报告的完整节点名）|

> 完整字段随平台而异，最可靠的查看方式就是本单元的 lab：`debug: var=ansible_facts` 全量打印。
>
> **仓库的约定**：讲义里凡是写出字段名的地方，`show-facts.yml` 都会真的打印它一次。
> 这条由 `tools/check_links.py` 的第 5 项检查自动把关（讲义引用了某个 `ansible_*` 字段，
> 但任何 lab 里都没出现过 → 报 `UNKNOWN FACT`）。它已经抓出过若干次"字段名记错/写飘"的问题。

### register：任务结果也是变量

```yaml
- name: 检查文件是否存在
  ansible.builtin.stat:
    path: /etc/shadow
  register: shadow_stat        # 结果对象

- name: 用结果做判断
  ansible.builtin.debug:
    msg: "存在={{ shadow_stat.stat.exists }}"
  # 对象里还有 size、mode、mtime 等字段
```

## 2. 实践

```bash
cd units/unit-06-facts/lab

# 1. 打印全量 facts（输出很长，重点看结构）
ansible-playbook -i inventory.yml show-facts.yml

# 2. 用 facts 做"跨发行版"决策（本 lab 只演示判断逻辑，不真的装包）
ansible-playbook -i inventory.yml adapt.yml

# 3. 部分执行体验：从第二个任务开始跑（unit-13 会系统讲调试工具箱）
ansible-playbook -i inventory.yml show-facts.yml --start-at-task="只挑常用字段看"
# 大型项目里 gather_facts: false + 按需 setup 是常见提速手段（本单元不展开）
```

阅读 `adapt.yml`，注意它如何只用 facts 判断、不调用任何发行版特有命令——这就是"一份 Playbook 管多种机器"的基础。

## 3. 常见坑

1. **`gather_facts: false` 后引用 `ansible_*`** → undefined 报错。提速和用 facts 只能二选一（或按需采集子集：`gather_facts: smart` + `gather_subset: ["!all", "hardware"]`）。
   > 一个容易踩的细节：`gather_facts: smart` 的含义是"**缓存过就不再采**"（需要配
   > `fact_caching`，见下面第 3 条），**不是"只采一部分"**；要按子集采得用 `gather_subset`。
   > 另外 unit-10 的模板里用了 facts，关采集会让模板静默走 `default()` 兜底值（"能跑但不对"）。
2. **register 的变量名打错** → 后续引用 undefined。Ansible 不会校验拼写，跑到才炸——名字用 `xxx_result` 这类统一后缀降低出错率。
3. **facts 缓存**：`fact_caching` 配置（本教程不展开）可让 facts 跨次执行复用，大规模集群时再学。
   它是 `gather_facts: smart` 生效的前提——没配缓存却写 smart，行为等同 always。

## 4. 练习

1. 运行 `show-facts.yml`，找到本机：`ansible_os_family`、`ansible_memtotal_mb`、`ansible_default_ipv4.address` 三个值。
2. 修改 `adapt.yml`，增加一个分支：如果是 macOS，打印 "macOS 路径"。
   提示：macOS 的 `ansible_os_family` 是 `MacOS`（不是 Darwin；`Darwin` 是
   `ansible_system` 或内核相关的字段）。先跑 show-facts 确认你机器上的实际字段值，
   **不要背字段名**；然后用 `when: ansible_os_family == "MacOS"`（或你实测到的值）写分支，
   并把"其它系统"分支的排除列表同步加上 MacOS。
3. 写一个 `df-check.yml`（新文件）：用 `register` 捕获 `df -P /` 的输出，打印根分区使用率。
   两个注意点：① `df -h` 的列会随文件系统名长度换行，`df -P`（POSIX 格式）列数固定，
   更适合脚本解析；② `command` 模块按空格切分参数，`-P` 作为独立参数是安全的，
   但如果你要用管道/通配符就得换 `shell` 模块（unit-03 讲过）。
   动手前先跑 `ansible localhost -m command -a "df -P /" -c local` 看一眼真实输出。

<details markdown="block">
<summary>参考答案</summary>

1. 见实际输出（值因机器而异）。
2. 关键是"先查再写"：facts 字段名随平台变化，用 debug 打印确认后再写 `when`。这正是 Ansible 跨平台脚本的正确开发流程。
3. 见 `lab/exercise-answer.yml`。骨架是：`command: df -P /` + `register: df_result`
   （`-P` 是 POSIX 格式，列数固定，比 `df -h` 好解析），再取 `df_result.stdout_lines[1]`
   （第 2 行是数据行，第 1 行是表头）。`stdout_lines` 已经是按行切好的列表，比手动 split 优雅。
   只要使用率就再加 `| split()[4]`，得到形如 `42%` 的字符串；
   想要纯数字再 `| replace('%','') | int`。答案里还带了 `changed_when: false`（只读命令）。

</details>

---

**下一站**：[Unit 07 · 条件判断 when：按情况执行](../unit-07-when/README.md)