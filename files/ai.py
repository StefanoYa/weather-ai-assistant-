# ============================================================
# ai.py — AI建议生成模块
# 作用：接收天气数据，调用 OpenAI API，生成实用的生活建议
# ============================================================

from openai import OpenAI 
import os                  # os 模块用于读取环境变量（存放API Key）


def get_ai_suggestion(weather_data: dict) -> str:
    """
    主函数：根据天气数据，让AI生成出行和穿衣建议

    参数: weather_data (dict) - weather.py 返回的天气字典
    返回: AI生成的建议文字（字符串）

    整体流程：
    1. 从环境变量读取 API Key（安全做法，不硬编码在代码里）
    2. 把天气数据整理成人类语言（prompt）
    3. 发送给 OpenAI API
    4. 提取回复文本并返回

    ❗ 常见报错原因：
    - OPENAI_API_KEY 环境变量没设置 → 看文末"运行步骤"
    - API Key 不正确或已过期 → 去 platform.openai.com 检查
    - 余额不足 → 充值或使用免费额度
    - 网络无法访问 OpenAI → 需要代理
    """

    # --- 第一步：初始化 OpenAI 客户端 ---
    # OpenAI() 会自动从环境变量 OPENAI_API_KEY 读取密钥
    # 这样做的好处：API Key 不会出现在代码里，不会被误传到 GitHub
    api_key = os.environ.get("DEEPSEEK_API_KEY") 
    if not api_key:
        raise Exception(
            "未找到 OpenAI API Key！\n"
            "请在终端运行：export OPENAI_API_KEY='你的key'\n"
            "或在 .env 文件中设置 OPENAI_API_KEY=你的key"
        )

    client = OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com"   # ← 换这里
        )

    # --- 第二步：构造 Prompt（提示词）---
    # Prompt 就是我们发给AI的"问题"，质量决定了AI回答的质量
    # 我们把天气数据转成自然语言，再明确告诉AI要回答什么

    city = weather_data.get("city", "未知城市")
    country = weather_data.get("country", "")
    temp = weather_data.get("temperature", "?")
    feels_like = weather_data.get("feels_like", "?")
    humidity = weather_data.get("humidity", "?")
    wind_speed = weather_data.get("wind_speed", "?")
    precipitation = weather_data.get("precipitation", 0)
    description = weather_data.get("description", "未知")

    # f-string 是 Python 格式化字符串的方式，{变量名} 会被替换成实际值
    prompt = f"""
当前天气信息如下：
- 城市：{city}，{country}
- 天气状况：{description}
- 气温：{temp}°C（体感温度：{feels_like}°C）
- 湿度：{humidity}%
- 风速：{wind_speed} km/h
- 降水量：{precipitation} mm

请根据以上天气数据，用友好、实用的中文给出今日生活建议，包含：
1. 穿衣建议（具体说穿什么）
2. 出行建议（是否带伞、防晒等）
3. 健康提示（如有特殊天气）
4. 今日一句话总结

要求：简洁实用，不超过200字，语气亲切自然。
"""

    # --- 第三步：调用 OpenAI API ---
    # 这是整个项目最核心的API调用
    # 就像发了一封"信"给AI，等它回复

    response = client.chat.completions.create(
        # model 名字改一下
        model="deepseek-chat", 

        messages=[
            {
                # system 消息：设定AI的角色和行为准则
                "role": "system",
                "content": "你是一个专业的天气助手，根据天气数据提供实用的生活建议。回答要简洁、友好、接地气。"
            },
            {
                # user 消息：用户的实际问题（也就是我们构造的prompt）
                "role": "user",
                "content": prompt
            }
        ],

        max_tokens=400,    # 最多生成400个token（大约200-300个中文字）
        temperature=0.7,   # 创造性程度：0=保守固定，1=充满创意。0.7是平衡点
    )

    # --- 第四步：提取AI的回复文本 ---
    # response 是一个复杂的对象，我们只需要其中的文字内容
    # response.choices[0].message.content 就是AI生成的文字

    suggestion = response.choices[0].message.content

    # 去掉首尾空白字符（换行符、空格等）
    return suggestion.strip()


def get_ai_suggestion_safe(weather_data: dict) -> str:
    """
    安全版本：如果AI调用失败，返回基于规则的备用建议
    这样即使没有API Key，项目也能跑起来展示基本功能

    在生产环境中，这种"降级处理"非常重要
    """
    try:
        return get_ai_suggestion(weather_data)
    except Exception as e:
        # AI调用失败时，用简单规则生成备用建议
        return _fallback_suggestion(weather_data, str(e))


def _fallback_suggestion(weather_data: dict, error_msg: str) -> str:
    """
    备用建议生成器（无需API Key）
    当OpenAI调用失败时使用，确保用户总能看到一些建议
    """
    temp = weather_data.get("temperature", 20)
    description = weather_data.get("description", "")
    wind_speed = weather_data.get("wind_speed", 0)
    precipitation = weather_data.get("precipitation", 0)

    suggestions = []

    # 根据气温推荐穿衣
    if temp <= 5:
        suggestions.append("🧥 天气寒冷，建议穿厚棉衣或羽绒服，做好保暖。")
    elif temp <= 15:
        suggestions.append("🧣 天气凉爽，建议穿外套或毛衣。")
    elif temp <= 25:
        suggestions.append("👕 天气舒适，薄外套或长袖即可。")
    else:
        suggestions.append("👗 天气炎热，建议穿轻薄透气的衣物，注意防晒。")

    # 根据降水推荐带伞
    if precipitation > 0 or "雨" in description:
        suggestions.append("☂️ 有降水，出门记得带伞。")

    # 根据风速提示
    if wind_speed > 30:
        suggestions.append("💨 风力较大，注意防风。")

    suggestions.append(f"\n⚠️ AI建议暂时不可用（{error_msg[:50]}），以上为系统自动建议。")

    return "\n".join(suggestions)
