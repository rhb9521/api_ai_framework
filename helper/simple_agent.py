import json

from helper.ai_client import client


def query_order(order_id):
    """
    模拟外部工具：根据订单号返回状态。
    作用：表示 Agent 可以调用的一个真实业务工具。
    真实场景里这里可能是 requests 去调后端接口。
    """
    return f"订单 {order_id} 的状态是：已发货"


def ask_agent_with_tools(user_question: str) -> dict:
    """
    模拟一个会做工具调用决策的 Agent。
    它不真正执行工具，只返回调用轨迹：调了什么工具、参数是什么。
    测试目的：验证 Agent 是否调对了工具、传对了参数。
    """
    # trace 字典用来保存调用轨迹
    trace = {"tool_called": None, "arguments": None}
    # 要求大模型输出“工具调用计划”
    prompt = f"""
    你是订单客服。用户问题：{user_question}
    如果你需要查询订单状态，请输出 JSON：
    {{"tool": "query_order", "arguments": {{"order_id": "提取到的订单号"}}}}
    否则直接回答用户。
    请严格只输出 JSON。
    """
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    # 讲返回的字符串json数据转换为python字典格式
    result = json.loads(response.choices[0].message.content)
    # 将大模型决策结果填入轨道
    trace["tool_called"] = result.get("tool")
    trace["arguments"] = result.get("arguments")
    return trace
