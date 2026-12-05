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