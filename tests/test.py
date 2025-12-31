a = 1  # global


def test():
    def inner():
        def inner1():
            nonlocal b
            print(b)
            nonlocal c
            print(c)

        c = 3  # nonlocal
        inner1()

    b = 2  # nonlocal
    inner()


def test1():
    def inner():
        def inner1():
            nonlocal b
            print(b)


test()
test1()
