import logging
import json

logging.basicConfig(
    level=logging.WARN,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler()
    ]
)

print("\n"*50)

class M99():
    def __init__(self, limit=500) -> None:
        self.memory = [0 for _ in range(100)]
        self.r = 0
        self.a = 0
        self.b = 0
        self.pointer = 0
        self.limit = limit  # security limit of commands, 500 by default

    def run(self, start=0):
        i = 0
        self.pointer = start - 1
        self.running = True

        while i < self.limit and self.running:
            self.pointer += 1
            self.execute(self.get_memory(self.pointer))
            i += 1

        if self.running:
            raise RuntimeError(f"A maximum of {self.limit} commands was reached")

    def set_memory(self, n: int, data: int):
        """
            Sets one of the 100 [0; 99] memory cells
            99th one is meant for communicating
        """

        # logging.info(f"Executing set_memory({n} to {data})")
        if not isinstance(n, int):
            raise ValueError(f"set_memory: {n} is not an integer")
        if not isinstance(data, int):
            raise ValueError(f"set_memory: data {data} at {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"set_memory: data {data} at {n} is not a number between 0 and 99")

        self.memory[n] = data

        if n == 99:
            print(f"Output >>> {self.memory[99]}")

    def get_memory(self, n: int):
        """Gets a memory cell value"""

        # logging.info(f"Executing get_memory({n})")
        if not 0 <= n <= 99:
            raise ValueError(f"get_memory: {n} is not a number between 0 and 99")

        if n == 99:
            data = int(input("Enter an integer >>> "))
            self.memory[99] = data
            return data

        return self.memory[n]

    def sto(self, n: int):
        """Stores R into the memory cell"""

        logging.info(f"Executing sto({n}) : {self.r}")
        if not isinstance(n, int):
            raise ValueError(f"sto: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"sto: {n} is not a number between 0 and 99")

        self.set_memory(n, self.r)

    def lda(self, n: int):
        """Copies the memory cell to A"""

        logging.info(f"Executing lda({n})")
        if not isinstance(n, int):
            raise ValueError(f"lda: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"lda: {n} is not a number between 0 and 99")

        self.a = self.get_memory(n)

    def ldb(self, n):
        """Copies the memory cell to A"""

        logging.info(f"Executing ldb({n})")
        if not isinstance(n, int):
            raise ValueError(f"ldb: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"ldb: {n} is not a number between 0 and 99")

        self.b = self.get_memory(n)

    def mov(self, x: int, y: int):
        """Sets the value one of the three registers (x) to the value of another one (y) (0 = R / 1 = A / 2 = B)"""

        if not isinstance(x, int):
            raise ValueError(f"mov: {x} is not an integer")
        if not isinstance(y, int):
            raise ValueError(f"mov: {y} is not an integer")
        if not 0 <= x <= 2:
            raise ValueError(f"mov: {x} is not a number between 0 and 2")
        if not 0 <= y <= 2:
            raise ValueError(f"mov: {y} is not a number between 0 and 2")
        if x == y:
            raise ValueError(f"mov: moving from {x} to {y} doesn't change anything")

        if y == 0:
            t = self.r
        elif y == 1:
            t = self.a
        else:
            t = self.b

        if x == 0:
            self.r = t
        elif x == 1:
            self.a = t
        else:
            self.b = t

    def add(self):
        """Sets R to A + B"""
        logging.info(f"Executing add() : {self.a} + {self.b} = {self.a + self.b}")
        self.r = self.a + self.b

    def sub(self):
        """Sets R to A - B"""
        logging.info(f"Executing sub() : {self.a} - {self.b} = {self.a - self.b}")
        self.r = self.a - self.b

    def jmp(self, n: int):
        """Moves the pointer to the cell"""

        logging.info(f"Executing jmp({n})")
        if not isinstance(n, int):
            raise ValueError(f"jmp: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"jmp: {n} is not a number between 0 and 99")

        if n == 99:
            self.running = False
            return

        self.pointer = n - 1

    def jpp(self, n: int):
        """If R > 0, moves the pointer to N"""

        logging.info(f"Executing jpp({n}) : R = {self.r}")
        if not isinstance(n, int):
            raise ValueError(f"jpp: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"jpp: {n} is not a number between 0 and 99")

        if self.r > 0:
            self.pointer = n - 1

    def jeq(self, n: int):
        """If R == memory[N], skips the next command (usually used as 7xx 5yy 5zz, yy for false and zz for true)"""

        if not isinstance(n, int):
            raise ValueError(f"jpp: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"jpp: {n} is not a number between 0 and 99")

        m = self.get_memory(n)
        logging.info(f"Executing jeq({n}) : R {self.r} == memory[N] {m} => {self.r == m}")

        if self.r == m:
            self.pointer += 1

    def jne(self, n: int):
        """If R != memory[N], skips the next command (usually used as 8xx 5yy 5zz, yy for false and zz for true)"""

        if not isinstance(n, int):
            raise ValueError(f"jpp: {n} is not an integer")
        if not 0 <= n <= 99:
            raise ValueError(f"jpp: {n} is not a number between 0 and 99")

        m = self.get_memory(n)
        logging.info(f"Executing jne({n}) : R {self.r} != memory[N] {m} => {self.r != m}")

        if self.r != m:
            self.pointer += 1

    def execute(self, n: int):
        if not isinstance(n, int):
            raise ValueError(f"execute: {n} is not an integer")
        string = str(n).zfill(3)
        arguments = int(string[1:])
        match int(string[0]):
            case 0:
                self.sto(arguments)
            case 1:
                self.lda(arguments)
            case 2:
                self.ldb(arguments)
            case 3:
                self.mov(int(string[1:][0]), int(string[1:][1]))
            case 4:
                if arguments == 0:
                    self.add()
                elif arguments == 1:
                    self.sub()
                else:
                    raise ValueError(f"execute: {n} operation doesn't exist")
            case 5:
                self.jmp(arguments)
            case 6:
                self.jpp(arguments)
            case 7:
                self.jeq(arguments)
            case 8:
                self.jne(arguments)
            case _:
                raise ValueError(f"execute: cannot execute {n}")

    def load(self, path: str):
        with open(f"programs/{path}.json") as f:
            file = json.load(f)

        if not isinstance(file, list) or not len(file) == 100:
            raise AssertionError(f"The file programs/{path}.json does not contain a 100 cells list")

        self.memory = file

assembrih = M99()
assembrih.load("example")
assembrih.run(20)
