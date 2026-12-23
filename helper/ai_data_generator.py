import json
from helper.ai_client import client  # 直接导入昨天写好的 client


def generate_boundary_data():
    print("正在请求 AI 生成边界测试数据...")

    # 精心设计的 Prompt
    prompt = """
    你是一个资深测试数据专家。请针对“创建订单”接口生成 5 组边界测试数据。
    参数要求：productName(字符串), unitPrice(浮点数), quantity(整数)。
    要求：必须包含正常值、空字符串、超长字符串、负数、以及数字类型异常（如字符串代替数字）。
    请严格输出一个 JSON 字典格式，包含一个名为 'test_cases' 的数组，不要包含任何其他解释文字。
    格式示例：
    {
      "test_cases": [
        {"productName": "正常商品", "unitPrice": 10.0, "quantity": 1}
      ]
    }
    """

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"}
        )

        # 解析并提取数据
        result = json.loads(response.choices[0].message.content)
        cases = result.get("test_cases", [])

        # 保存到本地 JSON 文件，给 pytest 用
        with open('ai_cases.json', 'w', encoding='utf-8') as f:
            json.dump(cases, f, ensure_ascii=False, indent=4)

        print("✅ 数据生成成功！已保存到 ai_cases.json 文件中：")
        print(json.dumps(cases, indent=2, ensure_ascii=False))
        return cases

    except Exception as e:
        print(f"❌ 出错了：{e}")


if __name__ == '__main__':
    generate_boundary_data()
