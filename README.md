# Ansible 自动运维实战教程

[**🚀 开始学习 → Unit 00 环境准备**](units/unit-00-setup/README.md)

> - **目标读者**：有经验的全栈工程师（熟悉 Linux、SSH、脚本、CI/CD），但没有 Ansible 经验。
> - **设计原则**：碎片化学习 —— 每个单元 10\~30 分钟可完成（大部分 10\~25 分钟，
>   仅 unit-14 终项目 30 分钟），知识 + 动手实践一体，每个单元独立保存。

## 这本教程有什么不同

市面上 Ansible 教程很多，这本的目标读者很窄：**已有工程经验、但没接触过 Ansible 的人**。
因此它不教你"什么是服务器"，而是直接把你已经会的东西（SSH、配置管理、CI/CD）
映射到 Ansible 的概念上。几个刻意为之的不同：

- **全部实验本机可跑，零外部依赖**。不需要云主机、不需要 SSH、不需要 root。
  所有练习用 `ansible_connection: local` 在本机回环完成，产物写在 `/tmp/lab<单元号>`，
  10 分钟就能跑通第一个 playbook。很多教程上来就让你准备两台虚拟机，
  光环境就把学习热情磨没了。

- **每单元 10\~30 分钟，为碎片时间设计**。你可以等车、午休、睡前学一个单元，
  每个单元独立成篇（知识 → 实践 → 常见坑 → 练习 → 参考答案），
  不需要从头到尾连贯阅读。也有"最小可用路径"帮你跳过纯概念单元。

- **练习都带参考答案，且答案可验证**。每个要求你动手的练习都附带
  `lab/exercise-answer.yml`，你能立刻对照自己的结果，不用对着屏幕干瞪眼。

- **把"坑"当成正课**。每单元有专门的"常见坑"小节，讲那些官方文档不会告诉你、
  但实际一定会撞上的问题（比如变量优先级怎么就乱了、handler 为什么没触发）。
  还有一份 14 类的报错速查表，按报错信息反查原因。

- **工程化视角，不只讲语法**。Roles 怎么组织、密钥怎么用 Vault 管、
  怎么保证幂等性放心重跑、怎么迁移到真实服务器——这些"语法之外"的东西
  才是运维日常真正要的，这本教程花了相当篇幅。

- **内容与工具链分离，可验证**。教程是纯 Markdown，配套 22 项一致性检查
  和静态站点/EPUB 两种产物。你改任何一篇讲义，跑一遍检查就知道有没有破坏一致性——
  这本教程本身就是" dogfooding "：用它自己倡导的"自动化校验"来保证质量。

> 本教程在 **Pi Agent** 下用 **qwen4:35b-a3b** 模型制作。

---

## 教程结构

| 阶段 | 单元 | 主题 | 预计时长 |
|------|------|------|---------|
| 一、入门 | 00 | 学习环境与快速体验 | 15 min |
| 一、入门 | 01 | Ansible 是什么：从全栈工程师视角理解 | 10 min |
| 一、入门 | 02 | Inventory：目标机器清单 | 20 min |
| 一、入门 | 03 | ad-hoc 命令：不写文件也能自动化 | 15 min |
| 一、入门 | 04 | 第一个 Playbook：Hello Ops | 20 min |
| 二、核心 | 05 | 变量与优先级：配置从哪来 | 20 min |
| 二、核心 | 06 | Facts：让 Playbook 感知目标机器 | 15 min |
| 二、核心 | 07 | 条件判断 when：按情况执行 | 15 min |
| 二、核心 | 08 | 循环 loop：批量重复的正确姿势 | 15 min |
| 二、核心 | 09 | Handlers：只在变化时触发 | 15 min |
| 三、工程化 | 10 | 模板 Jinja2：配置文件动态生成 | 20 min |
| 三、工程化 | 11 | Roles：项目结构化的标准答案 | 25 min |
| 三、工程化 | 12 | Vault 与密钥管理：不要明文提交密码 | 20 min |
| 三、工程化 | 13 | 幂等性与错误处理：放心重跑 | 20 min |
| 三、工程化 | 14 | 综合实战：一套 Web 服务器的完整初始化 | 30 min |

## 目录约定

```text
ansible-tutor/
├── README.md            # 本文件（总览 + 学习路线）
├── CHANGELOG.md         # 迭代记录（每次优化的评估与决策）
├── units/
│   └── unit-XX-xxx/     # 每个学习单元独立目录
│       ├── README.md    # 单元讲义（知识 + 步骤 + 练习 + 答案）
│       └── lab/         # 可直接运行的实践文件
├── resources/
│   ├── references.md    # 参考资料汇总（官方文档等）
│   ├── troubleshooting.md  # 常见报错速查表（14 类，含迁移真实服务器）
│   └── cheatsheet.md    # 30 秒速记卡（复习用）
├── tools/
│   ├── validate_lab.py  # lab YAML 语法校验
│   ├── check_links.py   # 二十二项一致性检查（见下方表格）
│   ├── build_site.py    # 静态站点构建（Zensical 封装）
│   └── build_epub.py    # EPUB 电子书构建（pandoc 封装）
├── zensical.toml        # 站点配置（导航/主题/扩展/离线化）
└── requirements.txt     # 第三方依赖（装进项目 .venv）
```

## 学习路线建议

- **完整路径**：00 → 01 → 02 → … → 14 按序学（单元间有依赖递进）。
- **最小可用路径**（跳过纯概念/已熟悉的内容）：00 → 02 → 03 → 04 → 05 → 07 → 08 → 10，
  学完能写日常运维 Playbook；01/06/09/11\~14 后续补上。
- **复习路径**：直接看 [resources/cheatsheet.md](resources/cheatsheet.md)（一页速记卡）。
- 每个单元开头有 **前置要求** 和 **学习目标**，可独立学习，但建议按序。

## 一个重要说明

本教程全部实践都在 **本地回环** 上完成（清单里 `ansible_connection: local`，
主机别名 mybox 就是本机），不需要云主机、不需要 SSH、不需要 root。
产物统一写在 `/tmp/lab<NN>` 下（**NN = 单元号**，如 unit-08 的 lab 写 `/tmp/lab8`），
这样既能一眼看出是哪个单元的产物，清理也简单：`rm -rf /tmp/lab*`。
迁移到真实服务器的步骤见 [troubleshooting 第 12 类](resources/troubleshooting.md)。

## 工具链

所有第三方依赖装在 **项目自带的虚拟环境** 里，不污染系统环境：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

修改教程后请跑一遍回归检查：

```bash
.venv/bin/python tools/validate_lab.py   # lab YAML 语法校验
.venv/bin/python tools/check_links.py    # 二十二项一致性检查（见下方说明）
.venv/bin/python tools/build_site.py --check   # 站点严格校验（坏链接即失败）
```

`check_links.py` 依次检查这 22 类问题，任一项非 0 即以非零码退出（可直接接进 CI）：

| # | 检查项 | 抓什么 |
|---|--------|--------|
| 1 | 相对链接 | README/资源页里指向不存在文件的 Markdown 链接 |
| 2 | lab 引用 | 讲义里 `` `lab/xxx` `` 提到的文件是否存在（练习"新建"文件除外） |
| 3 | yaml 代码块 | 讲义示例是否合法 YAML（`safe_load`） |
| 4 | bash 代码块 | `bash -n` 语法；并单独报"含 `<占位符>` 却标成 bash" |
| 5 | facts 字段 | 讲义引用的 `ansible_*` 是否在任何 lab 里真实出现过 |
| 6 | 路线图元信息 | 顶层 README 的单元数/时长 vs 各单元"预计时长" |
| 7 | 练习编号 | 各 README 练习/自测小节编号是否 1..n 连续 |
| 8 | playbook hosts | `hosts:` 指向的组/主机是否在清单里存在 |
| 9 | 产物目录约定 | lab 里的 `/tmp/labX` 编号是否与单元号一致 |
| 10 | 单元交叉引用 | `unit-NN · 标题` 形式的引用是否与真实单元标题一致 |
| 11 | 练习编号指代 | 讲义里"练习 N / 自测 N"不超过该单元实际题目数 |
| 12 | 代码围栏 | 围栏必须标注语言（yaml/bash/text）且成对闭合 |
| 13 | 围栏语言白名单 | 只允许 `yaml`/`bash`/`text`；`ini`/`jinja` 属显式豁免 |
| 14 | 常见坑编号 | 各 README"常见坑"小节的 `**N.**` 条目从 1 开始连续 |
| 15 | 自指计数 | README 里"N 项检查/N 类问题"必须等于上表实际行数 |
| 16 | 练习答案文件 | 讲义答案里指向 `lab/exercise-answer.yml` 的单元，该文件必须存在 |
| 17 | Tab 缩进 | lab YAML 里出现 Tab 缩进时报行号（可读版报错） |
| 18 | lab 目录存在 | 除 unit-01/03 外，每个单元的 `lab/` 必须存在且非空 |
| 19 | 下一站链接 | 每个单元 README 结尾必须有"下一站"或结业提示 |
| 20 | lab 文件名 | 讲义里裸文件名引用（如 `` `handlers.yml` ``）必须在该单元 lab/ 下真实存在 |
| 21 | 站点答案渲染 | 构建产物里每个单元的 `<details>` 必须解析成 `<ol>`/`<ul>`（防 md_in_html 配置回退） |
| 22 | 站点目录链接 | 构建产物里不允许纯目录链接（防 file:// 打开需二次点击） |

接入 CI 的形态（任选其一即可，两个工具都很轻）：

```yaml
# .github/workflows/lint.yml（示意）
name: lint
on: [push, pull_request]
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install pyyaml
      - run: python3 tools/validate_lab.py
      - run: python3 tools/check_links.py
```

## 静态网站

教程可以构建成 **零依赖静态网站**：纯 HTML/CSS/JS，不引 CDN、不需要服务器，
任何有浏览器的设备（含离线）都能读。站点生成使用成熟开源工具
[Zensical](https://zensical.org/)（Material for MkDocs 原团队的继任者），
我们只维护配置与内容，不自己实现 Markdown 解析。

```bash
.venv/bin/python tools/build_site.py           # 构建到 site/
.venv/bin/python tools/build_site.py --serve   # 构建并本地预览 http://127.0.0.1:8000
.venv/bin/python tools/build_site.py --check   # 严格校验（坏链接/坏锚点即失败）
.venv/bin/python tools/build_site.py --all     # 严格构建 + 全部回归检查
```

站点的关键特性（都在 `zensical.toml` 里配置，无需写代码）：

- **单一信息源**：内容只存在于 Markdown；`docs_dir` 指向仓库根，
  讲义里的相对链接在 GitHub 和站内都能直接跳，不需要为建站改写任何链接。
- **构建即校验**：严格模式下坏链接/坏锚点直接让构建失败，不会悄悄发布坏站点。
- **完全离线**：`privacy` 插件在构建期把 Google Fonts 下载到站点内，
  产出零外链页面；中文使用系统字体栈，不额外下载几百 KB 字形。
- **站内搜索**：索引构建期生成（lunr），运行时纯本地 JS，离线可用。
- **lab 文件也发布**：讲义里大量"打开这个文件看"的指引，
  站内能直接读到 `lab/` 下的 YAML/J2 原文。

`site/` 是纯派生产物，已加入 `.gitignore`——内容改动后重跑构建即可，
不会在 git 里制造无意义 diff。

## EPUB 电子书

同一套 Markdown 还能构建成 **EPUB 电子书**，适合在 Kindle / 手机 /
平板等电子墨水屏或移动端阅读器上阅读。生成使用成熟工具 **pandoc**
（系统安装：`sudo pacman -S pandoc` / `sudo apt install pandoc`），
我们不自己实现 Markdown 解析。

```bash
python3 tools/build_epub.py           # 生成 epub/ansible-tutor.epub
python3 tools/build_epub.py --check   # 生成后用 epubcheck 校验（若已安装）
```

章节结构：README 总览 + 15 个单元（每单元一章）+ 3 个资源页作为附录，
自动生成目录。自定义 CSS（`tools/epub_assets/style.css`）针对中文阅读
优化：系统中文字体栈、代码块自动换行（墨水屏不横向滚动）、
折叠答案保底可见。`epub/` 是纯派生产物，已加入 `.gitignore`。

依赖说明：`check_links.py` 在零依赖的纯系统 `python3` 下也能跑——
缺 pyyaml 时自动跳过第 3 项（yaml 代码块）与第 8 项（playbook hosts，需要解析 YAML），
找不到 `bash` 时跳过第 4 项（bash 代码块），**其余各项照常执行**；
要得到完整校验，装一个 pyyaml 即可：

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/validate_lab.py
.venv/bin/python tools/check_links.py
```

版本管理：本仓库用 git 管理，每次迭代一个提交，遵循约定式提交规范
（feat / fix / docs / refactor / chore），迭代细节见 CHANGELOG.md。
版本号以提交信息中的标注为准，连续不跳号（规则见 CHANGELOG 头部）。

## 许可协议

本教程采用 **知识共享 署名-相同方式共享 4.0 国际许可协议（CC BY-SA 4.0）** 授权。
你可以自由共享与改编（含商业用途），但须署名并以相同协议共享衍生作品。

- 简明说明（人类可读）：[LICENSE-CC-BY-SA-4.0.md](LICENSE-CC-BY-SA-4.0.md)
- 完整法律文本：[LICENSE](LICENSE)
- 官方页面：<https://creativecommons.org/licenses/by-sa/4.0/>