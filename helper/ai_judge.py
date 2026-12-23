import json

from helper.ai_client import client


def semantic_match(expected: str, actual: str) -> tuple[bool, str]:
    """
        让 AI 充当裁判，判断 expected 和 actual 的语义是否一致
        返回: (是否匹配, AI的裁判理由)
        """
    prompt = f"""
        你是一个严格的测试断言裁判。请判断【实际返回】是否在语义上等同于【期望结果】。
        【期望结果】: {expected}
        【实际返回】: {actual}

        要求：
        1. 只要核心业务含义一致，哪怕标点符号、语气不同，也视为匹配（pass=true）。
        2. 请严格只输出 JSON 格式，不要包含任何其他解释文字。
        3. 格式：{{"result": "通过/不通过", "reason": "判断理由"}}
        """
    try:
        response = client.chat.completions.create(
            model='deepseek-chat',
            messages=[{'role': 'user', 'content': prompt}],
            response_format={'type': 'json_object'},
            timeout=15  # <--- 加上这行，最长等15秒，超时直接抛异常
        )
        result = json.loads(response.choices[0].message.content)
        return result.get("result", False), result.get("reason", "AI未返回理由")
    except Exception as e:
        # 如果 AI 调用失败，默认判错，并把错误信息作为理由
        return False, f"AI裁判调用异常：{e}"


def analyze_failure(log_content):
    """
    让 AI 分析测试失败日志
    """
    print("\n🤖 正在请 AI 分析失败日志...")
    prompt = f"""
    你是一个资深的自动化测试专家。请分析以下测试失败的日志内容，找出可能的原因，并给出修复建议。
    要求：输出格式清晰，包含【可能原因】和【修复建议】两部分。

    【日志内容】：
    {log_content}
    """

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        timeout=20
    )
    return response.choices[0].message.content


if __name__ == '__main__':
    exp1 = "商品数量不能为空"
    act1 = "quantity字段不能为空，请检查参数。"
    print(f"测试1：期望[{exp1}] vs 实际[{act1}]")
    print(semantic_match(exp1, act1))  # 预期返回 (True, "语义一致...")

    exp2 = "库存不足"
    act2 = "用户未登录"
    print(f"测试2：期望[{exp2}] vs 实际[{act2}]")
    print(semantic_match(exp2, act2))  # 预期返回 (False, "语义不符...")
