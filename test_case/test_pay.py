import json
import unittest

import ddt

from common.dbhandler import DBHandler
from common.excelhandler import ExcelHandler
from common.loggerhandler import LoggerHandler
from common.requesthandler import RequestHandler
from common.yamlhandler import YamlHandler
from config.setting import config, TestConfig
from helper.middleware import Context


@ddt.ddt
class TestPay(unittest.TestCase):
    test_data = ExcelHandler(TestConfig.data_path).read('pay')

    # 前置条件/前置处理:用例执行的准备数据等等
    def setUp(self) -> None:
        # 初始化请求实例
        self.req = RequestHandler()
        self.yaml = YamlHandler(config.yaml_path).read_yaml()
        self.logger = LoggerHandler(name=self.yaml['Logger']['name'],
                                    level=self.yaml['Logger']['level'],
                                    file=self.yaml['Logger']['file'])

    # 后置处理
    def tearDown(self) -> None:
        pass

    # 接口调用成功返回正常
    @ddt.data(*test_data)
    # 将*test_data里的一组数据放到data内作为参数传入测试方法中

    def test_pay(self, data):
        # 获取token组装headers 传至接口请求头
        headers = {'Authorization': Context.token}
        if '{orderNo}' in data['url']:
            data['url'] = data['url'].replace('{orderNo}', Context.orderNo)

            res = self.req.visit(data['method'], TestConfig.testurl + data['url'], headers=headers)
            try:
                # 断言
                # 断言方式：
                # assertTrue：条件判断，表达式
                # assertEqual：判断两个值是否相等。
                # assertIn:判断是否包含在内
                self.assertEqual(data['except'], res["code"])
            except AssertionError as e:
                # 记录日志
                self.logger.error(f'测试用例失败:{e}')
                raise e
