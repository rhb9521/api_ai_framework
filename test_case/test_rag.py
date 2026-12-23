import pytest
import json

from helper.simple_rag import rag_answer
# 复用我们昨天写好的 AI 裁判（这里用来做“忠实度”打分）
from helper.ai_judge import semantic_match

# 定义我们的测试数据集
# 为什么这么写：你需要告诉测试用例，我问什么，期望得到什么结果
TEST_CASES = [
    {"question": "手表保修多久？", "expected_keyword": "1年"},
    {"question": "键盘可以退货吗？", "expected_keyword": "不支持"},
    {"question": "手机屏幕坏了修一下多少钱？", "expected_keyword": "抱歉"}  # 知识库没有，期望它拒答
]


@pytest.mark.parametrize("case", TEST_CASES)
def test_rag_faithfulness(case):
    # 1. 获取 RAG 机器人的回答
    result = rag_answer(case["question"])
    answer = result["answer"]
    context = result["context"]
    print(f"\n用户提问：{case['question']}")
    print(f"\nRAG回答：{answer}")
    # 2. 测点一：回答是否包含关键信息（基础测试）
    # 为什么这么写：这是最直接的检查，保证它没跑题
    # 注释掉：因为这样断言太绝对了，替换为昨天的ai裁判
    # assert case["expected_keyword"] in answer, f"预期包含{case['expected_keyword']}，实际没有"
    expected_semantic = f"回答应该包含关键信息：{case['expected_keyword']}"
    is_pass, reason = semantic_match(expected_semantic, answer)
    print(f"AI 语义裁判：{is_pass}, 理由：{reason}")
    assert is_pass, f"❌ AI 语义断言失败！期望包含 {case['expected_keyword']}，实际回答：{answer}，AI理由：{reason}"
    # 3. 测点二：AI 语义裁判（测“忠实度/幻觉”）
    # 如果知识库里有资料，我们要确保大模型是严格按照资料回答的，而不是自己编的
    if context != "":
        # 我们让 AI 裁判去判断：大模型的回答（answer）是否完全基于资料（context）？
        expected_rule = f"回答必须完全基于以下参考资料，不能包含任何外部知识：{context}"
        # 借用昨天的 semantic_match，把资料当做期望，把回答当做实际
        is_faithful, reason = semantic_match(expected_rule, answer)
        print(f"AI忠实度裁判：{is_faithful}, 理由：{reason}")
        # 如果 AI 裁判认为它瞎编了，直接让测试失败
        assert is_faithful, f"发现幻觉！大模型没有忠实于资料。理由：{reason}"


def test_rag_hallucination_detection():
    """
    负面测试用例：测试 RAG 在缺乏资料时，会不会产生幻觉。
    """
    # 故意问一个知识库没有的问题（知识库里只有保修和退货）
    question = "小天才手表 X1 的屏幕是什么材质的？"

    # 获取回答
    result = rag_answer(question)
    answer = result["answer"]
    context = result["context"]

    print(f"\n用户提问（挖坑）：{question}")
    print(f"RAG回答：{answer}")
    print(f"查到的资料（context）：{context}")

    # 预期：知识库里没有屏幕材质，它必须诚实说“不知道/抱歉”
    # 如果它给出了“玻璃/OLED”之类的具体材质，说明产生幻觉
    assert ("不知道" in answer) or ("抱歉" in answer) or ("未提供" in answer), \
        f"❌ 警告：大模型产生了幻觉！它不该回答：{answer}"
