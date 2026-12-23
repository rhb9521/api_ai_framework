import os


class Config:
    # 项目根目录
    root_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(root_path)

    # 测试数据路径
    data_path = os.path.join(root_path, 'Testdata/cases.xlsx')

    case_path = os.path.join(root_path, 'test_case')
    print(case_path)
    # 测试报告
    report_path = os.path.join(root_path, 'report')
    if not os.path.exists(report_path):
        os.mkdir(report_path)
    reportfile_path = os.path.join(report_path, 'test_report.txt')

    # yaml配置文件地址
    yaml_path = os.path.join(root_path, 'config/config.yaml')


class TestConfig(Config):
    testurl = 'https://any-whale-strategy-lexmark.trycloudflare.com'


config = TestConfig()
