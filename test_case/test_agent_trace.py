import pytest

from helper.simple_agent import ask_agent_with_tools


def test_agent_calls_correct_tool():
    """
    验证 Agent 对“查询订单 12345 的状态”这一请求：
    1. 调用了正确的工具 query_order
    2. 参数 order_id 提取正确
    """
    trace = ask_agent_with_tools("请帮我查一下123456789这个订单的订单状态")
    print(f"\nAgent轨迹：{trace}")
    assert trace["tool_called"] == "query_order", "Agent使用错了接口工具"
    assert trace["arguments"]["order_id"] == "123456789", "订单号提取错误"


def test_agent_without_orderid():
    """
    验证 Agent 对“不查询订单号”这一请求：
    1. 应不调用查询订单接口，返回的是错误信息
    2. 没有提取订单号，返回的是错误信息
    """
    trace = ask_agent_with_tools("今天的天气怎么样啊？")
    print(f"\nAgent轨迹：{trace}")
    assert trace["tool_called"] is None, "天气问题不应该调用查询订单接口"
    assert trace["arguments"] is None, "不应该提取任何订单参数"
