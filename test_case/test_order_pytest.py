import json
import os

import pytest

from common.excelhandler import ExcelHandler
from common.loggerhandler import LoggerHandler
from common.requesthandler import RequestHandler
from common.yamlhandler import YamlHandler
from config.setting import config, TestConfig
from helper.ai_judge import semantic_match
from helper.middleware import save_token, Context

# 重构说明：
# 原类属性 test_data 保留为模块级常量。
# parametrize 在用例收集阶段就需要数据，因此不能用 fixture（fixture 执行阶段才可用）。
# test_data = ExcelHandler(TestConfig.data_path).read("order")


@pytest.fixture(scope="session")
def yaml_config():
    """重构说明：原 setUp 中的 YamlHandler 初始化提取为 session 级 fixture，整个会话只读取一次。"""
    return YamlHandler(config.yaml_path).read_yaml()


@pytest.fixture(scope="session")
def logger(yaml_config):
    """重构说明：原 setUp 中的日志实例提取为 fixture，依赖 yaml_config，整个会话复用。"""
    return LoggerHandler(
        name=yaml_config["Logger"]["name"],
        level=yaml_config["Logger"]["level"],
        file=yaml_config["Logger"]["file"],
    )


@pytest.fixture()
def req():
    """重构说明：原 setUp 中的 RequestHandler 初始化提取为函数级 fixture，每个用例拿到独立实例。"""
    return RequestHandler()


@pytest.fixture(scope="session")
def login_token():
    """
    重构说明：原 setUp 中每个用例都调用 save_token()，这里提取为 fixture。
    默认用 session 作用域只登录一次；若存在“Token 失效/过期”类用例，
    可改为 function 作用域，或在那些用例内部单独登录。
    """
    save_token()
    return Context.token


# 读取ai生成的测试数据
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
file_path = os.path.join(BASE_DIR, "Testdata", "ai_case.json")
with open(file_path, 'r', encoding='utf_8') as f:
    test_data = json.load(f)


@pytest.fixture(scope="session", autouse=True)
def prepare_token():
    """在整个测试会话开始时，先登录并保存 token"""
    print("\n--- 正在执行全局登录 ---")
    save_token()


@pytest.mark.parametrize("data", test_data)
def test_order_with_ai_data(req, data):
    # 把data传给接口去发送请求
    print(f"正在测试 AI 生成的数据: {data}")
    """
    重构说明：
    1. 去掉 unittest.TestCase 与无用的 self，改为 pytest 原生测试函数；
    2. @ddt.data(*test_data) 改为 @pytest.mark.parametrize；
    3. 前置条件通过 fixture 注入，不再依赖 setUp。
    """
    # 直接拿 case 作为请求体发送 (假设你的 req.visit 支持直接传 dict)
    # 注意：这里你需要确认你的 req.visit 方法怎么调用的，如果原代码是 dict_json=data["json_data"]
    # 那么这里就直接传 dict_json=case
    headers = {"Authorization": Context.token}
    res = req.visit(
        'post',
        TestConfig.testurl + '/api/orders',
        dict_json=data,
        headers=headers
    )

    # 断言：看看接口有没有拦住这些异常数据
    # 因为 quantity 是 -1，预期接口应该返回错误码，比如 400 或 40000
    print(f"接口返回结果: {res}")
    # 假设你知道每条数据的预期报错信息
    expected_msg = data.get("expected_msg", "未登录或登录已过期")
    actual_msg = res.get("message", "")
    # 1. 传统的硬断言（防止返回 200）
    assert res["code"] != 0, f"接口居然允许了非法数据通过: {data}"
    # 2. 核心：AI 语义断言
    is_pass, reason = semantic_match(expected_msg, actual_msg)
    print(f"⚖️ AI 裁判结果: {is_pass}, 理由: {reason}")

    # 如果 AI 说语义不符，就让用例失败
    assert is_pass, f"❌ AI 语义断言失败！期望: {expected_msg}, 实际: {actual_msg}, AI理由: {reason}"


import json
import pytest
from helper.ai_judge import semantic_match, analyze_failure


# 故意造一个会失败的例子来测试 AI 诊断
def test_ai_failure_analysis():
    mock_error_log = """
    pytest.fail: AssertionError: 期望 code 为 0，实际为 40000
    Response Body: {"code": 40000, "message": "商品名称不能为空", "data": None}
    Request Payload: {"productName": "", "unitPrice": 10, "quantity": 1}
    """

    # 调用 AI 分析
    analysis = analyze_failure(mock_error_log)

    # 打印 AI 的诊断结果
    print("\n" + "=" * 40)
    print("🚑 AI 诊断报告：\n", analysis)
    print("=" * 40)

    assert "productName" in analysis or "商品名称" in analysis
