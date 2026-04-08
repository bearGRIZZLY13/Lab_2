import socket
import sys

# простой клиент для бронирования
class BookingClient:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.sock = None
        self.connected = False

    def connect(self):
        try:
            self.sock = socket.socket()
            self.sock.connect((self.host, self.port))
            self.connected = True
            print(f"Подключено к {self.host}:{self.port}")
            return True
        except:
            print("Сервер не доступен, запусти сервер сначала")
            return False

    def send(self, cmd):
        if not self.connected:
            print("Нет соединения")
            return None
        try:
            self.sock.send(cmd.encode())
            resp = self.sock.recv(4096).decode()
            return resp
        except:
            print("Связь с сервером потеряна")
            self.connected = False
            return None

    def close(self):
        if self.connected:
            try:
                self.send("EXIT")
                self.sock.close()
            except:
                pass
            self.connected = False
            print("Отключились")

    def menu(self):
        print("\n" + "="*40)
        print("БРОНИРОВАНИЕ МЕСТ")
        print("="*40)
        print("1. Список мест")
        print("2. Забронировать")
        print("3. Освободить")
        print("4. Выход")
        print("-"*40)

    def list(self):
        resp = self.send("LIST")
        if resp and resp.startswith("LIST"):
            data = resp[5:]  # убираем "LIST "
            seats = data.split(',')
            print("\nСВОБОДНЫЕ/ЗАНЯТЫЕ МЕСТА:")
            print("-"*30)
            for s in seats:
                parts = s.split(':')
                if len(parts) == 2:
                    num, status = parts
                    if status == "свободно":
                        print(f"Место {num:>2}: свободно")
                    else:
                        print(f"Место {num:>2}: ЗАНЯТО")
            print("-"*30)
        else:
            print("Не могу получить список")

    def book(self):
        try:
            n = input("Номер места для брони: ")
            resp = self.send(f"BOOK {n}")
            if resp:
                print(resp)
        except:
            print("Введи число")

    def free(self):
        try:
            n = input("Номер места для освобождения: ")
            resp = self.send(f"FREE {n}")
            if resp:
                print(resp)
        except:
            print("Введи число")

    def run(self):
        if not self.connect():
            return
        try:
            while self.connected:
                self.menu()
                c = input("Выбор (1-4): ")
                if c == '1':
                    self.list()
                elif c == '2':
                    self.book()
                elif c == '3':
                    self.free()
                elif c == '4':
                    print("Выход")
                    break
                else:
                    print("Не понял, выбери 1-4")
                input("\nEnter...")
        except KeyboardInterrupt:
            print("\nПрервано")
        finally:
            self.close()


if __name__ == "__main__":
    host = 'localhost'
    port = 8888
    if len(sys.argv) > 1:
        host = sys.argv[1]
    if len(sys.argv) > 2:
        try:
            port = int(sys.argv[2])
        except:
            print("python client.py [хост] [порт]")
            sys.exit(1)
    cl = BookingClient(host, port)
    cl.run()