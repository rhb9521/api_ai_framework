# 导入我们昨天写好的大模型客户端（用做生成层）
from helper.ai_client import client
import json

# 1.模拟本地知识库（这就是我们要“检索”的资料）
# 假设我们是一家卖手机的店，知识库里只有一条规则
KNOWLEDGE_BASE = [
    "小天才电话手表 X1 的保修期是 1 年，只换不修。",
    "机械键盘 K99 不支持无理由退货。"
]


# 2.简单的检索函数（模拟"查资料"）
def retrieve_context(question):
    # 这是一个极度简化的检索：只要问题里有“手表”，就把第一条资料拿出来
    if "手表" in question or "保修" in question:
        return KNOWLEDGE_BASE[0]
    # 如果问键盘，就返回第二条
    elif "键盘" in question or "退货" in question:
        return KNOWLEDGE_BASE[1]
    # 如果问的完全不在知识库里，那就返回空
    return "抱歉，知识库中没有相关信息"


# 3.生成答案的函数（把查到的资料和问题，一起扔给大模型）
def rag_answer(question):
    # 第一步：查资料
    context = retrieve_context(question)
    # 如果知识库里没查到，直接回绝（防止大模型瞎编）
    if "抱歉" in context:
        return {"answer": context, "context": ""}
    # 第二步：让大模型根据资料生成回答
    prompt = f"""
    你是客服助手。请严格根据以下【参考资料】回答用户问题。
    如果参考资料里没有答案，请直接说“不知道”，绝对不要自己编造。

    【参考资料】：{context}
    【用户问题】：{question}
    """
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}]
    )
    answer = response.choices[0].message.content
    # 返回生成的答案，以及我们用来测试的参考资料
    return {"answer": answer, "context": context}


if __name__ == '__main__':
    print("问：手表保修多久？")
    print(rag_answer("问：手表保修多久？"))

    print("\n问：键盘可以退货吗？")
    print(rag_answer("问：键盘可以退货吗？"))

    print("\n问：快递费包吗？")
    print(rag_answer("问：快递费包吗？"))
