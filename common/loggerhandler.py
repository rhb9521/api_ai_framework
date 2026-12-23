import logging


class LoggerHandler(logging.Logger):

    def __init__(self, name=None,
                 level='DEBUG',
                 file=None,
                 format='%(filename)s-%(lineno)d-%(name)s-%(levelname)s-%(message)s'
                 ):
        # logger = logging.getLogger(name)
        super().__init__(name)
        # 设置log级别
        self.setLevel(level)
        fmt = logging.Formatter(format)
        # 设置handler
        if file:
            file_handler = logging.FileHandler(file)
            file_handler.setLevel(level)
            file_handler.setFormatter(fmt)
            self.addHandler(file_handler)
        stream_handler = logging.StreamHandler()
        stream_handler.setLevel(level)
        stream_handler.setFormatter(fmt)
        self.addHandler(stream_handler)



