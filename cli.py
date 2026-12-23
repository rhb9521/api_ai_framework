import argparse
import json

from ai_service.service import generate_cases


def main():
    # 创建参数解析器
    parser = argparse.ArgumentParser(prog="ai_test_tool", description="使用CLI进行AI测试用例生成")
    # 创建子命令容器
    # dest="common"表示解析后把子命令存进arg.command内
    subparsers = parser.add_subparsers(dest="command")
    # 创建子命令解析器
    # 返回的对象用于给generate子命令单独添加参数
    gen_parser = subparsers.add_parser("generate", help="根据接口描述生成用例")
    # 给子命令解析器添加参数
    # required=True：表示不传"--desc"这个参数时，argparse自动报错并提示用法
    gen_parser.add_argument("--desc", required=True, help="接口描述")
    # 给子命令解析器添加参数
    # type=int：表示命令行传入"3"时会自动转为整数3，default=3：表示不传参数时，默认生成3条
    gen_parser.add_argument("--count", type=int, default=3, help="用例生成数量")
    # 真正解析命令行参数，得到 args 对象。
    # 解析后：args.command 是子命令名；args.desc 是接口描述；args.count 已是整数。
    args = parser.parse_args()
    if args.command == 'generate':
        # 不调用fastapi，直接调用用例生成方法，适合本地快速使用
        cases = generate_cases(args.desc, args.count)
        # 格式化输出 JSON：ensure_ascii=False 保留中文，indent=2 缩进易读。
        print(json.dumps({"cases": cases}, ensure_ascii=False, indent=2))
    else:
        # 不传子命令时打印帮助内容
        parser.print_help()


if __name__ == '__main__':
    main()
