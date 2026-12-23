import requests

url = "http://127.0.0.1:8000/generate_cases"

json_data = {
    "interface_desc": "创建订单接口：POST /api/orders，参数：productName(string，必填)，unitPrice(float,必填),quantity(int,必填),"
                      "remark(string,选填)",
    "count": 3
}
resp = requests.post(url, json=json_data, timeout=60)
# 打印状态码和返回 JSON
print(resp.status_code)
print(resp.json())
