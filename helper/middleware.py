from jsonpath import jsonpath

from common.dbhandler import DBHandler
from common.requesthandler import RequestHandler
from common.yamlhandler import YamlHandler
from config.setting import config


def login():
    # req = RequestHandler()
    # yaml = YamlHandler(config.yaml_path).read_yaml()
    # db = DBHandler(host=yaml['Sql']['host'],
    #                port=yaml['Sql']['port'],
    #                user=yaml['Sql']['user'],
    #                password=yaml['Sql']['password'],
    #                database=yaml['Sql']['database'])
    # user = db.query('SELECT * from sys_user LIMIT 1')
    # user_data = {"username": user['username'], "password": '123456'}
    # res = req.visit('post', config.testurl + '/api/auth/login', dict_json=user_data)
    # return res
    pass

class Context:
    token = ''
    orderNo = ''


def save_token():
    # data = login()
    # token = jsonpath(data, '$..accessToken')[0]
    # token_type = jsonpath(data, '$..tokenType')[0]
    # token = " ".join([token_type, token])
    token = "Bearer eyJhbGciOiJIUzM4NCJ9" \
            ".eyJqdGkiOiIzYWUxZjVlZDk5YzA0MGMyYmQyNmVlZjYxZTI5MWFhNyIsInN1YiI6IjIxMjg1MzA4NTE1ODA1NTExNjkiLCJpc3MiOiJvcmRlci1yZWZ1bmQtc3lzdGVtIiwidXNlcm5hbWUiOiJjdXN0b21lciIsInJvbGUiOiJDVVNUT01FUiIsInR5cGUiOiJhY2Nlc3MiLCJpYXQiOjE3OTYzNzc1NzgsImV4cCI6MTc5NjM4NDc3OH0.hjpTifmbDOQETbXFTxbl0CKWh7P4R8eruwjSdh5WvygMj4YGikfuYsANRvQVtqTb "
    Context.token = token
    return {'token': token}


if __name__ == '__main__':
    data = save_token()
    print(data)
    context = Context()
    print(context.token)

