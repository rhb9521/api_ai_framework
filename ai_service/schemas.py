# 该文件为数据契约层，定义接口请求格式、返回格式
from pydantic import BaseModel
from typing import List


class GenerateRequest(BaseModel):
    """
    请求体模型。
    为什么需要它：定义请求 JSON 必须有哪些字段、什么类型。
    客户端传错时 Pydantic 会报错，不用手写 if 校验。
    """
    interface_desc: str
    count: int = 5


class TestCaseItem(BaseModel):
    """
    单条测试用例的结构。
    为什么需要它：保证每条用例都有 title/request_body/expected。
    """
    title: str
    request_body: dict
    expected: str


class GenerateResponse(BaseModel):
    """
    响应体模型。
    为什么需要它：统一返回格式，方便调用方解析。
    """
    cases: List[TestCaseItem]
