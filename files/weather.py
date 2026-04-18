# ============================================================
# weather.py — 天气数据获取模块
# 作用：根据城市名，调用天气API获取实时天气数据
# ============================================================

import requests  # requests 是 Python 发送网络请求的工具，就像浏览器一样

# 使用 Open-Meteo（免费、无需API Key）+ Geocoding API 获取真实天气
# 整体流程：城市名 → 经纬度坐标 → 天气数据

def get_coordinates(city_name: str) -> dict | None:
    """
    第一步：把城市名翻译成经纬度坐标
    为什么要这一步？因为天气API需要经纬度，不接受城市名

    参数: city_name (str) - 城市名，例如 "Tokyo" 或 "北京"
    返回: {"lat": 纬度, "lon": 经度, "display_name": 城市全名} 或 None（找不到时）
    """
    url = "https://geocoding-api.open-meteo.com/v1/search"

    # params 是请求的查询参数，相当于网址里 ?name=Tokyo&count=1
    params = {
        "name": city_name,
        "count": 1,         # 只要第一个结果
        "language": "zh",   # 返回中文地名
        "format": "json"
    }

    try:
        # requests.get() 就是发送一个 GET 请求，就像在浏览器地址栏输入网址
        response = requests.get(url, params=params, timeout=10)
        # timeout=10 表示10秒没响应就放弃，避免一直卡着

        # .raise_for_status() 如果服务器返回错误（如404、500），就抛出异常
        response.raise_for_status()

        # .json() 把服务器返回的 JSON 字符串解析成 Python 字典
        data = response.json()

        # 检查是否有结果
        if not data.get("results"):
            return None  # 找不到这个城市

        result = data["results"][0]
        return {
            "lat": result["latitude"],
            "lon": result["longitude"],
            "display_name": result.get("name", city_name),
            "country": result.get("country", "")
        }

    except requests.exceptions.Timeout:
        # 专门捕获超时错误
        raise Exception(f"查询城市坐标超时，请检查网络连接")
    except requests.exceptions.RequestException as e:
        # 捕获所有其他网络错误（DNS失败、连接拒绝等）
        raise Exception(f"查询城市坐标失败: {str(e)}")


def get_weather(city_name: str) -> dict:
    """
    主函数：获取指定城市的天气数据
    这是 weather.py 对外暴露的唯一接口，app.py 只需调用这一个函数

    参数: city_name (str) - 用户输入的城市名
    返回: 包含天气信息的字典，供 ai.py 和前端使用

    ❗ 常见报错原因：
    - 城市名拼写错误（API找不到城市）
    - 网络不通（requests超时）
    - API服务临时故障（retry一下通常可以）
    """

    # --- 第一步：获取城市坐标 ---
    coords = get_coordinates(city_name)
    if not coords:
        # 找不到城市时，给用户友好的错误提示
        raise Exception(f"找不到城市「{city_name}」，请检查拼写（建议用英文城市名）")

    # --- 第二步：用坐标查询天气 ---
    # Open-Meteo 是免费天气API，不需要注册和API Key
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": coords["lat"],
        "longitude": coords["lon"],
        # current 参数指定要获取哪些当前天气数据
        "current": [
            "temperature_2m",           # 气温（2米高度，单位：°C）
            "relative_humidity_2m",     # 湿度（%）
            "apparent_temperature",     # 体感温度
            "weather_code",             # 天气状况代码（晴、雨、雪等）
            "wind_speed_10m",           # 风速（km/h）
            "precipitation"             # 降水量（mm）
        ],
        "timezone": "auto",  # 自动根据坐标设置时区
        "forecast_days": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        raise Exception("获取天气数据超时，请稍后重试")
    except requests.exceptions.RequestException as e:
        raise Exception(f"获取天气数据失败: {str(e)}")

    # --- 第三步：解析原始数据，转换成易读格式 ---
    current = data["current"]

    # 把天气代码转成中文描述（WMO天气代码标准）
    weather_desc = _parse_weather_code(current.get("weather_code", 0))

    # 整理成结构清晰的字典，方便后续使用
    weather_info = {
        "city": coords["display_name"],
        "country": coords["country"],
        "temperature": round(current.get("temperature_2m", 0), 1),         # 气温 °C
        "feels_like": round(current.get("apparent_temperature", 0), 1),    # 体感温度 °C
        "humidity": current.get("relative_humidity_2m", 0),                # 湿度 %
        "wind_speed": round(current.get("wind_speed_10m", 0), 1),          # 风速 km/h
        "precipitation": current.get("precipitation", 0),                  # 降水量 mm
        "description": weather_desc,                                        # 天气描述（中文）
        "weather_code": current.get("weather_code", 0),
    }

    return weather_info


def _parse_weather_code(code: int) -> str:
    """
    把 WMO 天气代码（数字）转换成人类可读的中文描述
    下划线开头 _parse_weather_code 表示这是模块内部使用的函数，不对外暴露

    WMO 代码参考：https://open-meteo.com/en/docs
    """
    code_map = {
        0: "晴天",
        1: "基本晴朗", 2: "局部多云", 3: "阴天",
        45: "有雾", 48: "积冰雾",
        51: "小毛毛雨", 53: "中毛毛雨", 55: "大毛毛雨",
        61: "小雨", 63: "中雨", 65: "大雨",
        71: "小雪", 73: "中雪", 75: "大雪",
        77: "雪粒",
        80: "小阵雨", 81: "中阵雨", 82: "强阵雨",
        85: "小阵雪", 86: "大阵雪",
        95: "雷暴", 96: "小冰雹雷暴", 99: "大冰雹雷暴",
    }
    return code_map.get(code, f"未知天气（代码{code}）")
