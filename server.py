import socket
import threading
import sys
import signal


# Сервер для бронирования мест
class BookingServer:
    def __init__(self, host='localhost', port=8888):
        self.host = host
        self.port = port
        self.seats = [True] * 10  # 10 мест, True - свободно
        self.clients = []
        self.running = True
        self.sock = None

    def start(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((self.host, self.port))
        self.sock.listen(5)
        self.sock.settimeout(1.0)  # <--- ТАЙМАУТ
        print(f"Сервер запущен на {self.host}:{self.port}")
        print("Всего мест: 10")

        # обработка Ctrl+C
        signal.signal(signal.SIGINT, self.stop)

        while self.running:
            try:
                client, addr = self.sock.accept()
                print(f"Подключился {addr}")
                t = threading.Thread(target=self.handle, args=(client, addr))
                t.daemon = True
                t.start()
            except socket.timeout:
                continue  # просто проверяем флаг running
            except:
                if self.running:
                    print("Ошибка подключения")

    def handle(self, client, addr):
        self.clients.append(client)
        try:
            while self.running:
                data = client.recv(1024).decode().strip()
                if not data:
                    break
                print(f"От {addr}: {data}")
                # обрабатываем команду
                if data == "LIST":
                    ans = self.list_seats()
                elif data.startswith("BOOK"):
                    parts = data.split()
                    if len(parts) == 2 and parts[1].isdigit():
                        ans = self.book(int(parts[1]))
                    else:
                        ans = "ERROR формат: BOOK <номер>"
                elif data.startswith("FREE"):
                    parts = data.split()
                    if len(parts) == 2 and parts[1].isdigit():
                        ans = self.free(int(parts[1]))
                    else:
                        ans = "ERROR формат: FREE <номер>"
                elif data == "EXIT":
                    ans = "OK до свидания"
                    client.send(ans.encode())
                    break
                else:
                    ans = "ERROR неизвестная команда"
                client.send(ans.encode())
        except:
            print(f"Клиент {addr} отвалился")
        finally:
            if client in self.clients:
                self.clients.remove(client)
            client.close()
            print(f"{addr} отключен")

    def list_seats(self):
        res = []
        for i in range(10):
            if self.seats[i]:
                res.append(f"{i + 1}:свободно")
            else:
                res.append(f"{i + 1}:забронировано")
        return "LIST " + ",".join(res)

    def book(self, num):
        if num < 1 or num > 10:
            return f"ERROR места {num} нет (1-10)"
        if self.seats[num - 1]:
            self.seats[num - 1] = False
            return f"OK место {num} забронировано"
        else:
            return f"ERROR место {num} уже занято"

    def free(self, num):
        if num < 1 or num > 10:
            return f"ERROR места {num} нет"
        if not self.seats[num - 1]:
            self.seats[num - 1] = True
            return f"OK место {num} освобождено"
        else:
            return f"ERROR место {num} и так свободно"

    def stop(self, sig, frame):
        print("\nОстанавливаю сервер...")
        self.running = False
        for c in self.clients:
            try:
                c.close()
            except:
                pass
        if self.sock:
            self.sock.close()
        print("Сервер остановлен")
        sys.exit(0)


if __name__ == "__main__":
    port = 8888
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except:
            print("порт должен быть числом")
            sys.exit(1)
    srv = BookingServer(port=port)
    srv.start()