VERSION = '1.0.0'


def render(value):
    return f'tool {value}'


def main(argv):
    if argv and argv[0] == '--version':
        print(render(VERSION))
        return 0
    return 2
