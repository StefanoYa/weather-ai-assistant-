# ============================================================
# app.py — Flask 主程序（项目的"大脑"和"交通枢纽"）
# 作用：启动Web服务器，接收用户请求，协调各模块，返回结果
#
# Flask 工作原理（大白话）：
# Flask 就像一个餐厅服务员：
# - 顾客（浏览器）点菜（发请求）
# - 服务员（Flask）记下菜单（路由匹配）
# - 通知厨房（weather.py、ai.py）做菜
# - 把菜（HTML页面）端给顾客
# ============================================================

from flask import Flask, render_template, request, jsonify
# Flask       - 主框架类，用来创建Web应用
# render_template - 渲染HTML模板（把数据填进HTML页面）
# request     - 获取用户发来的请求数据（表单、参数等）
# jsonify     - 把Python字典转成JSON格式返回给前端

from weather import get_weather           # 导入我们写的天气模块
from ai import get_ai_suggestion_safe     # 导入AI建议模块（安全版）


# ============================================================
# 创建 Flask 应用实例
# __name__ 是 Python 内置变量，表示当前文件的名字
# Flask 用它来确定模板、静态文件在哪里找
# ============================================================
app = Flask(__name__)


# ============================================================
# 路由 1：首页
# @app.route("/") 是一个"装饰器"，告诉Flask：
# 当用户访问 http://localhost:5000/ 时，执行下面的函数
# ============================================================
@app.route("/")
def index():
    """
    首页视图函数
    当用户首次打开网页时，直接显示空白的输入页面
    render_template 会去 templates/ 文件夹找 index.html，并返回给浏览器
    """
    return render_template("index.html")


# ============================================================
# 路由 2：处理天气查询
# methods=["POST"] 表示只接受 POST 请求
# POST 请求：表单提交、数据量大、适合发送用户输入
# GET  请求：网址访问、参数在URL里、适合查询操作
# ============================================================
@app.route("/weather", methods=["POST"])
def weather():
    """
    天气查询视图函数
    这是整个项目的核心路由，处理用户的查询请求

    数据流向：
    浏览器表单提交 → Flask接收 → 查天气 → 问AI → 返回结果
    """

    # --- 第一步：从请求中获取用户输入的城市名 ---
    # request.form 是一个字典，存储了表单提交的所有数据
    # .get("city", "") 安全地获取"city"字段，默认值为空字符串
    city = request.form.get("city", "").strip()
    # .strip() 去掉首尾的空格，避免用户多敲了空格导致查询失败

    # --- 第二步：验证输入 ---
    if not city:
        # 如果城市名为空，返回错误信息（JSON格式）
        # jsonify 把字典转成 JSON，前端 JavaScript 可以直接解析
        return jsonify({
            "success": False,
            "error": "请输入城市名称"
        }), 400  # 400 是 HTTP 状态码，表示"客户端请求有误"

    # --- 第三步：调用 weather.py 获取天气数据 ---
    try:
        # get_weather() 是 weather.py 里的函数
        # 成功时返回天气字典，失败时抛出异常
        weather_data = get_weather(city)

    except Exception as e:
        # 如果天气获取失败（城市不存在、网络问题等）
        # 把错误信息返回给前端显示
        return jsonify({
            "success": False,
            "error": f"获取天气失败：{str(e)}"
        }), 500  # 500 表示"服务器内部错误"

    # --- 第四步：调用 ai.py 生成AI建议 ---
    # 注意：即使AI失败，get_ai_suggestion_safe 也会返回备用建议
    # 所以这里不需要 try/except
    ai_suggestion = get_ai_suggestion_safe(weather_data)

    # --- 第五步：把所有数据打包，返回给前端 ---
    # 成功时返回包含天气数据和AI建议的完整JSON
    return jsonify({
        "success": True,
        "weather": weather_data,     # 天气数据字典
        "suggestion": ai_suggestion  # AI生成的建议文字
    })


# ============================================================
# 程序入口
# if __name__ == "__main__" 的意思：
# 只有直接运行这个文件时（python app.py），才执行下面的代码
# 如果是被其他文件 import 进来，则不执行
# ============================================================
if __name__ == "__main__":
    print("=" * 50)
    print("🌤️  AI天气助手已启动！")
    print("📌 访问地址：http://localhost:5000")
    print("=" * 50)

    app.run(
        debug=True,   # 开发模式：代码修改后自动重启，显示详细错误信息
                      # ⚠️ 上线时必须改成 debug=False！
        host="0.0.0.0",  # 监听所有网络接口（本机可以访问）
        port=5000         # 端口号，访问时用 :5000
    )
