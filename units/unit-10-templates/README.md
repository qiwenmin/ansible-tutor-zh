# Unit 10 · 模板 Jinja2：配置文件动态生成

> - **预计时长**：20 分钟
> - **前置要求**：Unit 05（变量）、Unit 08（循环）完成
> - **学习目标**：
>   1. 掌握 `template` 模块与 `.j2` 文件的基本用法
>   2. 掌握 Jinja2 在配置模板中的常用构造：变量、默认值、条件、循环
>   3. 理解"模板即代码"：配置文件的版本化管理
>   4. 知道 `--check` 下模板的干跑行为

---

## 1. 知识：copy vs template

| 模块 | 用途 |
|------|------|
| `copy` | 静态文件原样拷贝，或 `content` 给一小段字符串 |
| `template` | 用 Jinja2 渲染 `.j2` 模板后写入目标——**配置动态化的核心** |

> `src` 的查找路径：在 role 里时相对 `templates/`；不在 role 里时，
> 相对 playbook 同级目录，或 `templates/` 子目录（本 lab 就是后者）。
> 写错路径的报错是 `Could not find or access ...`，先核对目录层级再看模板内容。

```yaml
- name: 渲染 nginx 配置
  ansible.builtin.template:
    src: nginx.conf.j2          # 相对于 role/templates/ 或 playbook 同级
    dest: /etc/nginx/nginx.conf
    mode: "0640"
  notify: reload nginx
```

模板里就是 Jinja2 语法（前端同学会非常眼熟，类似 Vue 模板 / Handlebars）：

```jinja
# 变量与默认值
server_name {{ app_name | default('myapp') }};
port {{ http_port }};

{# 注释 #}
{% if env_name == "production" %}
worker_processes {{ ansible_processor_vcpus }};
{% else %}
worker_processes 1;
{% endif %}

{% for upstream in upstreams %}
server {{ upstream.host }}:{{ upstream.port }};
{% endfor %}
```

常用过滤器速查：`default`、`trim`、`upper/lower`、`join`、`list`、`to_json`、`b64encode`、`basename/dirname`。

> 预告：unit-08 的练习答案里用到了 `basename` 过滤器（从路径取文件名），
> 当时没展开——它属于 Jinja2/Ansible 通用过滤器，在模板里同样可用。

**开发心法**：模板就是代码——放进 git、review、用真实变量值本地渲染验证，不要在线上"盲改"。

> **和 unit-14 的关系**：unit-14 的 `app.conf.j2` 与本 lab 的 **同名但不是同一个文件**
> （变量名不同：unit-10 用 `env_name`/`http_port`，unit-14 用 `app_env`/`app_port`，
> 段名也不同）。这是故意的——unit-10 练"模板语法"，unit-14 练"role 工程化"，
> 两份模板各自服务一个目标。别指望它们能互相替换。

## 2. 实践

```bash
cd units/unit-10-templates/lab

# 1. 基础渲染
ansible-playbook -i inventory.yml template-basic.yml
cat /tmp/lab10/app.conf

# 2. 换变量再渲染，体会"同一模板、不同环境"
ansible-playbook -i inventory.yml template-basic.yml -e "env_name=production"
cat /tmp/lab10/app.conf

# 3. 干跑：template 模块在 --check 下会显示将生成的内容差异（配合 --diff）
ansible-playbook -i inventory.yml template-basic.yml --check --diff -e "env_name=staging"
```

对照 `templates/app.conf.j2` 和两次输出，找出哪些行随变量变化。

## 3. 常见坑

1. **模板文件后缀**：惯例 `.j2`，但模板引擎不看后缀，看的是你用了 `template` 模块。
2. **缩进敏感**：`{% %}` 标签单独占一行时会留下空行/空格——配置格式严格时用 `{%- -%}` 控制空白（Jinja2 的 whitespace control）。
3. **渲染结果不可控地变了**：模板改动 = 配置改动。上线前 `--check --diff` 先看差异。
4. **`dest` 权限**：敏感配置（含密钥）记得 `mode: "0600"` + `owner`。
5. **嵌套引号**：`{{ dict["key"] }}` 在双引号 YAML 值里会打架——改用 `{{ dict.key }}` 或整体单引号。
6. **渲染结果直接上线风险**：模板模块支持 `validate: <命令>`，渲染到临时文件后先跑
   校验命令（如 `nginx -t -c %s`），不通过就不落盘——生产项目的 nginx/ssh 配置模板建议加上。
7. **模板里用了 facts，却为了提速关了 `gather_facts`** → 渲染走 `| default(...)` 兜底值，
   结果"能跑但不对"（本 lab 的 `app.conf.j2` 就用了 `ansible_processor_vcpus`）。
   提速前确认模板/任务里没有 facts 依赖，或改用 `gather_subset` 只采需要的字段。
8. **渲染后内容对不上**：多半是变量没按你想的来源生效（命令行 `-e` 会盖掉 playbook vars
   和 group_vars）。用 `-e` 改完发现文件没变时，先确认改的是不是同一个变量名。

## 4. 练习

1. 观察 + 验证：打开 `templates/app.conf.j2`，找出随变量变化的 **所有** 位置
   （提示：有两处 `{% if %}` 和一处 `{% for %}`）。
   然后用 `-e` 分别以 development / production 渲染两次，
   `diff` 两份 `/tmp/lab10/app.conf`，确认每处条件/循环的行为与你在模板里读到的一致。
2. 改造练习：给模板新增 `[cache]` 段，host 来自变量 `cache_host`（默认 `localhost`），
   仅当 `env_name == "production"` 时输出；同步在 playbook 的 vars 里加默认值。
3. 思考题：什么情况下你会选择 `copy + content` 而不是 `template`？
   （提示：看 unit-09 的 lab——它的 `copy` 内容里也嵌了变量 `{{ config_version }}`，
   但整份配置只有那一行会变、也没有任何循环/条件，用 `copy` 反而更直白；
   一旦变化点多于一个或需要分支，就该换 `template`。）

<details markdown="block">
<summary>参考答案</summary>

1. development 渲染结果 **没有** `[database]` 段；production 有
   （`host = localhost`、`ssl = true`）。另外 `worker_processes` 也随环境变化：
   production 分支用 `{{ ansible_processor_vcpus | default(2) }}`（按 CPU 核数），
   其余环境固定为 1；`log_level` 相应地是 `warn` / `debug`。
2. 见 `lab/exercise-answer.yml`（playbook 侧）+ 下面这段模板侧写法：
   `{% if env_name == "production" %}` 包裹 `[cache]` 段，host 用
   `{{ cache_host | default('localhost') }}`；playbook vars 里再加一个
   `cache_host: localhost` 作为显式默认值——两边都写是 **双重保险**：
   模板的 `default` 保证"忘了定义变量也能渲染"，playbook vars 保证"值有据可查、可被 -e 覆盖"。
3. 一次性、无变量、内容极短的字符串用 `copy: content` 更直白；任何"随环境变化"的内容都应该进模板。判断标准：内容里出现变量需求 → template。

</details>

---

**下一站**：[Unit 11 · Roles：项目结构化的标准答案](../unit-11-roles/README.md)