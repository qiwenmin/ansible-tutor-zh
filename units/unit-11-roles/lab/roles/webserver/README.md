# Role: webserver

最小的示例 role，演示标准目录结构：

```
roles/webserver/
├── defaults/main.yml   # 默认变量（使用契约，可被覆盖）
├── tasks/main.yml      # 入口任务
├── handlers/main.yml   # handlers（配置变化时 reload）
└── templates/          # Jinja2 模板
```

## 变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `app_name` | myapp-default | 应用名 |
| `app_port` | 8080 | 监听端口 |
| `app_env` | development | 环境名 |

> 本 lab 的 `group_vars/workstations.yml` 把 `app_name` 改为 `myapp`、`app_port` 同为 8080：
> 前者能看出"defaults 被覆盖"的效果，后者故意保持一致以便观察幂等（连跑两次 changed=0）。
> 想看 `-e` 的最高优先级，跑 `ansible-playbook -i inventory.yml site.yml -e "app_port=9999"`。