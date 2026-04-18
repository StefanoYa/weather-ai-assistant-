# 🌤️ AI天气助手 — 启动指南

## 📁 项目结构

```
ai-weather-assistant/
├── app.py              # Flask主程序（入口文件）
├── weather.py          # 天气数据获取（调用免费API）
├── ai.py               # AI建议生成（调用OpenAI）
├── templates/
│   └── index.html      # 前端页面
└── requirements.txt    # 依赖包清单
```

## 🚀 运行步骤

### 第一步：安装依赖
```bash
pip install -r requirements.txt
```

### 第二步：设置 OpenAI API Key
```bash
# macOS / Linux
export OPENAI_API_KEY="sk-你的key放这里"

# Windows CMD
set OPENAI_API_KEY=sk-你的key放这里

# Windows PowerShell
$env:OPENAI_API_KEY="sk-你的key放这里"
```
> ⚠️ API Key 去这里获取：https://platform.openai.com/api-keys
> 没有Key也没关系！程序会自动使用备用建议，其他功能正常运行。

### 第三步：启动服务
```bash
python app.py
```

### 第四步：打开浏览器
访问 http://localhost:5000

---

## ❗ 常见报错 & 解决方法

| 报错信息 | 原因 | 解决方法 |
|---------|------|---------|
| `ModuleNotFoundError: flask` | 依赖未安装 | 运行 `pip install -r requirements.txt` |
| `找不到城市` | 城市名拼写错误 | 用英文城市名，如 Shanghai、Tokyo |
| `openai.AuthenticationError` | API Key 无效 | 检查 Key 是否正确设置 |
| `Connection refused` | Flask未启动 | 先运行 `python app.py` |
| `requests.exceptions.Timeout` | 网络慢或API服务故障 | 检查网络，稍后重试 |

---

## 🎯 各模块学习重点

### weather.py
- `requests.get()` 如何发 HTTP 请求
- URL 参数（params）是什么
- `.json()` 把响应转成字典
- `try/except` 处理网络错误

### ai.py
- OpenAI SDK 的 `chat.completions.create()` 用法
- `system` vs `user` 角色的区别
- `temperature` 参数控制创意程度
- 环境变量存 API Key 的安全做法

### app.py
- `@app.route()` 装饰器定义URL路由
- `request.form.get()` 获取表单数据
- `jsonify()` 返回 JSON 格式响应
- HTTP 状态码（200/400/500）含义

### index.html (JavaScript)
- `fetch()` API 向后端发送请求
- `async/await` 处理异步操作
- DOM 操作：`getElementById` + `textContent`
- 前后端数据传输流程
