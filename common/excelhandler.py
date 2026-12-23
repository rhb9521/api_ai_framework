'''
1、打开表单
2、读取标题
3、读取所有的数据
4、指定单元格写入所有数据（使用静态方法，不要使用实例方法）
'''
import openpyxl
from openpyxl.worksheet.worksheet import Worksheet


class ExcelHandler:
    # 传入文件名
    def __init__(self, file):
        self.file = file

    # 打开表单
    def open_sheet(self, sheetname) -> Worksheet:
        wb = openpyxl.load_workbook(self.file)
        sheet = wb[sheetname]
        return sheet

    # 获取表头
    def tital(self, sheetname):
        sheet = self.open_sheet(sheetname)
        headers = []
        for i in sheet[1]:
            headers.append(i.value)
        return headers

    # 获取所有数据
    def read(self, sheetname):
        sheet = self.open_sheet(sheetname)
        rows = list(sheet.rows)[1:]
        data = []
        for row in rows:
            row_data = []
            for cell in row:
                row_data.append(cell.value)
            dict_data = dict(zip(self.tital(sheetname), row_data))
            data.append(dict_data)
        return data

    # 写入新的数据
    @staticmethod
    def set_cell(file, sheetname, row, column, cell):
        wb = openpyxl.load_workbook(file)
        # 打开表单
        sheet = wb[sheetname]
        # 写入单元格新的数据
        sheet.cell(row, column).value = cell
        # 保存文件
        wb.save(file)
        # 关闭文件
        wb.close()


if __name__ == '__main__':
    excel = ExcelHandler('/Users/bianjing/PycharmProjects/api_ui_framework/Testdata/cases.xlsx')
    print(excel.read('Sheet1'))
