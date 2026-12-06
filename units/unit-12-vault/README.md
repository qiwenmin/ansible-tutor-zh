# Unit 12 · Vault 与密钥管理：不要明文提交密码

> - **预计时长**：20 分钟
> - **前置要求**：Unit 05（变量）完成
> - **学习目标**：
>   1. 理解为什么密钥不能明文进 git
>   2. 会用 `ansible-vault` 加密/解密/查看文件
>   3. 会用 vault 密码文件 + CI 注入的生产模式
>   4. 知道 vault 的边界（它保护静态存储，不保护运行时内存）

---

## 1. 知识：威胁模型先行

Ansible 项目里常见的秘密：SSH 密码/密钥 passphrase、API token、数据库密码、TLS 私钥。
**明文提交的后果**：git 历史永久留存、镜像/制品扩散、离职人员本地残留。

Ansible 的方案：**Ansible Vault** —— 用对称密钥（AES）加密 YAML 文件，解密只发生在执行时的内存里。

### 核心操作

```bash
ansible-vault encrypt secrets.yml      # 加密文件（执行时交互输密码）
ansible-vault view secrets.yml         # 查看（不落盘明文）
ansible-vault edit secrets.yml         # 解密编辑、保存时再加密
ansible-vault decrypt secrets.yml      # 解密（危险，用完再加密回去）
ansible-vault rekey secrets.yml        # 换密码

# 执行带 vault 的 playbook
ansible-playbook site.yml --ask-vault-pass          # 交互输密码
ansible-playbook site.yml --vault-password-file ~/.vault_pass   # 从文件读（CI 用）

# 多密码源：不同环境用不同密码，按 label 引用
ansible-playbook site.yml --vault-id dev@~/.vault_pass_dev --vault-id prod@~/.vault_pass_prod
```

### 生产模式（CI/CD）

1. vault 密码 **不进 git**：放在 CI 的 secret 管理器（GitHub Actions secrets、Vault、KMS…）。
2. CI 运行时把密码写入临时文件或环境变量，`--vault-password-file` 引用。
3. 本地开发用 `--ask-vault-pass` 或个人密码文件。

### 加密的粒度

- **整文件加密**（最常用）：`group_vars/prod/vault.yml` 整文件密文。
- **单变量加密**：`!vault | ...` 块标记住在明文文件里（部分加密，diff 友好，但管理分散）。

> **给全栈工程师的类比**：vault 文件 ≈ 加密的 `.env` 提交进仓库，解密密钥只在部署环境的 secret store 里。
> 注意它 **不是**"密钥管理系统"：vault 只解决"密文可以入库"这一个问题，
> 谁持有密码谁就能解密——所以密码本身的托管（谁能拿到、怎么轮换、怎么审计）仍在 vault 之外。
> 更进一步的方案是接 HashiCorp Vault / AWS Secrets Manager 做动态密钥——本教程教 vault 文件这一层就够了。

## 2. 实践

```bash
cd units/unit-12-vault/lab

# 1. 先创建并加密一个 secrets 文件
cp secrets.plain.yml secrets.yml
ansible-vault encrypt secrets.yml --vault-password-file vault_pass
# 此时 secrets.yml 是密文（$ANSIBLE_VAULT 开头）

# 2. 查看与编辑
ansible-vault view secrets.yml --vault-password-file vault_pass
ansible-vault edit secrets.yml --vault-password-file vault_pass   # 改完保存自动再加密

# 3. 运行使用 vault 变量的 playbook
ansible-playbook -i inventory.yml use-vault.yml --vault-password-file vault_pass

# 4. 故意不传密码文件，观察报错形态（CI 里配错密码的典型症状）
ansible-playbook -i inventory.yml use-vault.yml 2>&1 | head -5
# 若你的环境配置了免交互 vault 密码源，此步可能不报错，跳过即可

# 5. 验证密文：cat secrets.yml 看到的是乱码块
head -3 secrets.yml
```

> 重点观察最后一个 task：它 **故意没加** `no_log`，所以 `db_password` 的明文会直接出现在
> 输出里——这就是"日志泄露"最朴素的发生方式。对照上一个 task 的 `no_log: true`，
> 体会 vault 与 no_log 的分工：vault 管 **存储**（文件是密文），no_log 管 **输出**（日志里没有明文）。
> 两者都需要，缺一个都会漏。

> `vault_pass` 文件在本 lab 里是 **练习用假密码**，内容 `lab-only-not-real`。
> 真实项目里这个文件绝不进 git（写进 `.gitignore`），CI 里由 secret 管理器注入。
> 本仓库的 `vault_pass` 是 **故意入库的练习夹具**（见 .gitignore 注释）；
> 你执行实践 1 生成的 `secrets.yml`（密文）已被 .gitignore 排除，
> 练习结束后建议删除，保持仓库干净。

## 3. 常见坑

1. **加密后忘了密码** → 数据不可恢复（对称加密没有后门）。团队项目要有密码托管流程。
2. **`decrypt` 后忘记 encrypt 回去** → 明文躺在工作区。习惯：decrypt 只做临时查看，用 `view` 代替。
3. **vault 变量名与 group_vars 冲突** → 同名变量多处定义时按 unit-05 优先级走，vault 文件本身不改变优先级，只改变存储形态。
4. **以为 vault 加密了运行时** → 执行时变量在控制节点内存中是明文；`no_log: true` 可以防止值被打进日志（本单元 lab 的 use-vault.yml 里有示例）。
   注意 `no_log` 会一并掉该 task 的 `--diff` 与 `-v` 详情，排查时可临时改成 `no_log: false`。
5. **CI 里交互式卡住** → CI 环境没有 tty，必须用 `--vault-password-file` 或 `--vault-id`。
6. **密码文件权限**：`--vault-password-file` 指向的文件建议 `chmod 600`；
   若写成可执行程序（带 shebang 的脚本），vault 密码从它的 **stdout** 读取。

## 4. 练习

1. 完成上面实践 1\~4，记录"不传密码文件"时的报错关键词（以后在 CI 日志里一眼认出）。
2. 用 `ansible-vault rekey` 给 `secrets.yml` 换一个新密码，**并让新密码写回 `vault_pass`**
   （否则后续实践全都解不开）。先想清楚顺序：rekey 解密时用的是 **旧** 密码。
3. 思考题：`group_vars/all/vault.yml` 和 `group_vars/all/vars.yml` 同时存在时，推荐怎么划分内容？为什么？
   注意这两者 **都** 属于 unit-05 优先级表里的 `group_vars` 层，同名变量的覆盖关系不由"谁是 vault"决定。

<details markdown="block">
<summary>参考答案</summary>

1. 报错含 `Attempting to decrypt but no vault secrets found` 或要求输入密码后失败。
2. 顺序：先复制一份旧密码文件（`cp vault_pass old_pass`），再执行
   `ansible-vault rekey secrets.yml --vault-password-file old_pass`（交互输入新密码），
   成功后把新密码写回 `vault_pass`。反过来（先改 vault_pass 再 rekey）会因
   旧密码文件已变而解密失败。练习完记得 `rm old_pass`。
3. `vault.yml` 只放敏感变量（密文），`vars.yml` 放非敏感配置（明文可 review）。好处：review 非敏感变更不受干扰；vault 文件可以整文件加密/轮换密码；泄露面最小。

</details>

---

**下一站**：[Unit 13 · 幂等性与错误处理：放心重跑](../unit-13-idempotency/README.md)