import json
import os

from openai import OpenAI

# 1. 初始化客户端 (DeepSeek 兼容 OpenAI 格式)
api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise RuntimeError("缺少api_key值")
client = OpenAI(
    api_key=api_key,  # <--- 替换这里
    base_url="https://api.deepseek.com"
)

# 2. 发起对话
print("正在请求 AI 生成测试账号...")
try:
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是一个测试数据生成助手，只输出 JSON 格式。"},
            {"role": "user", "content": "请生成一个包含 username 和 password 的测试账号，username 叫 test_admin，密码是 123456。"}
        ],
        response_format={"type": "json_object"}  # 核心：强制大模型返回 JSON 格式
    )

    # 3. 提取并解析结果
    result_text = response.choices[0].message.content
    print("\n--- AI 返回的原始文本 ---")
    print(result_text)

    data = json.loads(result_text)
    print("\n--- 解析后的 Python 字典 ---")
    print(data)
    print(f"\n✅ 成功提取用户名: {data['username']}")

except Exception as e:
    print(f"\n❌ 出错了！请检查报错信息：{e}")
