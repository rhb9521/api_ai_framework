import requests
import json


class RequestHandler:
    def __init__(self):
        # 初始化session,每次调用打开一个新的会话窗口，这样也可以不用传输cookice
        self.session = requests.Session()

    def visit(self, method, url, params=None, data=None, dict_json=None, **kwargs):
        """
        请求一个接口，需要传入，请求方式method：get/post/put等等、请求地址：url，请求参数：params，form表单类型，json类型
        :param method: 请求方式
        :param url:请求路径
        :param params:请求参数 query string
        :param data:请求参数form表单类型
        :param json:请求参数json类型
        """
        # if method.lower() == 'get':
        #     res = self.session.get(url, params=params, **kwargs)
        # elif method.lower() == 'post':
        #     res = self.session.post(url, params=params, data=data, json=json, **kwargs)
        # else:
        # 因只定义了get和post两种请求方式，其他的请求方式没定义，所以导致传入其他的请求方式会报错，故增加了一个抛出异常
        # raise ValueError(f"该请求方式未支持{method}")
        # 但是session里有一个request方法可以处理传入的任何请求方法，就不用单独针对于每一个请求方式去进行判断
        json_data = None
        if dict_json is not None and dict_json != "":
            if isinstance(dict_json, str):
                json_data = json.loads(dict_json)
            else:
                json_data = dict_json
        res = self.session.request(method=method, url=url, params=params, data=data, json=json_data,
                                   **kwargs)
        try:
            return res.json()
        except ValueError:
            print("返回无json")
