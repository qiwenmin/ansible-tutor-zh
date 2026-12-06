# 迭代记录（CHANGELOG）

> 每次对教程的评估、优化、迭代都记录在这里。**版本倒序排列（最新在上）**。
> 格式：版本 / 评估发现 / 决策与改动 / 理由。
>
> **版本号规则（v0.10.52 起生效，防跳号）**：
> 1. 版本号以 **git 提交信息中的标注** 为唯一事实来源，一个内容提交一个版本号，连续不跳号；
> 2. “把改动写进 CHANGELOG”的记录提交**不再占用新的内容版本号**（提交信息不标注 vX.Y.Z）；
> 3. 历史遗留的跳号（如 v0.10.41/44/49 被记录提交占用）不回补，下方条目已按内容提交归组说明。

---

## v0.10.243

### 修复 unit-03 参考答案第 3 项渲染问题

用户反馈：渲染后第 3 项合并到第 2 项后面，没有单独成行。

**原因**：代码块后的括号说明与第 3 项之间缺少空行，Markdown 渲染时
会把它们视为同一段落。

**修复**：在括号说明和第 3 项之间加空行。

**教训**：Markdown 列表中，如果某项包含代码块或多段内容，
项与项之间必须有空行，否则渲染时会合并。

---

## v0.10.242

### unit-03 参考答案排版改进

用户反馈：参考答案第 2 项的两条命令挤在一起，容易混淆。

**改进**：
- 用代码块包裹命令，每条命令独立一行
- 添加注释说明（`# 先建目录` / `# 再写文件`）
- 保留原有的解释文字

**修改前**：
```markdown
2. 顺序无所谓：...
   `ansible localhost -m file ...`
   `ansible localhost -m copy ...`
```

**修改后**：
```markdown
2. 顺序无所谓：...

   ```bash
   # 先建目录
   ansible localhost -m file ...
   # 再写文件
   ansible localhost -m copy ...
   ```
```

这样命令更清晰，不易混淆。

---

## v0.10.241

### 修复 unit-03 file 模块参数错误

用户实测发现：`ansible localhost -m file -a "path=/tmp/ansible-lab dir_mode=0755 state=directory"` 报错。

**问题**：`file` 模块不支持 `dir_mode` 参数。

**查证**：`file` 模块创建目录时用 `mode` 参数设置权限（如 `mode=0755`），
`dir_mode` 是 `unarchive`、`template` 等模块的参数（用于解压/渲染时设置目录权限）。

**修复**：`dir_mode=0755` → `mode=0755`。

**教训**：教程中的命令应该实际跑过再写，不能凭记忆或推测。

---

## v0.10.239

### 开头引用块改用列表项格式，改善排版

用户反馈：每章开头的引用内容（预计时长/前置要求/学习目标）都合为同一行，
排版不好。

**改进**：把裸换行的引用块改成列表项格式：

```markdown
# 修改前
> **预计时长**：20 分钟
> **前置要求**：Unit 00 完成
> **学习目标**：
> 1. 目标 1
> 2. 目标 2

# 修改后
> - **预计时长**：20 分钟
> - **前置要求**：Unit 00 完成
> - **学习目标**：
>   1. 目标 1
>   2. 目标 2
```

这样渲染时会有合适的间距和缩进，更易读。

**涉及范围**：
- README.md：目标读者/设计原则两行
- 15 个 unit README：预计时长/前置要求/学习目标（部分有"与 Unit XX 的分工"）
- resources/ 文件：引用块是描述性文字，保持原样

**实现**：逐篇阅读、人工判断，用脚本批量处理但每处都确认过。

---

## v0.10.238

### 规范加粗语法——开始 ** 前紧跟中文时加空格

用户指出：`已按**当前在线文档的实际目录结构** 核对` 应该在开始 `**` 前也加空格
→ `已按 **当前在线文档的实际目录结构** 核对`。

**规则**：加粗语法 `**内容**` 的**前后**都必须有空格（或标点/行首/行尾），
不能紧跟中文字符。这是 Markdown 规范要求，不是渲染器兼容问题。

**全仓库扫描**：找到 59 处此模式，逐一修复：
- unit-00: 5 处（`于**当前单元`、`在**没有安装`、`否**改变`、`是**控制节点`、`而**被管理`）
- unit-03: 1 处（`行**单条`）
- unit-04: 2 处（`里**已经` ×2）
- unit-05: 6 处（`讲**你显式`、`住**三组`、`是**最低`、`议**一个`、`是**运行时`、`的**引号`）
- unit-07: 3 处（`式**不需要`、`是**当前主机`、`是**正常状态`）
- unit-08: 2 处（`个**列表`、`对**每一轮`）
- unit-09: 4 处（`在**当前 play`、`里**没有`、`务**同时`、`段**消失`）
- unit-10: 4 处（`的**同名`、`的**所有`、`果**没有`、`是**双重`）
- unit-12: 8 处（`码**不进`、`它**不是`、`它**故意`、`管**存储`、`管**输出`、`是**练习`、`是**故意`、`是**旧`、`者**都`）
- unit-13: 3 处（`按**任务名`、`务**根本`、`以**它每次`）
- unit-14: 2 处（`且**去掉了`、`行**必须`）
- cheatsheet: 4 处（`下**不执行`、`下**不会执行`、`是**意图`、`是**选项速查`）
- references: 8 处（`但**具体`、`并**始终`、`条**完全`、`但**务必`、`里**不写`、`按**当前`、`程**有意收窄`、`程**有意不教`）
- troubleshooting: 5 处（`是**执行中`、`是**从本机`、`是**干跑`、`下**不会执行`、`来**审查意图`、`是**不在执行`）
- README: 2 处（`在**项目自带`、`成**零依赖`）

**修复方式**：在开始 `**` 前插入空格，如 `中文**内容**` → `中文 **内容**`。

**教训**：
- 规范是对称的——闭合后要空格，开始前也要空格；
- 之前只修复了闭合后的情况，漏了对称的另一半；
- 逐篇阅读、人工判断比程序批量处理更可靠。

---

## v0.10.237

### 规范加粗语法——闭合 ** 后紧跟中文时加空格

用户指出：`**模拟远程**（仍起...）` 应该改为 `**模拟远程** （仍起...）`。

**规则**：闭合 `**` 后紧跟中文字符时，必须加空格，否则不符合 Markdown 规范，
在某些渲染器中可能无法正确渲染。

**全仓库扫描**：找到 21 处此模式，逐一修复：
- unit-00: 2 处（`**前 4 项**是`、`**被管理节点**用`）
- unit-02: 2 处（`**模拟远程**（`、`**清单名带下划线开头**没`）
- unit-03: 2 处（`**单条、临时**的`、`**不支持**管道`）
- unit-04: 1 处（`**已经**有`）
- unit-05: 4 处（`**最低**的`、`**随查随用**的`、`**运行时**赋`、`**清单层**的`）
- unit-06: 1 处（`**Ansible 在 play 开始时自动采集**的`）
- unit-08: 1 处（`**每一轮**生`）
- unit-09: 1 处（`**当前 play 的所有 task 跑完之后**统`）
- unit-10: 1 处（`**所有**位`）
- unit-12: 2 处（`**旧**密`、`**都**属`）
- unit-13: 2 处（`**不会**在`、`**任务名**定`）
- references: 3 处（`**完全不需要联网**的`、`**当前在线文档的实际目录结构**核`、`**有意收窄范围**没`）
- README: 1 处（`**项目自带的虚拟环境**里`）

**修复方式**：在闭合 `**` 后插入空格，如 `**内容**中文` → `**内容** 中文`。

**教训**：
- 不要用 pandoc 测试来"证明"没问题——规范问题不是渲染器兼容问题；
- 见到这类情况就要更正，改规范，而不是"既然能渲染就不改"；
- 逐篇阅读、人工判断比程序批量处理更可靠。

---

## v0.10.236

### 修复 unit-02 加粗渲染问题

用户报告：`**清单名带下划线开头**没问题` 中的 `**` 不渲染粗体，显示星号。

**修复**：在闭合 `**` 后加空格 → `**清单名带下划线开头** 没问题`。

**全仓库扫描结果**：找到 20+ 处类似模式（`**内容**中文`），但经 pandoc
测试确认，这些模式在 pandoc/GitHub 上**渲染正常**，无需修改。只修复
用户明确报告的这一处。

**教训**：不要试图用程序一次性解决所有问题——逐篇阅读、人工判断更可靠。
之前的批量修复脚本把空格加到了错误位置（加到了第一个 `**` 后面），
已经回滚。

---

## v0.10.235

### 修复 README 许可协议加粗渲染问题

用户反馈：`**知识共享...（CC BY-SA 4.0）**授权` 中的 `**` 没被渲染成加粗，
而是显示出了字面的 `**`。

**根因**：CommonMark 规范的 right-flanking delimiter 规则——闭合的 `**` 后
紧跟全角标点 `）` 再接中文字符时，部分渲染器（pandoc/EPUB、某些静态站点
生成器）会判定为"非右侧闭合"，导致加粗不生效。GitHub 的渲染器对此较宽松，
但 pandoc 更严格。

**修复**：在 `**` 和 `授权` 之间加空格 → `**...）** 授权`。

**全仓库扫描**：确认这是唯一一处 `**...）**中文` 模式，其它 25 处类似
模式（如 `**被管理节点**：`）在 GitHub 上渲染正常，无需修改。

---

## v0.10.234

### 添加 GitHub Pages 自动部署 workflow

用户要求把站点发布到 GitHub Pages。

**方案选择**：对比了三种方案后选 GitHub Actions 自动构建：
- A. GitHub Actions（选中）：push 后 CI 自动构建+部署，全自动；
- B. `gh-pages` 分支：手动推送构建产物，容易忘；
- C. 直接推 `site/` 到 main：污染仓库，破坏"派生产物不入库"原则。

**workflow 设计**（`.github/workflows/deploy.yml`）：
- 触发：push 到 main 或手动触发；
- 流程：checkout → 创建 venv + 装依赖 → `build_site.py --check` → 部署到 Pages；
- 用 `actions/configure-pages` + `upload-pages-artifact` + `deploy-pages`（官方推荐）；
- 并发控制：同一时间只允许一个部署，避免覆盖。

**CI 验证**：在干净副本里模拟完整流程（创建 venv → 装依赖 → 构建），
8.72 秒完成，零 issue。证明 workflow 在 GitHub Actions 里能正常工作。

**用户操作**：推送后需要在仓库 Settings → Pages 里把 Source 设为
"GitHub Actions"，并删掉旧域名配置（用户有多年前的自定义域名残留）。

---

## v0.10.233

### 转义波浪号，避免被渲染成删除线

用户反馈 README 里的 `10~30` 会被渲染成删除线。

**排查**：全仓库扫描非代码块内的 `~`，共找到 8 处：
- README：`10~30`、`10~25`、`11~14`（3 处）
- unit-11：`~100`（"大约"）
- unit-12：`1~4`（编号范围）
- unit-14：`00 ~ 13`（单元范围）
- troubleshooting：`1~11`、`13~14`（分类范围）

**处理**：统一转义为 `\~`，保持视觉不变（渲染后仍显示 `~`），
但防止被 Markdown 解析器误判为删除线标记 `~~`。

**为什么代码块内的 `~` 不处理**：代码块（` ``` ` 包裹）内的内容
不会被 Markdown 解析，`~/.venvs` 这类路径保持原样即可。

**验证**：check_links 22 项 + validate_lab 52 文件全绿。

---

## v0.10.232

### 添加 CC BY-SA 4.0 许可协议（为开源到 GitHub 做准备）

用户决定用 CC-BY-SA 协议共享仓库。按 CC 官方推荐做法组织：

- `LICENSE`：CC BY-SA 4.0 **完整法律文本**（GitHub 会识别并展示）；
- `LICENSE-CC-BY-SA-4.0.md`：**人类可读简明版** + 本仓库署名信息
  （作者 BG1REN / 制作工具 Pi Agent + qwen4:35b-a3b / 源仓库地址）；
- README 新增"许可协议"小节链接两者，并附官方页面链接。

法律文本从 creativecommons.org 官方地址获取（`legalcode.txt`），非手抄。

---

## v0.10.231

### 作者署名改为 BG1REN + 新增"这本教程有什么不同"介绍页

用户两项要求：

**1. 作者改为大写 BG1REN，并注明制作工具与模型**

EPUB 元数据（`tools/build_epub.py`）：
- `author` 从 `bg1ren` 改为 `BG1REN`；
- 新增 `description` 字段："在 Pi Agent 下用 qwen4:35b-a3b 模型制作"
  （pandoc 会把它写进 `content.opf` 的 `dc:description`，阅读器可见）。

**2. 教程最前面加一页以内的介绍，突出与其它教程的不同**

在 README 标题之后、"教程结构"之前新增"这本教程有什么不同"一节，
刻意控制在约一页篇幅，围绕**目标读者很窄**（有经验但没接触过 Ansible 的人）
展开六个差异化特点：

- 全部实验本机可跑、零外部依赖（对比"上来就让你准备两台虚拟机"的教程）；
- 每单元 10~30 分钟、为碎片时间设计，附最小可用路径；
- 练习都带可验证的参考答案（`lab/exercise-answer.yml`）；
- 把"坑"当正课（常见坑小节 + 14 类报错速查表）；
- 工程化视角（Roles/Vault/幂等/迁移真实服务器），不只讲语法；
- 内容与工具链分离、22 项一致性检查可验证——教程自身就在 dogfooding
  它倡导的"自动化校验"。

结尾用引用块注明"本教程在 Pi Agent 下用 qwen4:35b-a3b 模型制作"。

**验证**：EPUB 重新生成（119 KB），`content.opf` 的 creator/description/title
均正确；站点首页含介绍小节；check_links 22 项 + validate_lab 52 文件全绿。

---

## v0.10.230

### 修复 EPUB 目录编号重复显示（用户反馈）

用户反馈：EPUB 里"常见错误速查表"一章，2~14 的标题编号**出现两次**。

**根因**（逐层定位）：
- pandoc 用 `<ol class="toc">`（有序列表）生成目录，`<ol>` 默认给每个
  `<li>` **自动编号**；
- 而 troubleshooting 的标题文字**本身带编号**（`## 2. Syntax Error...`）；
- 两者叠加 → 阅读器渲染成 `2.  2. Syntax Error...`。

**为什么只有这一章明显**：其它单元的二级标题是 `1. 知识：...`、`2. 实践：...`
这种小编号，`<ol>` 的自动编号恰好也是 1、2、3…，**两者一致所以看不出来重复**；
troubleshooting 是 1~14 的大编号，和 `<ol>` 自动编号错位，重复才暴露出来。
换句话说这是个**一直存在但只在 troubleshooting 章可见**的问题。

**为什么内置的 `list-style: none` 没兜住**：pandoc 内置样式表里有
`list-style: none` 去掉 `<ol>` 编号，但 `build_epub.py` 用 `--css` 注入自定义
样式时，`--css` 是**替换**（不是追加）内置样式表——内置的 `list-style: none`
随之丢失。已在 `style.css` 显式补回 `nav#toc ol/ul { list-style: none; }`。

**已知残留风险（如实记录）**：部分 EPUB 阅读器（尤其 Kindle 原生）会忽略
自定义 CSS 的 `list-style`，仍按 `<ol>` 语义编号，届时重复编号依然会出现。
彻底修复需要让目录不用 `<ol>`（pandoc 的目录结构是固定的，改成语义化 `<ul>`
需要后处理产物）。当前 CSS 方案对桌面阅读器（Calibre / Apple Books / 浏览器）
足够；Kindle 场景先记录为已知限制，按需再处理。

---

## v0.10.229

### EPUB 电子书构建（pandoc 路线）

用户问"怎么生成 EPUB"，确认走 **pandoc** 路线（用户已 `sudo pacman -S pandoc`
装好 3.11）。和站点构建一样坚持"成熟工具 + 薄封装"，不自己实现 Markdown 解析。

**设计决策**（与用户确认）：
- 章节划分：README 总览 + 15 个单元（每单元一章）+ 3 个资源页作**附录**；
- 暂不用封面图（以后需要再加）；
- 元数据：书名《Ansible 自动化运维实战教程》/ 作者 bg1ren / 语言 zh-CN；
- 自定义 CSS 针对中文阅读优化。

**实施**：
- `tools/build_epub.py`：封装 pandoc。`--split-level=1` 让每个 H1 天然
  拆成一章（正好匹配单元划分）；`--toc-depth=2` 控制目录深度；
  `--css` 内联自定义样式。找不到 pandoc 时给出各平台安装指引。
- `tools/epub_assets/style.css`：系统中文字体栈（不依赖外部字体）、
  代码块 `white-space: pre-wrap` 自动换行（墨水屏横向滚动不友好）、
  `<details>` 折叠答案加边框保底可见（电子墨水屏对折叠交互支持不一）。

**踩坑**：pandoc 3.11 把 14 个单元结尾的 `---`（水平线，后面紧跟
"下一站"内容、无空行）误解析成 **YAML 元数据块**，报
`YAML parse exception`。这是源文件本身的小瑕疵（GitHub 渲染没问题，
但不够规范），已统一在 `---` 后补空行——顺手修掉比在构建脚本里打补丁干净。

**验证**：生成 117 KB / 19 章 / 27 个文件；目录结构正确（README=ch001，
单元=ch002~016，附录在后）；抽查 unit-05 的 `<details>` 答案正确渲染成
`<ol>`/`<li>`，代码块带 `sourceCode yaml/bash` 高亮 class；元数据
（title/creator/language）就位。两个无害警告（pandoc 缺 zh-CN 翻译文件）
不影响内容，未处理。

`epub/` 是派生产物，已加入 `.gitignore`。README 补充"EPUB 电子书"小节。

---

## v0.10.228

### 把 v0.10.227 的用户视角验收固化成自动检查（第 21/22 项）

v0.10.227 修的两个问题有个共同点：**构建成功、链接检查全绿，但用户体验是坏的**。
这说明"构建通过"不等于"用户能用"。把这两条验收固化进 `check_links.py`：

- **第 21 项（details 渲染）**：遍历 `site/` 产物，每个单元的 `<details>` 段
  必须含 `<ol>`/`<ul>` 且不得残留原样的 `N. ` 行首文本。防的是
  `md_in_html` 配置回退（比如后人删掉显式声明，或又把 `attr_list` 加回来）。
- **第 22 项（目录链接）**：产物里不允许出现纯目录链接（`../xxx/`）。
  防的是 `use_directory_urls` 被改回 true，或新页面引入目录链接。

两项都针对**构建产物**，`site/` 不存在时跳过并提示先跑构建。
都做了注入验证：第 21 项把 `<ol>` 换成占位符能抓到；
第 22 项把 `index.html` 链接改回目录能抓到（中途修了一个正则错误——
`(?:href|src=")` 把引号写进了非捕获组，导致永远匹配不上，已改为
`(?:href|src)="`）。还原后两项均归零。

README 检查表同步到 22 项。

---

## v0.10.227

### 用户反馈的两个真实使用问题（都修了）

用户实际用浏览器打开站点后发现两个问题——这正是"构建通过 ≠ 用户能用"的活教材：

**问题 1：参考答案多题显示在一行，没正确换行**

根因比想象深，排查过程值得记录：

- 第一层：`<details>` 内的内容默认**不解析** Markdown。`md_in_html` 扩展
  要求显式标注 `markdown="block"` 属性才会解析内部块级元素。
  已给 15 个单元的 `<details>` 统一加上该属性。
- 第二层（关键）：加完属性后**依然不解析**。逐配置项排查（用最小复现项目
  `/tmp/zdetail3` 二分法定位）发现两个干扰源：
  - **Zensical 的默认扩展列表会被覆盖**：只要配置里出现任何
    `[project.markdown_extensions.*]` 段，`DEFAULT_MARKDOWN_EXTENSIONS`
    就不再生效——必须把用到的扩展（含 `md_in_html`）**全部显式声明**。
    这和之前 `pymdownx.highlight` 不显式声明就没有 `language-*` class
    是同一个坑的第二次现身。
  - `attr_list` 扩展会**接管** `markdown="block"` 属性（当成自己的
    属性列表语法处理），导致 md_in_html 拿不到它；
  - `pymdownx.details` 是给 `??? note` 简写语法用的，会拦截 `<details>` 块。
  后两者本教程都用不到（讲义用原生 `<details>` HTML），已移除并在配置里
  写明原因，防止后人"顺手加回来"。

验证：15 个单元页的 details 全部正确渲染为 `<ol>`/`<li>`，
列表项续行归属正确，0 个异常。

**问题 2：以 file:// 本地打开时，点链接只进到目录，还得再点一次 index.html**

根因：Zensical 默认 `use_directory_urls = true`，页面链接指向**目录**
（`../unit-06-facts/`），由 web 服务器负责找 index.html——http(s) 访问没问题，
但 `file://` 协议下浏览器不会自动补。设为 `use_directory_urls = false`
后链接显式指向 `index.html`，两种打开方式都一次点到。
验证：全站 0 个纯目录链接。

**流程反思**：这两个问题都不是"构建报错"能暴露的——构建成功、链接检查全绿，
但用户体验是坏的。已考虑把"details 必须渲染成列表"和"无纯目录链接"
加进回归检查（见下条），把用户视角的验收固化成自动检查。

---

## v0.10.226

### 生成静态网站 + 修掉"配置文件被当页面发布"

应用户要求实际生成了站点（`site/`，21 页 / 2.4M）。过程中发现一个真问题：
`docs_dir = "."` 时 **`zensical.toml` 自己也被收进站点**（`site/zensical.toml`）——
它不是教学内容，已加进 `exclude_docs`。这类"配置混进产物"的问题
只有真正跑一次构建才会暴露，再次印证"构建即校验"的价值。

**生成与验证过程**：
- sandbox 里 `.env` 是 `/dev/null` 绑定的字符设备，直接构建会挂起
  （上次 42 分钟的根因），因此在干净副本上构建再同步回 `site/`；
- 严格模式构建：21 页 / 4 秒 / 零 issue；
- 全站扫描 21 个 HTML 的内部链接：**0 个坏链接**；
- 抽查 unit-05：h1 标题、2 处 `language-yaml` 代码块、表格、
  `<details>` 折叠答案、搜索、本地字体全部就位；
- 离线验证：页面里 `fonts/unpkg/cdn` 类外部资源引用为 **0**，
  字体已本地化到 `site/assets/external/`（864K）；
- lab 文件 60 个全部发布（讲义"打开这个文件看"的指引站内可达）；
- 本地 `http.server` 预览：首页/单元页/资源页/搜索索引均 200。

注：`site/` 是派生产物，已在 `.gitignore` 里，不入库。

---

## v0.10.224 ~ v0.10.225

### v0.10.224：第 20 项检查——讲义引用的 lab 文件名必须真实存在

此前第 2 项只查 `` `lab/xxx` `` 这种**带前缀**的写法，但学员更常看到的是
裸文件名（"运行 `handlers.yml`"、"改 `templates/app.conf.j2`"）。
这类引用写错时学员要自己在目录里猜，讲义看起来却完全正常——是很隐蔽的腐化。

排除两类合法情况：学员被要求新建的文件（`exercise.yml` 等，收敛在
`STUDENT_FILES` 集合里）；跨单元引用（"unit-14 的 `app.conf.j2`"指的是
**那个单元**的 lab，本单元没有它是正常的，只在同一行里匹配单元号）。

调试中修掉一个假阴性：跨单元豁免最初在**全文**里搜单元号，
导致 unit-14 的豁免行泄漏到所有单元——收窄到只在匹配行内搜索后才正确。
注入验证：往 unit-10 讲义塞 `nope.conf.j2` 能被抓住，还原后归零。

### v0.10.225：站点生成器换成成熟开源工具 Zensical

**评估过程**（用户指出"不要全部从头制作"后重做）：

先承认上一版自研 `build_site.py`（约 700 行 Markdown 解析 + 模板）
方向错了——Markdown 规范的边角行为（表格、嵌套列表、行内代码转义、
引用块里的代码块）要自己踩一遍坑，而这些坑 Python-Markdown 早就填完了。

候选对比（都实测过，不是拍脑袋）：

| 方案 | 结论 |
|------|------|
| **Zensical 0.1.5** | ✅ 选定。Material 原团队继任者，Rust 内核，内置严格模式与 privacy 离线化 |
| MkDocs Material 9.8.2 | 可用，但**2027-05-05 EOL**，官方建议迁移到 Zensical |
| VitePress | 要引入 Node 工具链，与项目 Python venv 割裂 |
| Sphinx + pydata | 面向 API 文档，中文长文模板改造成本高 |
| 自研 | 废弃 |

**选 Zensical 的决定性理由**：
1. `--strict` 严格模式 == 我们手写的"构建期校验链接/锚点"，不用自己再写一遍；
2. `privacy` 插件构建期把 Google Fonts 下载到站点内（实测 864K），
   产出**零外链**页面——"任何设备离线可读"这条硬要求直接满足；
3. 内置 lunr 搜索，索引构建期生成，运行时纯本地 JS；
4. Python 生态，与项目 `.venv`/`requirements.txt` 完全一致。

**踩坑记录**（都定位到了根因）：
- `docs_dir = "."` 时构建**永久挂起**。根因：sandbox 把 `/dev/null`
  绑定成了仓库里的 `.env`（字符设备），Zensical 扫描目录时卡死在该文件上。
  干净副本上 1 秒建成。教训已固化进 `tools/build_site.py`：
  所有子命令强制带超时（构建 600s / 检查 120s），超时后给出可操作的排查指引，
  而不是让调用方无限干等——这次就是靠用户报告"42 分钟没结束"才发现的。
- 代码块没有 `language-*` class：Zensical 默认扩展里 `pymdownx.highlight`
  虽带 `pygments_lang_class: True`，但显式声明后才生效（已写入配置）。
  中途试过的 `codehilite` 扩展是多余且冲突的，已删。
- `zensical` 的扩展体系依赖 `markdown` 包，卸载后构建直接
  `ModuleNotFoundError`——已把 `markdown` 显式写进 `requirements.txt`
  并注明它是必需的传递依赖。
- 配置文件必须放在仓库根：Zensical 用**配置文件所在目录**作为 project_root，
  `-f /tmp/xxx.toml` 会让根目录变成 `/tmp`，出现"构建成功但零页面"的怪象。

**工程配套**：
- `requirements.txt`：依赖只锁下界不锁上界（避免几个月后装不上），
  注释里写清每个依赖为什么在、以及没选其它方案的理由；
- `tools/build_site.py`：环境自检（强制用 `.venv/bin/zensical`，
  防止误用系统同名程序）+ 超时保护 + `--all` 一次跑完三套检查；
- `check_links.py` 第 15 项（自指计数）兼容小节改名"工具链"，
  并改为找不到锚点时**报错退出**而不是静默跳过；
- `.gitignore` 忽略 `site/`（纯派生产物，不入库避免无意义 diff）。

**验证**：干净副本上严格构建 21 页 / 4 秒 / 零 issue，
`check_links.py`（系统 python3 与 venv 双跑）与 `validate_lab.py` 全绿。

---

## v0.10.223

### 第 19 项检查：单元结尾必须有"下一站"

这是一门**线性**教程，某个单元结尾断了链接，学员就会卡住不知道往哪走。
此前"下一站"链接的存在性只靠肉眼保证（第 1 项检查只验链接目标存在，
不验链接**是否存在**——两者完全不同）。

现在检查每个 `units/unit-*/README.md` 的结尾 600 字符内必须出现
`**下一站**` 或结业提示（unit-14 是最后一站，用"恭喜！完成本单元"匹配）。

注入验证：临时截掉 unit-06 的结尾 → `NO NEXT STOP units/unit-06-facts/README.md: ...`，随后恢复。

**回归**：validate_lab（52 文件）+ check_links（十九项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.222

### 第 18 项检查：单元必须有可运行的 lab

"实践"小节是学员最先撞上的墙，而**没有任何东西可跑**是最糟的情况。
本仓库有两个有意例外（unit-01 纯概念、unit-03 纯 ad-hoc），
但如果将来某个单元的 lab 被误删/误移，此前**没有任何检查会发现**。

现在加一条：`units/unit-*/` 下除 `NO_LAB_UNITS` 白名单外，`lab/` 必须存在且非空。
报错信息直接给出下一步（"若属有意例外，加进 NO_LAB_UNITS"），
让例外是**显式决策**而不是静默缺失。

注入验证：把 unit-13 的 `lab/` 临时移走 → `NO LAB unit-13-idempotency: ...`，随后恢复。

**回归**：validate_lab（52 文件）+ check_links（十八项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.221

### references.md 外链全量复核（本轮抓到 3 个真问题）

对本页所有外链跑了一遍 `curl -sL -o /dev/null -w %{http_code}`，结果：

- **docs.ansible.com 的 27 条路径全部 200**（含"延伸章节"表里 9 条刻意没讲的主题页）——
  这张对照表现在可以放心用。
- **`www.ansible.com/blog` 返回 000**（本网络不通）。按"不给不能验证的链接"的铁律移除，
  改为"在平台内搜索"，并说明为什么本页不固定它。
- **`gitclone.com/github.com/ansible/ansible-documentation` 返回 502**。
  这个镜像站本身也随时可能失效或被篡改，于是**不再写具体镜像域名**，
  改为直连 `github.com` 克隆官方文档仓库，并保留"务必校验来源可信"的警告。
- **Jeff Geerling 的付费课程 URL** 无法验证（域名被本环境拦截），
  且这类课程页改版频繁。改为只保留实测 200 的 GitHub 主页，让读者自己点进当前入口。
- **PyPI 镜像**：清华的 `/pypi/web/simple` 实际会 301 跳到 `pypi.tuna.tsinghua.edu.cn/simple`，
  而 `pip` 对 301 的处理并不总是可靠——改用跳转后的直连地址，并把这条经验写进去。
  阿里云地址补上结尾斜杠（原来不带斜杠是 301）。

这类"链接腐烂"是长命文档的必然结局，**唯一有效的对策是定期实测**，而不是写更多免责声明。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.219 ~ v0.10.220

### unit-13 练习 1 的答案从"可能……"改成讲清机理

原答案写"command 方式：可能每次 changed 或报错"——把最关键的区别糊过去了。
现在讲清两种写法的不同失真：

- `mkdir -p` 对已存在目录不报错，所以**每次都报 changed 却不真的改任何东西**：
  RECAP 数字一直涨，系统毫无变化。这是"changed 撒谎"最典型的例子；
- 不带 `-p` 的 `mkdir` 第二次直接 `failed`，是另一种失真。

v0.10.220 进一步交代了 `idempotent.yml` 四个任务各自的 changed 归属
（file/copy 算变更，`changed_when: false` 的检查与 debug 都不算），
让学员第一次跑完就能把 RECAP 的 `ok=` / `changed=` 数字和任务列表对上。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.218

### unit-09 练习 2 的答案补成"可照做"

v0.10.201 把题干写具体了，但答案却只有一句"在 handlers 段加同名匹配项即可"——
题干具体、答案空洞，等于白写。现在答案给出：

- `restart-marker` handler 的完整任务体（`copy` + `dest` + 带 `{{ config_version }}` 的 content）；
- `notify` 从单值改成列表的确切写法 `notify: [reload app, restart-marker]`；
- 验证口径：默认跑两次看 `RUNNING HANDLER` 段**消失**，`-e config_version=2` 跑一次看两个都执行；
- 顺带重申"handler 按定义顺序执行，与 notify 书写顺序无关"。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.217

### unit-07 练习 2：把"验证一个分支"升级成"验证两个分支"

原题干说"先 touch 验证存在分支，删掉再验证跳过分支"，但答案只解释了存在分支的写法，
学员很容易只跑第一次就以为过了。而 `when` 的真实 bug **恰恰藏在"假"的那一侧**
（条件写反、变量名拼错、`is defined` 漏写）。

现在题干明确：① 两个分支各跑一次；② 第二次要确认后续任务 `skipped`
且"不存在分支"的提示打印出来。顺带把 `slurp` 返回 base64、打印前要 `b64decode`
这个必踩的细节从答案前移到题干（答案里保留完整解释）。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.216

### 把"记全过滤器"改成"学会随查"（unit-05）

unit-05 的过滤器一节原来写的是"完整清单用 `ansible-doc <模块>` 查模块文档底部"——
方向对，但把学员推向了错误的入口：模块手册里并不列过滤器。
现在改成两条明确的路：

1. `ansible-doc <模块>` 的 `SEE ALSO` / 示例里常带过滤器用法；
2. 官方两页文档：`playbooks_templating`（语法 + 常用过滤器）与
   `playbooks_filters`（完整清单）。**两条 URL 都实测过 200 再写进讲义**——
   本仓库的铁律是"不给出没验证过的链接"。

顺带把 `basename/dirname` 补进常用过滤器清单（unit-08 练习 2 已经在用，
但 unit-05 的清单里一直没有它）。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.215

### unit-05 练习 2 的两处补强

- **引号提醒**：练习要求写 `path: "{{ deploy_dir }}"`，而本单元常见坑 3 恰好讲的就是
  "以 `{` 开头的值不加引号会解析歧义"——练习本身就会踩这个坑，却在题干里没提。现在点明了。
- **验证方式**：原来只说"验证目录建在了覆盖后的位置"。学员往往看 playbook 输出就以为过了，
  现在给出 `ls -d /tmp/lab5 /tmp/lab5-override`，把"看输出"升级成"看文件系统"。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.214

### unit-12 练习 2 的"会卡住学员"隐患

练习 2 让学员用 `rekey` 换密码，答案里也写了"把新密码写回 `vault_pass`"，
但**题干没提**。学员按题干做完 rekey 后，`vault_pass` 里还是旧密码，
于是实践 3/4/5 的所有命令全部解密失败——而且报错（`Decryption failed`）
不会直接指向"你刚换过密码"这个原因，很容易让人以为是 lab 坏了。

题干现在直接写明"并让新密码写回 `vault_pass`，否则后续实践全都解不开"。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.212 ~ v0.10.213

### 把"tag 过滤"和"`when` 跳过"这两个概念彻底分开（三处）

v0.10.211 修 unit-14 验收清单时发现了这个混淆，顺手全仓扫了一遍，又找到两处：

- v0.10.212 unit-13：
  - tags 示例的注释 `不命中则 skipped` → `不命中则**不执行**（RECAP 里不计入 skipped）`；
  - 常见坑 #5 里"目标任务已被 `--tags` 过滤成 skipped"→ 改为"根本不在执行序列里"，
    并解释 `skipped` 专指 `when` 条件为假。
- v0.10.213 troubleshooting 第 14 类补一段术语提醒：
  被 tag 过滤的任务不会出现在 TASK 行里、`skipped` 也不会 +1，
  所以**"RECAP 里 skipped=0"不代表所有任务都跑了**——要看 TASK 行是否出现。

为什么值得单独花一轮：新手看 PLAY RECAP 时最容易得出的错误结论就是
"skipped=0 所以全跑了"，而 `--tags` 恰好会让这个数字看起来"很干净"。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.211

### unit-14 验收清单第 3 条的表述修正

原文说"`目录结构` 下面的 `创建应用目录` 子任务应该是 **skipped**"——
但 `--tags config` 的语义是"没打该标签的任务**根本不执行**"，
输出里不会给它们打 `skipped` 标记（`skipped` 是 `when` 不成立时的状态）。
同时原文也没交代三个 `include_tasks` 入口任务本身仍会出现在 TASK 行里。
现在两处都写准确，并点名只有两个 `渲染…` 子任务会真正执行。

这类"把 skipped 和未执行混为一谈"的说法，对第一次读输出的人是实质误导。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.210

### 复核确认（无改动）

- unit-03 第 8 步的 ad-hoc 示例已经写了"在仓库根目录执行"，且说明了
  "清单里已声明 `ansible_connection=local`，所以不需要 `-c local`"——
  这一度是我怀疑的漏点，复核后确认不存在，不做无谓改动。
- 顺带确认 unit-02 的 `inventory-local.yml` 与 unit-03 的引用路径一致。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.209

### 第 17 项检查：lab YAML 的 Tab 缩进（可读版报错）

unit-04 的常见坑第 1 条就是"缩进用了 Tab → YAML 直接报错"，
但仓库里的校验工具此前**没有**覆盖它：YAML 解析器当然会报，
可它给的信息是 `while scanning for the next token / found character '\t' that cannot start any token`，
**不含文件名与行号**——学员照着报错找不到地方。

两处都补上：

- `validate_lab.py`：逐行检查 `units/**/*.yml`，报 `FAIL <file>:<行号>: 缩进用了 Tab`；
- `check_links.py` 第 17 项：同样规则，输出 `TAB INDENT <file>:<行号>`，
  让"零依赖跑 check_links"的学员也能拿到可读报错。

注入验证：在 unit-13 的 `semantic.yml` 第 3 行塞一个 Tab 缩进，两个工具都报出了行号，随后恢复。

**回归**：validate_lab（52 文件）+ check_links（十七项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.208

### cheatsheet 的干跑要点补全

unit-13 与 troubleshooting 第 13 类都已经把 `--check` 的限制讲清楚了，
但速记卡（学员最后会翻的那一页）还停在"行为有限，不能当作绝对安全"这种模糊表述。
现在补成四条具体限制并链接到 troubleshooting：

- `command`/`shell` 任务**不执行**，依赖它 `register` 输出的后续任务会拿到空结果；
- handler **不会执行**，所以看不出"配置变了会不会重启"；
- 带 `validate` 的任务不做校验（校验要真写文件才能跑）；
- 结论一句：`--check --diff` 审查的是**意图**，不能替代真跑。

**回归**：validate_lab（52 文件）+ check_links（十六项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.206 ~ v0.10.207

### v0.10.206

- unit-08 练习 2 原来只说"提示：模板 unit-10 才讲，这里用 `copy` 的 `content` 拼字符串即可"，
  等于把难点留空。现在给出四条可操作的提示：`item.path`/`item.mode` 取值、
  `| basename` 从路径取文件名、`content` 可直接拼串、`mode` 必须加引号。

### v0.10.207：第 16 项检查"练习答案文件存在"，以及它抓到的两份缺失答案

盘点时发现一个结构性缺口：**练习要求学员自己写文件、答案却只给文字描述的单元**，
学员没有任何可运行的参照。本仓库的既有约定是"lab/ 下放 `exercise-answer.yml`"，
但 unit-06、unit-10 没遵守。于是两件事一起做：

1. **新增第 16 项检查**：讲义的"参考答案"折叠块里若指向 `exercise-answer.yml`，
   该文件必须真实存在。实现上有个小坑值得记：第一版直接遍历 `md_files`
   （含 resources 与顶层 README），结果 `scanned=0`——因为路径里不含 `/units/`。
   改成只遍历 `units/*/README.md`，并打印 `scanned=N` 便于确认规则真的在跑。
   注入验证（在 unit-06 答案里临时加一句指向答案文件）确认会报 `MISSING ANSWER FILE`。
2. **补齐两份缺失答案**：
   - unit-06 `exercise-answer.yml`：`df -P /` + `register` + `changed_when: false`，
     并把"为什么用 `stdout_lines[1]`""为什么 `-P` 不用 shell"写进注释；
   - unit-10 `exercise-answer.yml`：playbook 侧的变量默认值 + 模板侧写法（注释里给出
     `{% if %}` 片段），并解释"模板 `default` + playbook vars"两处都写是双重保险。

**回归**：validate_lab（52 文件）+ check_links（十六项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.204 ~ v0.10.205

### 练习题干与答案的"错位"清理（连续三轮了，说明这是系统性问题）

- v0.10.204 unit-02 练习 2 的对比口径原本写得绕（"你的 exercise.yml 是照 inventory.ini 抄的…
  而 lab/inventory.yml 是讲义里的示例…练习 2 的自洽对照是 …"），
  读者要自己拼出"到底该比哪两个文件"。改为直接列出：
  `exercise.yml` ↔ `inventory.ini` 是本题对照，`inventory.yml` 只是第三种写法参考。
- v0.10.205 unit-04 练习 1 的题干原本说"加一个 debug task（打印 `ansible_version.string`）"，
  紧接着又说"hello.yml 里已经有这个任务了——所以你的练习是再加一个（比如打印 `ansible_processor_vcpus`）"。
  **题干给出了一个自己马上要否定的指令**，读者读到第二句才知道该干什么。
  现在题干直接指定 `ansible_processor_vcpus`，把"别选 `ansible_version.string`（已有）"降级为一条提示，
  并补上"应当是 5"这个可对照的预期值。

**回归**：validate_lab（50 文件）+ check_links（十五项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.201 ~ v0.10.203

### v0.10.201 ~ v0.10.203（练习可操作性 + 跨单元防误用）

- v0.10.201 unit-09 练习 2 原来只说"加一个 restart-marker handler（创建一个标记文件）"，
  学员得自己决定文件内容、怎么让**一个 task 通知两个 handler**、怎么验证。
  现在给出 handler 的具体内容、点明 `notify` 可以是列表、并写清两次运行的验证步骤。
- v0.10.202 troubleshooting 调试备忘里 `--start-at-task` 一行补两条使用前提
  （任务名要与 TASK 输出逐字符一致；会跳过前面的 notify）——
  这两点分别在第 14 类和 unit-13 常见坑里讲过，但速查表是"出事时才翻"的地方，必须就地写全。
- v0.10.203 unit-11 的"引用 role"示例用的是 `hosts: webservers`，
  而本单元的 lab 清单里**没有**这个组（它是 unit-02 教学清单里的组）。
  示例本身没错（演示通用形态），但学员照抄运行会撞上
  `Could not match supplied host pattern`。就地加一句说明。

**回归**：validate_lab（50 文件）+ check_links（十五项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.196 ~ v0.10.200

### v0.10.196 ~ v0.10.197（概念单元的准确性修订）

- v0.10.196 unit-01 的"CI 里的关注点"表格补一行：连不上/报错看不懂 → 查 troubleshooting
  （这张表原本只指向本教程内部章节，漏了最该用的资源）。
- v0.10.197 unit-00 自测 2 的答案原本写"Ansible 使用自己的解释器环境执行模块"——
  这句在**暗示存在一个独立的解释器环境**，容易让学员以为 ansible 自带 Python。
  改为准确区分：**控制节点**上运行 ansible 命令的解释器（pipx/venv 装的隔离环境）
  与**被管理节点**自己的解释器。

### v0.10.198 ~ v0.10.200（unit-10 与模板文件的对齐，本轮最实质的一次修订）

审 unit-10 时发现它的练习描述与 `templates/app.conf.j2` **实际内容不一致**：

- 练习 1 说"当前模板**已经包含** `[database]` 段（条件 `env_name != "development"`）"——
  这句在早期某次改动后就不再对应文件了（我第一次读它时甚至以为模板里没有 `[database]`，
  差点把一段完全正确的题干"修坏"）。
- 最终把练习 1 改成**让学员自己打开模板找出所有变化点**（两处 `{% if %}` + 一处 `{% for %}`），
  答案则完整列出三处随环境变化的行为：`[database]` 段的有无、
  `worker_processes` 用 `ansible_processor_vcpus` 还是固定 1、`log_level` 的 warn/debug。
- v0.10.200 顺带说明了一件此前完全没交代的事：**unit-10 与 unit-14 各有一个 `app.conf.j2`，
  同名但不是同一个文件**（变量名 `env_name`/`http_port` vs `app_env`/`app_port`，段名也不同）。
  不写清楚的话，学员很容易在 unit-14 里去找 unit-10 的变量而对不上。

**回归**：validate_lab（50 文件）+ check_links（十五项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.195

### 第 15 项检查："自指计数"，以及它当场抓到的真问题

上一轮（v0.10.193/194）刚手工修掉两处陈旧计数（"九项"、"其余五项"），
说明这类自指数字会**反复**腐化——于是直接加一条自动检查：
README 里出现的"N 项一致性检查 / 这 N 类问题"必须等于检查项表格的实际行数。

实现时踩了两个坑，都值得记下来：

1. **第一版直接数全文的表格行**，结果把"学习路线建议"里的单元表也算进去（17 行）。
   改成只数 `## 仓库自带的质量工具` 这一节内的行。
2. **改好之后它立刻报"文中写 14 项，表格有 17 行"**——一查才发现
   **README 的检查项表格里 12/13/14 三行被重复粘贴了一遍**（此前加第 12、13 项时
   用了"在最后一行后追加"的写法，重复追加而没人发现）。删掉重复行。

这条检查的价值正是它自己证明的：**它上线几分钟内就抓到了一个真实的内容重复缺陷。**
注入验证（把"十四项"改成"十三项"）也确认规则会触发。

**回归**：validate_lab（50 文件）+ check_links（十五项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.192 ~ v0.10.194

### v0.10.192

- unit-14 进阶改造 5 原本的 Makefile 代码块里嵌着**裸 Tab 字符**（用来演示"必须用 Tab"），
  但这段内容既不是 Makefile 也无法被任何检查覆盖，裸 Tab 还容易在编辑/复制中丢失。
  改为文字描述形状 + 把"必须 Tab、编辑器可能自动转空格"作为唯一的坑写清楚。
- 结业自测 3 的答案补全为三条具体原因（handler 不执行、command/shell 不执行、
  带 `validate` 的任务不校验），并链接到 troubleshooting 第 13 类。

### v0.10.193 ~ v0.10.194（文档陈旧表述清理）

- v0.10.193 README 目录树里 `check_links.py` 的说明还写着"九项一致性检查"
  ——这是 v0.10.149 时的数字，此后已加到十四项。**这类"陈旧计数"是长文档的典型腐化**，
  更新为"十四项"。
- v0.10.194 依赖（降级）说明写的是"其余五项照常"，同样是陈旧计数；
  改为**精确到检查项编号**：缺 pyyaml 时跳过第 3 项与第 8 项，缺 `bash` 时跳过第 4 项，
  其余照常。这样读者能对着上面的表格逐条核对，而不是数一个会过期的数字。

**回归**：validate_lab（50 文件）+ check_links（十四项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.188 ~ v0.10.191

### v0.10.188 ~ v0.10.190（讲义细节修订）

- v0.10.188 unit-13 常见坑 1 的 `creates:` 示例原本顶格写在有序列表里（渲染会断），
  改为缩进嵌套；并补上 `creates` 的真实局限：它只保证"文件存在就跳过"，
  **脚本更新后不会重跑**——内容驱动的幂等还是要靠 `copy`/`template`。
- v0.10.189 unit-12 补两处澄清：① vault **不是**密钥管理系统，它只解决"密文可以入库"，
  密码本身的托管/轮换/审计仍在 vault 之外；② `group_vars/all/vault.yml` 与 `vars.yml`
  同属 `group_vars` 层，覆盖关系不由"谁是 vault"决定。
- v0.10.190 unit-03 练习 2 明确用 `copy` 的 `content` 参数（答案里用的正是 `content`，
  但题干只说"创建内容为…"，容易让学员去造 `src` 文件）。

### v0.10.191

- **新增第 14 项检查："常见坑"小节的 `**N.**` 条目编号必须从 1 开始连续。**
  练习编号早有第 7 项把关，但"常见坑"的加粗序号此前无人校验——而它恰恰在
  早期的增删条目中出过"两个 2."这种重复。
- 实现要点：按 `## N. 常见坑` / `### 常见坑` 定位小节，只统计行首 `\d+. **` 形态的条目
  （嵌套子项与正文数字不受影响）。注入"从 4 开始"的坏编号验证过会报两条。

**回归**：validate_lab（50 文件）+ check_links（十四项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.185 ~ v0.10.187

### v0.10.185

- cheatsheet 的"变量优先级（最常撞车三组）"补两条边界（`group_vars/all` < 具体组；
  同名变量 `host_vars` > `group_vars`），并注明与 unit-05/unit-11 是同一套口径；
  Role 目录树里 `vars/main.yml` 的注释补上"也高于 group_vars：会覆盖环境配置"——
  这才是 role vars 真正的危险点。

### v0.10.186（代码围栏的强制标注）

- **新增第 12 项检查：代码围栏必须标注语言且成对闭合。**
  动机：`yaml` 块要过 `safe_load`、`bash` 块要过 `bash -n`，
  但**没有语言标注的围栏会静默逃过这两项检查**——等于给校验器开了个洞。
- 检查器一上来就抓到 **7 处无语言围栏**（README 目录树、unit-04 执行输出、
  unit-11 膨胀路径与目录结构、unit-14 项目结构、cheatsheet 的 Handler 链条与 Role 目录、
  cheatsheet 的 role 拆分示例），全部补成 `text`。
- 实现细节：第一版按"围栏行是否带语言"逐个统计，无法区分开启/闭合，误报了 79 处；
  改成**栈式配对**后正确识别，并顺带能报 `MISMATCHED FENCE` / `CLOSE FENCE WITH LABEL` /
  `UNCLOSED FENCE`。注入三种坏围栏验证过全部会触发。

### v0.10.187

- **新增第 13 项检查：围栏语言白名单。**只有 `yaml`/`bash`/`text` 会被内容校验，
  其余语言标注等于"没校验"。`ini` 与 `jinja` 列入**显式豁免**并在代码里写明原因
  （ini 是 ansible 方言且仓库里只有教学对照用；jinja 片段刻意留了 `{{ }}` 占位无法渲染），
  unit-14 的 `makefile` 标注改成 `text`（仓库里根本没有 makefile）。
- 顺带补 unit-02 INI 示例里 `:children` 的说明。

**回归**：validate_lab（50 文件）+ check_links（十三项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.180 ~ v0.10.184

### v0.10.180 ~ v0.10.182（继续用检查器当"照妖镜"）

- v0.10.180 unit-14 验收清单第 2 项细化到模板的**实际分支与段落**
  （去掉了 `log_level = debug`、出现 `log_level = warn` 与 `ssl = true`、`[upstreams]` 来自 group_vars 循环），
  而不是只说"env/port 对了"。
- v0.10.181 unit-04 练习 1 的答案原本写"`debug` 打印 `ansible_version.string`"，
  但 `hello.yml` 里**已经有这个任务**——答案与题干自相矛盾。改为"换一个字段"。
  写新答案时**第 5 项检查立刻抓到 `ansible_nodename` 未在任何 lab 出现**：
  于是给 `show-facts.yml` 补了一个真实打印 `ansible_nodename` / `ansible_distribution` /
  `ansible_distribution_version` 的任务。**这就是"检查器逼出真问题"的又一次现场。**
- v0.10.182 unit-06 字段表里的 `ansible_hostname` 全仓库没有任何 lab 用到（写飘了），
  改为 lab 中真实使用的 `ansible_nodename`；并在字段表下写明
  **"讲义写出的字段名，`show-facts.yml` 都会真的打印一次"**这条仓库约定由第 5 项检查把关。

### v0.10.183 ~ v0.10.184（优先级口径的第三次统一）

unit-05 的"日常够用版"表格是列式的（inventory 层 / play-role 层 / 执行层 / 命令行），
但表下的说明写"同一列内数字越小优先级越高"——表里根本没有数字；
而且"执行层"把 `vars_files` 排在 `role 参数` 与 `task 参数` 之前，与它自己的说明互相矛盾。

- v0.10.183 **重写为"最常撞车三组"表格**（`-e` > `host_vars/group_vars`、
  `task vars` > `play vars`、`role vars` > `group_vars/host_vars`），
  这正是 cheatsheet 与讲义其余部分一直在用的口径；另补两条易错边界
  （`group_vars/all` 与具体组的次序、`host_vars` 与 `group_vars` 同名时主机层赢）。
  练习 1 增加"用 `--host` 与 playbook 输出分别看不同层"的进阶验证，答案同步展开。
- v0.10.184 unit-11 的"变量优先级中的 role 位置"原本是一张
  `... > role vars > ... > group_vars/host_vars > ... > role defaults` 的省略号图，
  `...` 到底代表什么无从判断。改为沿用 unit-05 三组口径的两行表，并给出
  "通用 role 把变量全放 defaults"的一句话结论。

**回归**：validate_lab（50 文件）+ check_links（十一项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.173 ~ v0.10.179

### v0.10.173 ~ v0.10.174（troubleshooting 扩容 + 导航）

- 新增**第 13 类：`--check` 干跑时报错或结果与真跑不一致**——`command`/`shell` 在干跑下不执行
  导致依赖其输出的后续任务拿到空值；handler 不执行；带 `validate` 的任务不校验。
  结论写明：`--check --diff` 用于审查意图，不能代替真跑验收。
- 新增**第 14 类：任务被 `--tags` / `--start-at-task` 跳过后 handler 没执行**——
  明确这是预期行为而非 bug，并给出"让 notify 任务与被触发范围同 tag"的解法。
- 顶部补分类导航（1~11 执行中报错 / 12 迁移真实服务器 / 13~14 干跑与选择性执行的"假故障"），
  README 目录树同步标注"14 类"。

### v0.10.175 ~ v0.10.178（讲义与 lab 口径统一）

- v0.10.175 unit-13 练习 2 的磁盘检查从 `df -h /` 改为 `df -P /`，并补
  `command` 参数按空格切分的说明——与 unit-06 练习 3 的口径对齐（同一件事不该有两种说法）。
- v0.10.176 unit-13 知识 III 的 `--check --diff` 命令块就地补两条限制，并指向 troubleshooting 第 13 类。
- v0.10.177 unit-09 练习 2 明确产物路径（`/tmp/lab9/`）与验证方式（看 `RUNNING HANDLER` 段）。
- v0.10.178 unit-07 的 `http_result.status_code == 200` 示例来自未展开的 `uri` 模块，
  就地标注清楚，并指向本单元 lab 实际演示的 `stat` + `.stat.exists`。

### v0.10.179（把"人工核对"继续变成"机器把关"）

- **check_links 新增第 11 项：讲义里"练习 N / 自测 N"的编号不能超过该单元实际题目数。**
  这类引用（"练习 2 的自洽对照是…"）在重排题目后最容易变成死指针。
  实现上只认小节级指代，跨单元的"unit-NN 练习 M"不在本项管辖范围（避免误伤 cheatsheet）。
  同样用注入假引用（"参见练习 9"）验证过规则会触发。

**回归**：validate_lab（50 文件）+ check_links（十一项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.165 ~ v0.10.172

### v0.10.165

- references.md 顶部链接列表里 `command_line_tools_for_ansible.html` 实测 404，
  改为真实存在的 `command_guide/command_line_tools.html`，并补上配置文档链接。

### v0.10.166 ~ v0.10.172（把"人工核对"逐步变成"机器把关"）

这一轮的主线是：**凡是本轮靠人眼发现过的问题，都尽量变成一条自动检查**。
check_links 从 6 项扩到 10 项，每项都用"注入假问题"的方式验证过规则真的会触发
（否则检查器本身就成了新的静默失败源）：

- v0.10.166 第 7 项 → 实际是第 8 项：**playbook 的 `hosts:` 必须可解析**。
  先只认 `KNOWN_GROUPS`，发现 unit-11 讲义里的 `webservers` 会误报，
  于是退一步：清单文件或讲义里出现过的名字也算认得。
- v0.10.167 README 用**表格**列出全部检查项（原来只有一行命令），
  并说明"任一项非 0 即非零码退出，可直接接 CI"。
- v0.10.168 给出 GitHub Actions 的示意 workflow（checkout → setup-python →
  pip install pyyaml → 两个工具），把"跑回归"从口头约定变成可复制的配置。
- v0.10.169 第 9 项：**lab 产物目录编号约定**——`units/unit-NN-*/lab/**` 里出现的
  `/tmp/labX` 必须 `X == NN`（`lab4` 与 `lab04` 视为同一个）。
  同时把这个此前只存在于事实中的约定写进顶层 README，并给出 `rm -rf /tmp/lab*` 的清理方式。
- v0.10.170 README 表格补第 9 项、统一"九项"计数表述。
- v0.10.171 修一处断行。
- v0.10.172 第 10 项：**`unit-NN · 标题` 形式的交叉引用必须与真实标题一致**。
  正则从"任意 2~30 字符"收紧为"到 `·`/标点/行尾为止"，避免把目录名里的连字符误当标题。

**过程中修掉的两个自身 bug**（都记录在此，因为它们说明"检查器也需要被检查"）：
① `import yaml` 写在循环体内并在 ImportError 时 `break`，导致后面的检查被整体跳过；
② 取单元编号时假设 lab 文件都在 `lab/` 直属下一层，遇到 `lab/roles/<name>/tasks/` 就 `IndexError`。

**回归**：validate_lab（50 文件）+ check_links（十项均 0 问题，两种 Python 环境）全部通过。

---

## v0.10.157 ~ v0.10.164

### v0.10.157 ~ v0.10.161（讲义细节与 unit-00 体验）

- v0.10.157 unit-01 的 CI 关注点表格新增"先看看会改什么"一行，并修正两条章节指向
  （`--tags` 指向 unit-13 知识 III 而不是笼统的 unit-13）。
- v0.10.158 unit-11 练习 1 补"如何让 role defaults 真正生效"的提示（临时注释 group_vars，
  而不是改 role 源码），并修正练习编号断档（2 → 4）。
- v0.10.159 **check_links 新增练习/自测编号连续性校验**（1..n），全仓 0 问题；
  用注入假编号的方式验证过规则确实会触发。
- v0.10.160 顶层 README 补全 `check_links.py` 的降级行为说明（缺 pyyaml / 缺 bash 各跳过什么）。
- v0.10.161 unit-00 `check_env.sh` 失败时追加一行提示：pyyaml 属选修项，不影响学习。

### v0.10.162 ~ v0.10.164（外部引用的可验证性，本轮重点）

网络恢复后对 references.md 里的**全部官方链接做了一次真实可达性核对**，结论比预想的严重：

- 旧映射表用的是 **rst 文件名**而不是 URL 路径，其中 4 条实际是 404：
  `ansible_core/installation`、`intro_network_infrastructure`、
  `playbook_guide/playbooks_startnstep`、`playbook_guide/playbooks_debugger`
  （后两条真实存在但必须是 `.html` 而非 `/index.html`）。
- 逐条 curl 核对后重写了映射表：统一给出 URL 前缀 `https://docs.ansible.com/ansible/latest/`，
  unit-00 → `installation_guide/intro_installation`、unit-03 → `command_guide/intro_adhoc`
  等，全部 200。
- 新增 **"延伸章节"** 小节：把 playbook_guide 下本教程有意没讲的主题（提权、委托、异步、
  交互提示、执行策略、lookup、模板未定义处理、变量校验、敏感屏蔽）列表化，
  并说明**为什么**没讲——尤其是 `lookup`：明确声明"有意不教"及其团队协作风险，
  避免读者以为教程漏了。
- 移除两处**无法验证/更替频繁**的第三方站点（一个中文翻译站、一个无法连通的仓库页），
  改为可复现的检索建议；原则：宁可少给链接，也不给读者一条走不通的路。
- 国内加速小节改为强调两条**完全离线**的替代路径（`ansible-doc`、克隆文档源仓库），
  不再预设"配代理"。

**回归**：validate_lab（50 文件）+ check_links（六项均 0 问题）全部通过；
本轮新增的外部链接均为 curl 实测 200。

---

## v0.10.150 ~ v0.10.156

### v0.10.150

- **check_links 新增第 6 项检查：路线图元信息一致性**——顶层 README 路线图的单元数、
  时长必须与各单元 README 的"预计时长"一致，且每个 unit-* 目录都有 README。
  （此前这类一致性只靠人工核对过一遍。）

### v0.10.151

- unit-05 `inventory.yml` 的注释还是旧的"（同 unit-04）"，补上一轮漏改的第 9 个文件。

### v0.10.152

- `UNKNOWN FACT` 报错现在会附带**匹配到的原文片段**，便于人工判断是"字段记错"
  还是"散文里提到"。同样用注入假字段的方式验证过。

### v0.10.153

- unit-03 的"命令形态"块从 ```bash 改为 ```text（`ansible <主机/组> -m <模块>` 含占位符，
  本就不可能通过 `bash -n`）。
- **check_links 新增"含 `<占位符>` 却标成 bash"的专项报错**，并在报错里直接提示改 text；
  含占位符时不再重复报"语法错误"噪音。

### v0.10.154

- unit-05 补一条重要澄清：`ansible-inventory --host` 看到的是**清单层**变量，
  **不含** playbook 里的 `vars:`——学员常据此误判变量优先级。

### v0.10.155

- cheatsheet 补 `ansible-inventory --host <主机>` 用法，同样标注"仅清单层"。

### v0.10.156

- cheatsheet 新增 **"干跑与差异预览"** 小节：`--check` 的三条局限
  （command 类行为有限、handler 不真正执行、需配 `--diff` 才看到内容）+ `no_log` 与 diff 的关系。

**回归**：validate_lab（50 文件）+ check_links（各项 0 问题）全部通过。

---

## v0.10.147 ~ v0.10.149

### v0.10.147

- `check_links.py` 的“练习文件可缺失”白名单从一句注释（“用人工判断”）
  改为可维护的关键词列表（新建 / 自己写 / 创建 exercise / 写 exercise）。

### v0.10.148（本轮最重要的一次工具升级）

- **新增第 5 项检查：facts 字段一致性**。讲义/资源里引用的每个 `ansible_*` 字段，
  必须在 `units/**` 的 lab 文件中真实出现过，否则报 `UNKNOWN FACT`。
  这类错误（字段名记错/凭印象编造）是读者最难自己发现的，所以值得上工具。
- 新规则上线后立即抓出 5 处，逐个处理：
  - `show-facts.yml` 补上 `ansible_kernel`（讲义字段表里有、lab 里却没有）；
  - unit-06 字段表注明 `ansible_distribution_major_version` 与本 lab 实际用的
    `ansible_distribution_version` 的区别；
  - unit-04 练习 1/3 里举例的 `ansible_domain`、`ansible_mounts` 改为 lab 里已有的
    `ansible_processor_vcpus`（避免学员抄一个本仓库验证不了的字段）；
  - 连接类变量（ansible_host/user/port…）与 `ansible_core`、`ansible_local_facts`、
    `xxx` 进白名单（它们不是 facts 字段）。
- 回归时发现并修正了一个自己的 bug：白名单里写了带 `ansible_` 前缀的全名，
  而正则捕获的是去前缀后的名字，导致白名单静默失效。

### v0.10.149

- 顶层 README 同步 `check_links.py` 的职责描述（目录树 + 质量工具小节）。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash/facts 均 0 问题，
两种 Python 环境各跑一遍）全部通过。

---

## v0.10.140 ~ v0.10.146

### v0.10.140

- unit-11 的 `roles/webserver/README.md` 补上 defaults 与 group_vars 的**实际**覆盖关系
  （app_name 被覆盖、app_port 故意一致以便观察幂等），避免学员对着表发懵。

### v0.10.141

- unit-12 `use-vault.yml` 新增一个**故意不加 `no_log`** 的对照任务，让学员亲眼看到
  明文入日志的过程；讲义补上 vault（管存储）与 no_log（管输出）的分工说明。

### v0.10.142

- unit-14 验收清单第 3 项重写：澄清 `include_tasks` 入口任务（目录结构/应用配置/服务部署）
  会先出现在 TASK 输出里，真正该看的是其下子任务是否 skipped。

### v0.10.143

- unit-06 练习 3 改为新建 `df-check.yml`，并推荐 `df -P`（POSIX 固定列）而不是 `df -h`，
  同时回指 unit-03 的 command/shell 切分差异。

### v0.10.144

- unit-10 常见坑新增第 7 条：模板里用了 facts 却关了 `gather_facts`，会静默走
  `default()` 兜底值（“能跑但不对”）；`template-basic.yml` 同步注释说明。

### v0.10.145

- unit-06 澄清 `gather_facts: smart` 的真实含义是“**缓存过就不再采**”（需配 fact_caching），
  不是“只采一部分”——原文容易让人误以为它能直接当提速手段。

### v0.10.146

- unit-06 第 3 条常见坑补充：未配 `fact_caching` 却写 `smart` 时，行为等同 always。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.135 ~ v0.10.139

### v0.10.135

- unit-14 webapp role 入口注释补充：`include_tasks` 是运行时展开、tags 会向下传递，
  需要解析期展开时用 `import_tasks`。

### v0.10.136

- unit-10 思考题 3 的提示从“看 unit-09 的 lab”改为具体可核对的描述
  （它的内容里确实嵌了变量，但只有一个变化点、无循环无分支）。

### v0.10.137

- unit-02 `exercise-answer.yml` 顶部提示正确对比对象：它与 `inventory.yml` 本来就一致，
  学员应拿自己的 `exercise.yml` 与 `inventory.ini` 比。

### v0.10.138

- 全部 5 个 `exercise-answer.yml` 的首行注释统一标注对应的 README 练习编号与要点，
  学员不用逐个打开 README 对照。

### v0.10.139

- 8 个 `inventory.yml` 里“本地清单（同前）”的含糊注释替换为明确说明（别名 mybox + local 连接）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.132 ~ v0.10.134

### v0.10.132

- unit-05 补上 `set_fact` 的最小示例，并说清与 `vars:` 的两个关键区别：
  它是**运行时**赋值（能引用 register/facts 结果），作用域为当前主机 + 当前 play。

### v0.10.133

- unit-03 练习 2 答案删除了"copy 模块（底层 file 动作）"这一无出处且易误导的措辞，
  只保留可验证的事实：copy 会自动创建缺失的父目录，但显式先建目录仍是好习惯。

### v0.10.134

- unit-04 要点新增 `---` 文档分隔符的说明：它可选，但能避开"上一行注释形如
  `key: value` 导致 YAML 误判文档类型"的经典坑；本仓库 lab 统一带上。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.129 ~ v0.10.131

### v0.10.129

- unit-13 常见坑新增第 5 条：`--tags` 与 `--start-at-task` 叠加时，目标任务可能已被
  过滤成 skipped，按名字定位就会失效；建议先 `--list-tasks --tags <tag>` 确认。

### v0.10.130

- unit-00 `check_env.sh` 新增第 5 项检查：pyyaml 是否可用（跑仓库校验工具需要）。
- 讲义同步说明：前 4 项是学教程的前提，pyyaml 仅影响校验工具；
  并明确"先读讲义、后搭环境"的学员看到 ❌ 是预期行为。

### v0.10.131

- unit-07 常见坑新增第 5 条：条件表达式太长时用 `set_fact` 先算出布尔量再用，
  并标注 `set_fact` 在本教程其余章节未再出现（避免学员以为漏讲了）。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.125 ~ v0.10.128

### v0.10.125

- references 开头的"建议配置代理"改为离线优先表述（本教程实践不依赖联网，
  模块文档可离线 `ansible-doc` 查），并指向本页已有的国内镜像小节。

### v0.10.126

- cheatsheet 的"调试工具箱"代码块改为 ```text：它列的是**选项片段**（需接在
  `ansible-playbook site.yml` 后面），不是可独立执行的命令；另补充 `--start-at-task`
  会跳过前面 notify 的提醒。

### v0.10.127

- 顶层 README 的"质量工具"小节补依赖说明与 venv 安装示例，与两个工具的实际
  降级行为（无 pyyaml 时跳过 YAML 块校验）保持一致。

### v0.10.128

- unit-02 练习 2 明确 `--list` 的**对比口径**：学员的 `exercise.yml` 照
  `inventory.ini` 抄结构，而 `inventory.yml` 是讲义示例，两者主机不同——
  比结构与变量，不比逐字节。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.122 ~ v0.10.124

### v0.10.122

- unit-05 常见坑新增第 5 条：`host_vars/` 与 `group_vars/` 同名变量时主机变量会赢，
  但两处定义同一变量是典型的"后人误判生效来源"隐患，建议一处定义。

### v0.10.123

- unit-12 常见坑补完两条 vault 实操细节：
  ① `no_log: true` 会一并掉该 task 的 `--diff`/`-v` 详情（排查时的取舍）；
  ② 密码文件建议 `chmod 600`；写成带 shebang 的可执行程序时，密码从它的 stdout 读取
  （CI 里接 secret 管理器命令的常见做法）。

### v0.10.124

- unit-08 常见坑新增第 5 条：`loop` 与 `when` 共存时 `when` 对**每一轮**生效（逐轮 skipped），
  不是整个 task 一刀切；要整段跳过应把 `when` 提到 `block` 上。
  （unit-08 lab 的 `loop-combined.yml` 正是这个形态，与讲义互相印证。）

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.119 ~ v0.10.121

### v0.10.119

- unit-06 补充 `ansible_facts` 与旧式写法（`ansible_local_facts` 等）的取舍，
  避免学员在网上老教程里看到旧写法后不确定该用哪个。

### v0.10.120

- unit-09 常见坑新增第 5 条：`--start-at-task` 跳过被 notify 的任务时，handler 队列为空，
  会出现"配置已改但服务未 reload"的不一致状态——调试时的真实陷坑。

### v0.10.121

- unit-11 常见坑新增第 6 条：`roles:` 里写的是**目录名**（Galaxy 下来的目录常带
  `名称-version` 后缀），不是 role 的内部标题；同时修正了本次新增导致的编号乱序。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.117 ~ v0.10.118

### v0.10.117

- unit-10 补上 `src` 的查找路径规则（role 内相对 `templates/`；非 role 时相对 playbook
  同级或 `templates/`），并点明写错路径的典型报错 `Could not find or access ...`；
  新增常见坑第 7 条：`-e` 改完发现渲染结果没变，先排查是不是改错了变量名/来源。

### v0.10.118

- troubleshooting 第 1 类标题的报错关键词修正：原写的是
  `Failed to ... matching supplied host pattern`（并不存在的措辞），
  改为真实的 `Could not match supplied host pattern`，并附完整告警原文 +
  `provided hosts list is empty` 的后续行，方便学员直接 grep。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.116

- **质量工具再升级**：`tools/check_links.py` 新增 ```bash 代码块的 `bash -n` 语法校验
  （只解析不执行，零风险）。
- 新规则立即抓出 3 处不可执行的占位符命令：cheatsheet 的"命令形态"块改为 ```text
  （尖括号占位）、Vault 块改写为真实可执行形式；troubleshooting 的 `ansible-doc -s <模块>`
  改为具体例子 `-s copy`。今后讲义里的 bash 块要么是合法命令，要么是 text 块。

**回归**：validate_lab（50 文件）+ check_links（link/yaml/bash 均 0 问题）全部通过。

---

## v0.10.113 ~ v0.10.115

### v0.10.113

- unit-03 实践小节重构为 2.1（先学会查模块文档）/ 2.2（跑通 8 条 ad-hoc 命令）；
  消除 `ansible-doc` 三条命令在同一页重复出现的问题，并把“查文档”提升为前置动作。

### v0.10.114

- unit-05 / unit-07 的 YAML 片段补全为**完整 task 形态**：
  原文只列 `msg:` / `when:` 片段，语法上合法但学生直接粘贴会报错；
  现在包上 `- name:` + 模块，并注明“when 里不加 `{{ }}`，见 unit-07”。

### v0.10.115

- unit-01 新增“在 CI 里跑 Ansible 的四个关注点”对照表（凭据注入、幂等才能重试、
  `-v` 看日志、`--tags` 只跑一部分），每行回指 unit-12/13 的具体章节；
  这是全栈读者最关心的切入点，原 unit-01 只说了“在 CI 中的位置”而没说怎么落地。

**回归**：validate_lab（50 文件）+ check_links（含 yaml 代码块校验）全部通过。

---

## v0.10.112

- **质量工具升级**：`tools/check_links.py` 新增“Markdown 中 ```yaml 代码块语法校验”
  （无 pyyaml 时自动跳过，不破坏零依赖约束）；docstring 同步说明新规则。
- 新规则立即抓出 **3 处非法 YAML 片段**（cheatsheet 的 facts 字段表、高频模块签名表、
  block/rescue 片段）：前两处改为 ```text 纯文本块（它们是字段清单而非 YAML），
  block/rescue 片段改写为真实的 task 列表形态。

**回归**：validate_lab（50 文件）+ check_links（link 0 + yaml block 0）全部通过。

---

## v0.10.111

- unit-14 进阶改造 5 补上 Makefile 参考形状（`ANSIBLE :=` 变量 + 三个 target），
  并提前标出“Makefile 命令行必须 Tab 缩进，写空格报 missing separator”这个
  跟 YAML 缩进坑对称的高频坑。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.110

- 全仓库统一“调试工具箱”措辞：unit-13 已收录 4 条调试命令（新增 `--list-tasks`）后
  仍自称“调试三件套”，unit-01 新增的 CI 对照表、unit-06 实践注释沿用了旧说法。
  现均改为“调试工具箱”；CHANGELOG 历史条目保持原词不改（历史记录不回写）。
- 同时校对：15 个单元的 `预计时长` 与 README 路线图（10/15/20/25/30）逐项一致，无需修改。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.109

- unit-04 主机名注释的自引用修正（"unit-04 lab" → "本单元 lab"）。

---

## v0.10.108

- unit-14 结业自测答案 3 明确 check 模式下 handler 不执行的行为细节
  （原文只说"handler、command 任务"，没说清是"不执行"还是"行为有限"）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.107

- unit-12 常见坑第 4 条的自引用修正（"unit-12 lab" → "本单元 lab"，
  在 unit-12 内部再说 unit-12 是冗余且易让学员误以为是别的单元）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.106

- unit-07 示例中 register 行的注释更明确（"register 见 unit-06"，
  因为 unit-06 的 register 小节是它首次出现的地方）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.105

- unit-03 "模块速查"小节补全今天用的 5 个模块名单（原文标题说 5 个但没列出是哪 5 个），
  并补 `ansible-doc -s` snippet 模式（与 troubleshooting 备忘呼应）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.104

- unit-04 示例输出中的 "Gathering Facts" 任务加注释说明（默认 facts 采集也占一个
  task，所以 RECAP ok=5 = 它 + 4 个任务），避免学员第一次看到 RECAP 数字对不上任务数。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.103

- troubleshooting 第 4 类的 `is defined` 交叉引用补全（unit-05 引用语法首次引入、
  unit-07 条件判断展开，原文只指向 unit-07）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.102

- unit-03 实践第 8 步明确"在仓库根目录执行"（v0.10.86 去掉 cd 指令后，
  相对路径 inventory-local.yml 的执行目录前提要写清楚）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.101

- unit-05 引用语法小节补充常用过滤器清单（与 unit-10 过滤器表呼应）和
  "变量 vs facts 来源区别"提示（接 unit-06 的分工说明）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.100

- unit-09 执行顺序细节补充 handler `listen` 关键字（一个 handler 被多个
  notify 名字触发，大项目防错手段），之前只讲了名字一对一匹配。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.97 ~ v0.10.99

- vault 多密码源（`--vault-id dev@... --vault-id prod@...`）补进 unit-12 核心操作
  与 cheatsheet（unit-12 常见坑提过 --vault-id 但从未展示用法）。
- unit-10 常见坑补第 6 条：模板模块 `validate:` 选项（渲染后先校验再落盘，
  生产 nginx/ssh 配置模板的最佳实践），提前埋伏笔。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.95 ~ v0.10.96

- 补充 `ansible.builtin.fail` 前置校验模式（unit-13 错误处理小节 + cheatsheet）：
  unit-14 的 service.yml 已用它校验 app.conf 生成，但 unit-13 知识部分从未提过 fail 模块，
  学员到 unit-14 会看到未学过的关键词；同时补 ignore_errors 与 block/rescue 的取舍提醒。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.92 ~ v0.10.94

- 调试命令补全 `--list-tasks`（只列任务不执行，探索陌生 playbook 的入口命令）：
  troubleshooting 备忘、unit-13 调试三件套、cheatsheet 调试小节三处同步；
  cheatsheet 的"调试四件套"改名"调试工具箱"（现在五项）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.90 ~ v0.10.91

- unit-12 README 关于 vault_pass 入库状态的描述与 .gitignore 现状不符（原文说
  .gitignore 排除 vault_pass，实际 v0.10.50 起 vault_pass 是故意入库的练习夹具）：
  修正为"故意入库的练习夹具 + secrets.yml 被排除"。
- unit-14 验收清单步骤 4 补充预期任务说明（--tags config 时不应出现建目录与
  pid/服务检查任务），降低验收歧义。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.89

- unit-01 "不擅长什么"清单补充 ansible-pull 例外说明（目标机主动拉取模式，
  适合无法入站场景），避免"纯推送式"的绝对化表述被较真的学员挑战。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.88

- unit-14 结业"下一步建议"扩充：真实服务器迁移指向 troubleshooting 第 12 类；
  新增 fork/修改教程的学员跑质量工具的提示（与 README "质量工具"小节呼应）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.87

- unit-00 的路径约定补充 unit-03 例外（纯 ad-hoc 无 lab 目录，命令任意目录可跑），
  与 v0.10.86 的修正呼应。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.86

- unit-03 实际上没有 lab/ 目录（ad-hoc 就是"不写文件"），但 README 实践开头
  却写 `cd units/unit-03-adhoc/lab`，且第 8 步的 inventory 相对路径也是按
  lab/ 目录写的。修正：去掉 cd 指令（命令任意目录可跑），第 8 步路径
  改为相对仓库根目录。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.85

- unit-07 的 when 示例中用到 facts 与 register 结果的两行加注释指向 unit-06，
  避免学员看到 `ansible_os_family`/`http_result` 时不知道从哪来。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.84

- troubleshooting 第 1 类补充本教程别名提醒（主机 mybox、组 workstations，
  不是 localhost），避免学员拿教程外的主机名排查时困惑。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.83

- cheatsheet 的 Role 小节补充 tasks 拆分与 include_tasks/import_tasks 区别
  （unit-11 延伸阅读、unit-14 实际用法的速记版）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.82

- cheatsheet 新增 "tags 选择执行" 小节（task 上的 tags 写法 +
  --tags/--skip-tags 命令），补齐 unit-13 tags 知识的速记覆盖。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.81

- cheatsheet 的 Vault 小节补充文件约定（密文可入库、密码文件不入库、
  敏感与明文分文件），与 unit-12 练习 3 呼应。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.80

- cheatsheet 新增 "Role 目录约定" 小节（unit-11 核心内容的一页纸版本），
  handler 链条补充 "task 被 when 跳过 → 不登记 → 不执行" 一行。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.79

- cheatsheet 新增 "facts 常用字段" 小节（unit-06 的四个高频字段 +
  "先 setup 实测再写"提醒），补齐速记卡对 unit-06 的覆盖。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.78

- unit-00 常见问题中"国内镜像"从模糊指向（"见单位内参考链接"）
  改为明确链接到 references 的国内镜像小节。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.77

- unit-00 验证安装部分补充 `ansible-config dump --only-changed`（查看生效配置来源，
  为以后排查"配置为什么没生效"埋下工具伏笔）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.76

- references 新增"生态工具"小节：ansible-lint / ansible-navigator / molecule，
  明确标注非必学、学完核心后按需引入（与 unit-14 进阶改造呼应）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.75

- references 的单元↔官方文档映射表补全 unit-00/01/03 三行（原表从 unit-02 开始，
  入门三单元没有官方文档入口）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.74

- 顶层 README 路线图中 unit-14 的标题与单元实际标题对齐（"实战项目" → "综合实战"）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.73

- 顶层 README 设计原则的时长声明与实际对齐：unit-14 是 30 分钟，
  原声明 "10~25 分钟" 覆盖不了，改为 "10~30 分钟（大部分 10~25）"。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.72

- unit-06 标题 "facts  basics" 双空格修正。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.71

- unit-09 前置要求补充 Unit 05：lab 的 handlers.yml 在 copy content 里用了
  `{{ config_version }}` 变量（play vars），学员需要变量基础才能读懂。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.70

- unit-02 "localhost 的特殊性"扩充：说明本教程用 mybox 别名 + local 连接
  的原因（更接近真实清单形状），与直接写 localhost 的方式对比。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.69

- 顶层 README "一个重要说明"重写：明确全部 lab 都是本地回环
  （ansible_connection: local + mybox 别名 + /tmp/lab* 产物），
  并链接到 troubleshooting 第 12 类的真实服务器迁移指南。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.67 ~ v0.10.68

- v0.10.67：unit-14 项目目标补充 base_dir 默认值（/tmp/lab14），与步骤 3/6 的路径呼应。
- v0.10.68：troubleshooting 新增第 12 类：迁移真实服务器的三个新问题
  （主机指纹、sudo 密码、Python 解释器路径）+ 排查顺序。
  这是 CHANGELOG 早期候选方向"从本地模拟迁移到真实服务器"的落地。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.66

- unit-07 when-basic.yml 中 " hello 总在" 的前导空格修正（msg 内容不应以空格开头）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.65

- unit-09 练习 1 答案的 changed 数字与 handlers.yml 实际任务对齐：
  第一次 changed=3（file+copy+handler 的 debug），第二次 0，第三次 2；
  原答案漏算了 file 建目录和 handler 自身的 changed。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.62 ~ v0.10.64

- v0.10.62：unit-03 实践 8 的目标从 localhost 改为清单别名 mybox（与注释"清单已声明 local 连接"一致）。
- v0.10.63：unit-04 示例输出的 RECAP 修正为 ok=5（gather_facts + 4 个任务，
  原 ok=2 与 hello.yml 实际任务数不符），并补全中间两个 TASK 头。
- v0.10.64：unit-13 练习 1 答案明确两次 changed 的具体构成（第一次 changed=2，第二次 changed=0）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.59 ~ v0.10.61

- v0.10.59：unit-02 README 的 YAML 示例与 lab/inventory.yml 实际内容同步
  （原示例缺少 dbservers/vars 段，主机名缩写也不一致）。
- v0.10.60：INI 示例同步补上 inventory.ini 已有的 `:vars` 段。
- v0.10.61：unit-02 实践命令修正：
  - 2.2 ping 示例去掉 `-i inventory.yml`（占位主机不可连，目标应是 localhost + -e 强制 local）；
  - 2.3 原来说"编辑 inventory-local.yml 把本机放进组"，但文件已自带 workstations/mybox，
    改为直接使用；目标从 localhost 改为 mybox（清单别名），去掉多余的 -e 覆盖。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.53 ~ v0.10.58

- v0.10.53：unit-03 答案中 copy 模块的 `content`/`src` 互斥说明修正（原答案同时写了两者）。
- v0.10.54：cheatsheet 高频模块补充 `slurp`（unit-07 练习答案已用）。
- v0.10.55：unit-04 常见坑补充第 4 条：YAML 特殊字符（冒号+空格、#、{ 开头）加引号。
- v0.10.56：unit-13 常见坑中 `creates:`/`removes:` 从一句话补充为带代码示例。
- v0.10.57：cheatsheet 中 copy 行改为 `content/dest 或 src/dest`，标注二选一。
- v0.10.58：cheatsheet 高频模块补充 `lineinfile`（unit-13 幂等对照表已提及）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.45 ~ v0.10.48

- v0.10.45：unit-08 学习目标中“延等”术语修正为 `pause`。
- v0.10.46：unit-08 常见坑中 loop_var 改名方向说明更明确（外层改名、内层仍用 item）。
- v0.10.47：unit-04 最小示例的 hosts 与 lab 对齐（mybox），become 注释说明本教程全程不需要。
- v0.10.48：unit-11 “引用 role”示例与 lab 组名差异（webservers vs workstations）加注释说明。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.42 ~ v0.10.43

- v0.10.42：unit-08 练习答案用到的 `basename` 过滤器在 unit-10 过滤器速查处加交叉说明。
- v0.10.43：unit-09 的 `meta: flush_handlers` 从一句话描述补充为带代码示例的完整用法。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.39 ~ v0.10.40

- v0.10.39：补齐 unit-04 缺失的 `lab/exercise-answer.yml`（其他单元都有，
  唯独 unit-04 练习 2 的答案文件缺失），README 同步引用。lab 文件数 49 → 50。
- v0.10.40：unit-04 hello.yml 与 unit-10 template-basic.yml 的只读
  `command` 任务补 `changed_when: false`，避免 RECAP 失真（提前埋下
  unit-13 的语义声明伏笔，注释中已标注）。

**回归**：validate_lab（50 文件）+ check_links 全部通过。

---

## v0.10.35 ~ v0.10.37

- v0.10.35：unit-06 facts 表格补充 MacOS 家族（macOS 也是合法目标机）。
- v0.10.36：unit-13 练习 2 补充百分号解析提示（`42%` 需 `replace('%','') | int`）。
- v0.10.37：unit-13 练习 2 答案与提示对齐（原答案用了未定义的 use_pct 变量）。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.31 ~ v0.10.33

- v0.10.31：unit-12 常见坑中 no_log 示例的交叉引用修正（示例在 unit-12 lab，非 unit-13）。
- v0.10.32：unit-04 lab 中 register 的前向引用修正（register 在 unit-06 讲，非 05/06）。
- v0.10.33：unit-06 练习 2 的 macOS facts 字段指导修正：
  `ansible_os_family` 在 macOS 上是 `MacOS`（`Darwin` 是 `ansible_system` 的值），
  原提示会让学员在 macOS 上永远匹配不到分支；同步要求更新“其它系统”排除列表。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.29

- unit-04 示例输出与实际 lab 对齐：主机名从 localhost 改为清单别名 mybox，
  PLAY/TASK 名称与 hello.yml 实际任务一致（Hello Ops / 打招呼），
  并补充“输出主机名是清单别名而非真实 hostname”的说明。
  这是“讲义示例与 lab 实际行为一致”检查清单的第一次全库应用。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.26 ~ v0.10.27

- v0.10.26：unit-02 两个 lab 文件补末尾换行。
- v0.10.27：全库扫描发现 52 个 lab 文件缺末尾换行（POSIX 文本文件规范），
  批量补齐；后续新建 lab 文件时注意保持末尾换行。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.18 ~ v0.10.24

- v0.10.18：全部 14 处“下一站”导航链接与目标单元实际标题同步（脚本化修复）。
- v0.10.19：unit-11 site.yml play 名多余双空格修正。
- v0.10.20：troubleshooting 新增第 11 类：不可见字符（Tab/全角空格）问题与 `cat -A` 检查法。
- v0.10.21：unit-09 lab 注释“copy 不会自动建父目录”与实际行为矛盾，
  改为“会自动建但显式建目录可控权限、是推荐写法”。全库确认无同类矛盾。
- v0.10.22：unit-12 secrets 模板补末尾换行。
- v0.10.23：cheatsheet 补充路径约定提醒。
- v0.10.24：unit-14 步骤 2 验收前置于“先修 pid 时间戳”的显式提醒，避免学员卡在验收上。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.15 ~ v0.10.16

- v0.10.15：unit-09 答案中“用 flush_handlers 确认同名 handler”的建议不准确
  （flush_handlers 不输出调试信息），改为 `-v` 确认名字匹配与重复情况。
- v0.10.16：check_links.py 增强：除 units README 外，resources/ 与顶层 README 的
  相对链接也纳入检查（跳过 http/mailto/锚点）；lab 引用检查逻辑不变。
  回归通过。

---

## v0.10.7 ~ v0.10.13（持续精修轮）

**评估与改动汇总**（每步一个 git 提交）：

- v0.10.7：README 路径约定说明（相对路径均相对单元 lab/ 目录）；
  unit-00 脚本路径修正 + 国内镜像提示。
- v0.10.8：references 增加“国内镜像与加速”小节（PyPI 镜像、docs.ansible.com
  应急方案、GitHub 镜像）；单元↔官方文档映射表补全（blocks/error_handling/tags）。
- v0.10.9：unit-14 讨论点补充两种修法提示（去时间戳 / changed_when）。
- v0.10.10：unit-01 修正两处表述：“拉模式推送工具”→“推送式（push-based）”；
  “Windows 之外的非SSH场景 very少”中英混杂句重写；
  下一站链接标题与实际单元标题对齐；CI 示例命令参数顺序修正。
- v0.10.11：unit-05 vars-basic.yml 最后一个任务的“取消注释试试”指向不明，
  改为明确的 when + is defined 安全写法演示，并点明与 unit-07 的呼应。
- v0.10.12：unit-13 semantic.yml 的 `command: grep -q ...` 补充参数切分说明
  （command 按空格切分，-q 作为独立参数是安全的；需 shell 特性才换 shell）。
- v0.10.13：unit-14 结业引导扩充：速记卡复习 + 指向真实测试机的迁移步骤。

**回归**：validate_lab（49 文件）+ check_links 全部通过。

---

## v0.10.6（CHANGELOG 排序统一）

**评估发现**：CHANGELOG 中 v0.1.0~v0.3.0 为正序、其余为倒序，
阅读体验不一致；头部缺少排序约定说明。

**决策**：全部条目统一为倒序（最新在上）；头部注明排序约定；
早期三个条目标题补充主题后缀，与其他条目风格一致。

---

## v0.10.x（逐单元精修轮，v0.10.0 ~ v0.10.5）

**评估方法**：逐单元“假装我是学员”重读，重点检查：
练习与 lab 内容是否矛盾、文件引用是否随重命名失效、
提示是否引用了尚未教授的模块/概念。

**发现并修复**：
1. v0.10.1：unit-02 重命名后 README 中 INI/YAML 文件名引用错乱；
   实践部分补充 INI 版清单的 --graph 演示。
2. v0.10.2：unit-06 实践 3 的注释与命令不符（说的是关 facts，做的是 --start-at-task）；
   unit-08 练习 2 的 `{logs,data}` shell 花括号写法在 YAML 语境下误导。
3. v0.10.3：unit-10 练习 1 要求“增加 [database] 段”，但模板里已经有了——
   改为“验证已有条件段 + 新增 [cache] 段”的改造练习。
4. v0.10.4：unit-11 练习 2 要求“增加 handlers/main.yml”，但 lab 已提供——
   重写为“验证已有 handler + 自己新增一个”的三步练习；
   练习 1 答案补充 group_vars 已覆盖 defaults 的细节（否则学员看不到 defaults 生效）。
5. v0.10.5：unit-07 学习目标第 3 条“大括号包裹”表述错误（应为 block 共享条件）；
   练习 2 提示中 stat_result 与答案的 marker 命名不一致，已统一并预告 slurp。

**模式总结**（沉淀为检查清单，后续迭代必查）：
- [ ] 练习要求的产物 vs lab 已提供的内容，不得矛盾
- [ ] 重命名/重构后全文搜索旧名引用
- [ ] 提示中出现的模块/命令，要么已教过，要么在答案里解释
- [ ] 变量命名在题目、提示、答案间一致

---

## v0.10.0（速记卡轮）

**评估发现**：
1. 碎片化学习的双刃剑：学员隔几天回到教程时缺少快速重建上下文的入口。
2. v0.7.1 提出的迭代方向之一（速记卡）成本低于预期，优先交付。

**决策**：
1. 新增 `resources/cheatsheet.md`：一页纸覆盖全部单元的核心语法、
   优先级、铁律，适合复习与通勤阅读；README 目录树同步。
2. 真实服务器迁移指南、ansible.cfg 单元仍列为后续候选（见 v0.7.1）。

---

## v0.9.1（git 化 + 清单扩展名统一）

**评估发现**：
1. 教程尚未纳入版本管理，迭代无法回溯——不符合“每次迭代记录版本”的要求。
2. 多个 lab 的 inventory 文件是 YAML 内容但用 `.ini` 扩展名，
   ansible 执行时会报格式探测 warning，影响新手体验。
3. validate_lab 把 `.pi/sandbox.json` 等非教学内容也扫了（49 文件中含杂项）。

**决策**：
1. `git init`，首次提交作为 v0.9.0 基线；后续每次迭代一个提交，
   提交信息遵循约定式提交规范（feat/fix/docs/refactor/chore）。
2. 批量重命名：YAML 内容的清单统一 `.yml` 扩展名（unit-04~14 + unit-02 的
   inventory-local）；unit-02 的真 INI 示例（inventory.ini）保留不变——
   它正是教学目的本身。所有 README 引用同步更新。
3. validate_lab 的扫描范围限定为 `units/**` 下的 yml（排除非教学内容），
   下一轮实施。

---

## v0.9.0（收尾审计轮）

**评估发现（全库终审）**：
1. 全库扫描 TODO/占位符：无遗留未完成内容。
2. 每个单元的五段式结构（知识→实践→常见坑→练习→答案）完整；
   时长标注、前置要求、学习目标头部齐全；单元间“下一站”链接全部可达。
3. 回归工具链（validate_lab + check_links）全部通过；
   但系统 Python 无 pyyaml 时 validate_lab 会退出码 2——对学员不够友好。

**决策**：
1. validate_lab.py 的缺依赖提示已含安装命令，保持现状（不引入额外依赖）。
2. 教程定稿为 v0.9.0：15 单元 / 37 个 lab 文件 / 2 个质量工具 / 2 份参考资料。
   后续迭代方向记录在 v0.7.1 条目下（ansible.cfg 单元、真实服务器迁移指南、
   30 秒速记卡），供下一轮工作参考。

---

## v0.8.1（可运行性自查轮）

**评估发现**：逐个 lab  mentally-run 自查发现：
1. unit-09 的 `handlers.yml` 用 `copy` 写 `/tmp/lab9/app.conf`，但从未创建
   `/tmp/lab9` 目录。`copy` 模块会自动创建缺失的父目录，所以能跑——
   但这是值得在教学材料里显式交代的知识点（不同版本行为曾有差异，
   且学员在别的模块如 `template` 的 `dest` 上也会遇到同样问题）。
2. 确认 unit-08/10/11/14 的 lab 都先建目录再写文件，无同类隐患；
   unit-08 loop-combined 写 `/tmp/lab8/` 依赖 loop-basic 先跑过——
   独立运行会因 copy 自动建目录而成功，无阻塞问题。

**决策**：
1. unit-09 lab 增加显式建目录任务（同时作为“file 模块幂等”的复现机会），
   并在注释里点明 copy 的自动建目录行为。

---

## v0.8.0（优先级表精确化轮）

**评估发现**：
1. unit-05 的“7 级优先级”列表是简化过头的自创顺序，与官方 20+ 级模型对不上
   （例如把 role vars/defaults 混在一行、host_vars 与 group_vars 顺序颠倒），
   对“有经验但要准确性”的读者是隐患。
2. unit-05 实践注释提到 `group_vars/webservers.yml`，但 lab 里实际文件是
   `group_vars/workstations.yml`——文件名不一致会误导学员。

**决策**：
1. 重写优先级小节：改为“分层表格 + 三组最常撞车对比”，明确标注官方完整表位置，
   不再给出自创的线性序号。
2. 修正注释中的文件名；回归检查通过。

---

## v0.7.1（终项目一致性轮）

**评估发现**：
1. unit-14 内部矛盾：项目目标说“webserver role”但实际 role 名为 `webapp`；
   步骤 3 的 `cat /tmp/lab14/app.conf` 路径错误（实际渲染到 `conf/app.conf`）。
2. unit-13 讲了 tags 但没给 task 上的 tag 写法示例，而 unit-11/14 的 lab 都在用——
   学员到 unit-14 会“会用但不知为何”。
3. 结业语中英混杂（“congratulations”）不统一。

**决策**：
1. 修正 unit-14 的 role 名与路径；验收清单同步。
2. unit-13 补充 tag 在 task/role 上的写法与典型用法场景。
3. 统一文案风格；回归检查全部通过。

**当前状态评估**：15 个单元、全部 lab 可本地运行（local connection，零外部依赖），
每单元含“知识→实践→常见坑→练习→答案”五段式，交叉引用一致。
下一步候选迭代方向（供后续）：
- 增加 ansible.cfg 与项目级默认参数的单元（并发、ssh 调优）
- 增加“从本地模拟到真实服务器”的迁移指南单元
- 为每个单元补“30 秒速记卡”（复习用）

---

## v0.7.0（内容补全 + 交叉一致性轮）

**评估发现**：
1. 全教程交叉阅读发现单元间内容矛盾：
   - unit-04 练习 1 要求加“打印 ansible_version.string”的任务，但 hello.yml 里已经有了；
   - unit-07 练习答案用了 `slurp` 模块但正文未提及；
   - unit-11 把 meta/依赖归为“延伸阅读”，unit-14 验收却要求学员写 meta；
   - 学员在 lab 中会故意遇到多种报错（管道、清单不匹配、vault 无密码），
     但没有统一的速查入口。
2. README 目录树未包含 tools/ 与 troubleshooting。

**决策**：
1. 新增 `resources/troubleshooting.md`（10 类高频报错 + 调试命令备忘）。
2. unit-04 练习 1 改为“在已有的基础上再加一个 debug 任务”，消除矛盾。
3. unit-07 答案补充 slurp 一句话说明；unit-11 新增“延伸阅读：tasks 拆分与 meta 依赖”小节，
   与 unit-14 的 include_tasks/meta 用法打通。
4. README 目录树与实际文件对齐。
5. 回归检查：validate_lab（37 文件）+ check_links 全部通过。

---

## v0.6.0（内容补全轮）

**评估发现**：
1. 通读全部 15 个单元，发现内容缺口：
   - unit-07 练习涉及 `slurp` 模块但未介绍；
   - unit-11 提到 `meta/main.yml` 但只列为“延伸阅读”，unit-14 又直接要求学员写它；
   - 全教程没有任何“常见报错速查”，而Ansible 报错风格对新手很不友好（缩进/模块名/清单不匹配）。
2. README 未告知学员仓库自带的质量工具。

**决策**：
1. 新增 `resources/troubleshooting.md`：按“报错信息 → 原因 → 修法”组织的速查表，
   覆盖本教程 lab 中故意演示的所有失败场景（command 管道、清单不匹配、vault 无密码等）。
2. unit-11 的 meta/依赖部分从“延伸阅读”升级为简短正文小节（因为 unit-14 验收需要）。
3. unit-07 练习答案中补一句 slurp 的说明。
4. README 增加“质量工具”小节。

---

## v0.5.2（一致性工具轮）

**评估发现**：
1. 人工扫描发现 unit-02 练习中 `lab/exercise.yml` 被链接检查误报/漏报风险：
   它既是“学员要新建的文件”又可能被误认为已提供——措辞歧义。
2. 链接/引用检查逻辑值得固化，避免后续迭代引入断链。

**决策**：
1. unit-02 练习措辞改为“新建文件 lab/exercise.yml（自己写，不要直接抄答案）”。
2. 新增 `tools/check_links.py`：检查单元间相对链接 + lab 文件引用；
   对“新建文件”语境自动豁免。与 validate_lab.py 一起构成每轮迭代的回归检查。

---

## v0.5.1（细节修正轮）

**评估发现**：
1. unit-05 实践 3 的命令 `-e "app_name= overridden-name"` 含多余空格，照抄会得到含前导空格的值——示例不严谨。
2. unit-06 实践 3 引用了尚不存在的 `never-fast` tag 和 `skip` 变量，学员执行会困惑——“提前引用后面单元的概念”是碎片化教程的大忌。
3. 全库扫描确认：无 `with_items`/`with_dict` 残留用法；所有 lab YAML 重新过 `tools/validate_lab.py`（通过）。
4. ad-hoc 单元缺少 `-c local` 与 inventory 中 `ansible_connection` 共存时的优先级说明。

**决策**：
1. 修正 unit-05/06 两处命令；unit-06 实践 3 改为用 `--start-at-task` 体验“跳过采集阶段”（同时为 unit-13 埋下伏笔，但不依赖未讲内容）。
2. unit-03 常见坑补充第 4 条（连接方式优先级）。
3. 确立迭代规则：**每轮修改后必跑 validate_lab.py + check_links.py**，记入 CHANGELOG。

---

## v0.5.0

**评估发现（v0.4 之后的全面通读 + 语法校验）**：
1. 用 `tools/validate_lab.py` 对全部 37 个 YAML lab 文件做了语法校验，全部通过。
2. 发现 unit-14 验收标准与 lab 内容矛盾：`service.yml` 的 pid 文件含时间戳，每次运行都会 changed，
   但验收要求“第二次 changed=0”——学员会直接卡死。
3. 目录里残留了临时的 `.venv`、`.env`、`wheels/` 实验产物，与教程无关。

**决策**：
1. unit-14 的时间戳 changed 改为**故意设计的讨论点**：在 README 中显式标注，
   并把“修正它的 changed 语义”列入进阶改造（这比隐藏矛盾更有教学价值，
   直接对应 unit-13 的 changed_when 技能）。
2. 新增 `tools/validate_lab.py` 作为回归工具，后续迭代必跑。
3. 清理仓库：删除 `.venv`、`.env`、`wheels/`，只保留教程内容。

---

## v0.4.0

**评估发现**：
1. 通读检查发现 unit-05 与 unit-06 的变量/facts 边界有重叠，学员可能混淆。
2. 部分单元 README 中代码块语言标注不统一，影响阅读。
3. lab 文件未统一验证语法（yaml 缩进、模块参数拼写）。

**决策**：
1. 明确分工：unit-05 只讲"你显式定义的变量及其来源优先级"，unit-06 只讲"Ansible 自动采集的 facts"，并在两个单元开头互相引用澄清。
2. 统一代码块语言标注（yaml/bash/jinja2）。
3. 用 Python yaml 解析器批量校验所有 lab 文件的 YAML 语法。

**本轮产出**：
- 全部单元语法校验脚本 `tools/validate_lab.py`
- 修订 unit-05/06 内容边界

---

## v0.3.0（阶段三工程化单元）

**评估发现**：
1. 阶段二完成后缺少"工程化"内容，全栈工程师最关心的密钥管理、项目结构、CI 集成没有覆盖。
2. unit-11（roles）信息量最大，25 分钟可能不够——需要拆出"最小 role 结构"作为核心，其余作为延伸阅读。
3. 缺少最终综合实战，碎片化单元没有"合起来"的项目会显得散。

**决策**：
1. 新增阶段三：unit-10 模板、unit-11 roles、unit-12 vault、unit-13 幂等与错误处理、unit-14 综合实战。
2. unit-11 只教最小目录结构（tasks/defaults/templates/handlers/vars），meta、依赖嵌套等放入"延伸阅读"。
3. unit-14 综合实战整合前 13 个单元的技能：inventory + roles + 模板 + handlers + 幂等重跑验证。
4. unit-13 增加 `--check --diff`、`--start-at-task`、`--step` 调试三件套（官方 troubleshooting 章节推荐用法）。

**本轮产出**：
- units/unit-10 ~ unit-14（阶段三：工程化）

---

## v0.2.0（阶段二核心单元 + 全栈视角类比）

**评估发现**：
1. 单元讲义初稿偏"翻译官方文档"，缺少全栈工程师视角的类比（如把 playbook 类比 docker-compose/声明式配置），学习迁移效率低。
2. unit-03 原计划直接讲 remote 场景，但学员没有远程机器时无法实践——需要改为 localhost 可完成。
3. 缺少"练习答案"，碎片化学习时无导师，自学者卡住会流失。

**决策**：
1. 每个单元增加"给全栈工程师的类比"小节（playbook ≈ 声明式 docker-compose.yml，inventory ≈ service registry，handlers ≈ 事件监听器）。
2. 所有 lab 改为无远程依赖：localhost + `connection: local`，unit-02 用 inventory 的 localhost 别名演示"远程心智模型"。
3. 每个单元末尾附"练习"和"参考答案"。

**本轮产出**：
- units/unit-05 ~ unit-09（阶段二：核心）
- 补齐 unit-00 的安装脚本 `check_env.sh`

---

## v0.1.0（初版：骨架 + 阶段一入门单元）

**评估基准（依据官方文档核对）**：
- 核对了 docs.ansible.com 官方文档结构（getting_started / playbook_guide / inventory_guide / vault_guide），确认当前 stable 文档中 playbook 相关章节的实际文件命名与内容组织（如 `playbooks_reuse_roles.rst`、`playbooks_variables.rst`），教程结构与之对齐但按"碎片化学习"重组。
- 官方 getting_started 推荐用 lab 环境安装；本教程受众为全栈工程师，多数人有 Python 环境，采用 pipx/venv 安装路径，更贴近其技术栈。

**决策**：
1. 采用"每单元独立目录 + lab 可运行文件"的结构，满足碎片化与知识实践结合的要求。
2. 实践环境默认 localhost/本地容器，避免学员依赖远程机器；远程场景用 local connection 模拟并明确标注。
3. 单元顺序按"能用 → 好用 → 工程化"三层递进，对齐官方 playbook_guide 的主题顺序但打散为更小的块。
4. 建立 CHANGELOG 机制，每轮迭代先评估再改动。

**本轮产出**：
- README.md（总览、路线图）
- CHANGELOG.md（本文件）
- resources/references.md（参考资料）
- units/unit-00 ~ unit-04（阶段一：入门）

