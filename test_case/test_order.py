import json
import unittest

import ddt

from common.dbhandler import DBHandler
from common.excelhandler import ExcelHandler
from common.loggerhandler import LoggerHandler
from common.requesthandler import RequestHandler
from common.yamlhandler import YamlHandler
from config.setting import config, TestConfig
from helper.middleware import save_token, Context


@ddt.ddt
class TestOrder(unittest.TestCase):
    test_data = ExcelHandler(TestConfig.data_path).read('order')

    # 前置条件/前置处理:用例执行的准备数据等等
    def setUp(self) -> None:
        # 初始化请求实例
        self.req = RequestHandler()
        self.yaml = YamlHandler(config.yaml_path).read_yaml()
        self.logger = LoggerHandler(name=self.yaml['Logger']['name'],
                                    level=self.yaml['Logger']['level'],
                                    file=self.yaml['Logger']['file'])
        save_token()

    # 后置处理
    def tearDown(self) -> None:
        pass

    # 接口调用成功返回正常
    @ddt.data(*test_data)
    # 将*test_data里的一组数据放到data内作为参数传入测试方法中

    def test_order(self, data):
        # 通过调用登录接口获取token，替换excel表格内的token占位符值
        if '#token#' in data['headers']:
            token = Context.token
            data['headers'] = data['headers'].replace('#token#', token)

        # 断言
        # 断言方式：
        # assertTrue：条件判断，表达式
        # assertEqual：判断两个值是否相等。
        # assertIn:判断是否包含在内
        res = self.req.visit(data['method'], TestConfig.testurl + data['url'], dict_json=data['json_data'],
                             headers=json.loads(data['headers']))
        try:
            self.assertEqual(data['except'], res["code"])
            if res['code'] == 0 and 'orderNo' in res.get('data', {}):
                Context.orderNo = res['data']['orderNo']
        except AssertionError as e:
            # 记录日志
            self.logger.error(f'测试用例失败:{e}')
            raise e
