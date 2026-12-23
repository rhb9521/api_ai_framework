import pymysql
from pymysql.cursors import DictCursor


class DBHandler:

    def __init__(self, host, port, user, password, database, **kw):
        # 连接数据库
        self.conn = pymysql.connect(host=host,
                                    port=port,
                                    user=user,
                                    password=password,
                                    database=database,
                                    cursorclass=DictCursor,
                                    **kw)
        # 创建游标
        self.cursor = self.conn.cursor()

    def query(self, sql, arg=None, one=True):
        # 查询语句
        self.cursor.execute(sql, arg)
        # 获取结果，默认返回一条
        if one:
            return self.cursor.fetchone()
        else:
            return self.cursor.fetchall()

    def close(self):
        # 关闭连接
        self.cursor.close()
        self.conn.close()


if __name__ == '__main__':
    dbhandler = DBHandler(host='192.168.1.2',
                          port=3306,
                          user='root',
                          password='root123',
                          database='order_refund')
    data = dbhandler.query('SELECT * from sys_user LIMIT 1')
    print(data)

