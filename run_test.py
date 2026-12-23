import os
import unittest

# 1、初始化加载器
import time

from config.setting import config
from libs.HTMLTestRunnerNew import HTMLTestRunner


# 1、初始化加载器
testloader = unittest.TestLoader()


suite = testloader.discover(config.case_path)

# 测试报告所属文件路径
ts = str(int(time.time()))
file_name = 'test_result_{}.html'.format(ts)
file_path = os.path.join(config.report_path, file_name)
# 执行用例时，打开测试报告且向内写入测试结果
# 使用html生成测试报告。使用htmltestrunner不是unnittest自带的，需要自己安装(无需使用pip，导入HTMLTestRunnernew相关文件放在当前项目文件夹内/模块公共库lib内)
# html一定要用二进制打开，故写为'wb'
with open(file_path, "wb") as f:
    runner = HTMLTestRunner(f)
    # 运行测试用例
    runner.run(suite)
