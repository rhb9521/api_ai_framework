# 该文件为：业务逻辑层，调用大模型生成测试用例；把“调大模型生成用例”的逻辑单独抽出来。将来不管用 HTTP、CLI 还是定时任务，都能复用，不用重写调模型代码
import json
from helper.ai_client import client


def generate_cases(interface_desc: str, count: int) -> list:
    """
    调大模型，根据接口描述生成测试用例列表。
    为什么单独抽：与接口层解耦，可复用。
    返回 list[dict]，后续由 app.py 按模型校验。
    """
    prompt = f"""
你是资深测试工程师。请根据以下接口描述生成 {count} 条测试用例。
接口描述：{interface_desc}
要求：
1. 覆盖正常场景、必填缺失、边界值、类型异常。
2. 只输出 JSON，格式：{{"cases": [{{"title": "...", "request_body": {{...}}, "expected": "..."}}]}}
"""
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"},
        timeout=30
    )
    data = json.loads(response.choices[0].message.content)
    return data.get("cases", [])
