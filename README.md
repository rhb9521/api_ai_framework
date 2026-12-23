# AI 增强版接口自动化测试框架

##项目定位
基于pytest+FASTAPI+大模型API的AI测试提效项目，覆盖：
-AI生成边界值测试数据
-AI语义断言（断言裁判）——LLM-as-Judge
-AI失败日志诊断
-RAG系统测试：忠诚度/拒答/幻觉
-Prompt 注入安全测试
-Agent 工具调用轨迹测试
-FASTAPI 封装AI 用例生成服务
-CLI 命令行入口
-GitHub Actions CI
##目录结构
api_ui_framework/
├── ai_service/                 # FastAPI 服务
│   ├── __init__.py
│   ├── schemas.py
│   ├── service.py
│   └── app.py
├── helper/                     # AI 能力工具
│   ├── ai_client.py
│   ├── ai_judge.py
│   ├── ai_data_generator.py
│   ├── secure_ai.py
│   ├── simple_rag.py
│   └── simple_agent.py
├── test_case/                  # pytest 测试
│   ├── __init__.py
│   ├── conftest.py             # collect_ignore 等
│   ├── test_order_pytest.py
│   ├── test_rag.py
│   ├── test_ai_security.py
│   ├── test_agent_trace.py
│   └── test_ai_service.py
├── cli.py                      # 命令行入口
├── call_ai_service.py          # HTTP 调用示例
├── pytest.ini                  # pytest 配置
├── requirements.txt            # 依赖清单
├── README.md                   # 【今天新建】项目说明
├── learning_log.md             # 学习日志
├── .github/workflows/test.yaml # CI
└── Jenkinsfile（可选）
##安装依赖
pip install -r requirements.txt