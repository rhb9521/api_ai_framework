# 引入 FastAPI 框架和它的 HTTP 异常类
from fastapi import FastAPI, HTTPException
# 引入请求/响应模型，用于自动解析和校验
from ai_service.schemas import GenerateRequest, GenerateResponse
# 引入核心业务函数（真正调大模型生成用例）
from ai_service.service import generate_cases

# 创建 Web 应用对象；title/version 会显示在自动生成的接口文档页
app = FastAPI(title="AI 测试用例生成服务", version="1.0")


# @app.post(...) 是路由装饰器：把下面这个函数注册为“POST /generate_cases”的处理函数
# response_model=GenerateResponse：FastAPI 会用 GenerateResponse 校验返回结构
@app.post("/generate_cases", response_model=GenerateResponse)
def api_generate_cases(req: GenerateRequest):
    """
    POST /generate_cases 接口。
    为什么需要它：对外提供 HTTP 能力，让任何客户端都能调用 AI 生成用例。
    """
    # req 是 FastAPI 自动把客户端传来的 JSON 解析成的 GenerateRequest 对象
    # 缺字段、类型错会自动返回 422，不用手写校验
    try:
        # 调用业务函数，把接口描述和数量传进去，拿到用例列表
        cases = generate_cases(req.interface_desc, req.count)
        # 按 GenerateResponse 要求包装成 {"cases": [...]} 返回
        return {"cases": cases}
    except Exception as e:
        # 内部异常（大模型超时、返回格式不对等）转成标准 HTTP 500 错误响应
        # detail 把错误信息带给调用方，便于排查
        raise HTTPException(status_code=500, detail=str(e))
