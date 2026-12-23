import yaml


class YamlHandler:

    def __init__(self, file, encoding='utf8'):
        self.file = file
        self.encoding = encoding

    def read_yaml(self):
        with open(file=self.file, encoding=self.encoding) as f:
            return yaml.load(f.read(), Loader=yaml.FullLoader)

    def write_yaml(self):
        with open(file=self.file, mode='w', encoding=self.encoding) as f:
            data = self.read_yaml()
            yaml.dump(data, f, allow_unicode=True)


if __name__ == '__main__':
    yamlhandler = YamlHandler('/Users/bianjing/PycharmProjects/api_ui_framework/config/config.yaml')
    print(yamlhandler.read_yaml())

