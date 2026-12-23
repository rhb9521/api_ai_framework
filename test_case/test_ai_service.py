import pytest
import requests

host = "http://127.0.0.1:8000"


def test_generate_cases_api():
    # 构造符合GenerateRequest的请求内容
    json_data = {
        "interface_desc": "创建订单接口：POST /api/orders，参数：productName(string，必填)，unitPrice(float,必填),quantity(int,必填),"
                          "remark(string,选填)",
        "count": 3
    }
    # 请求接口
    resp = requests.post(f"{host}/generate_cases", json=json_data, timeout=60)
    # 获取返回结果
    data = resp.json()
    print(data)
    # 断言返回的结果内是否包含case，确保用例生成成功
    assert "cases" in data
    # 断言返回的结果中的case数量不小于1条
    assert len(data["cases"]) > 1
    # 断言返回的case结构与要求的一致
    for i in data["cases"]:
        assert "title" in i and "request_body" in i and "expected" in i
