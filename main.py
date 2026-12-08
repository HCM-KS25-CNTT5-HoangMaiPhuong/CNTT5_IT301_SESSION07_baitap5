"""Chương trình menu dòng lệnh sao kê MB Bank. Chạy: python main.py"""
import sys
from sao_ke import make_txs, money, add_tx, latest_first, capacity_steps, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MB BANK - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê gần nhất")
    print("2. Ghi giao dịch")
    print("3. Quan sát dung lượng list")
    print("4. Đo bản cũ và bản mới")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    # Đảm bảo hiển thị tiếng Việt có dấu ổn định trên terminal
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # Khởi tạo lịch sử giao dịch từ dữ liệu mẫu
    txs = make_txs()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break

        if choice == "1":
            # Chức năng 1: Xem k giao dịch gần nhất (mới nhất trước)
            raw_k = input("Số giao dịch: ").strip()
            try:
                k_value = int(raw_k)
                if k_value <= 0:
                    raise ValueError
            except ValueError:
                print("Lỗi: Số giao dịch phải là số nguyên dương")
            else:
                for tx_code, content, amount in latest_first(txs, k_value):
                    print(f"{tx_code} | {content} | {money(amount)}")

        elif choice == "2":
            # Chức năng 2: Ghi giao dịch mới vào cuối lịch sử
            content = input("Nội dung: ")
            amount_text = input("Số tiền (âm là tiền ra): ")
            try:
                new_tx = add_tx(txs, content, amount_text)
                print(f"Đã ghi {new_tx[0]}: {money(new_tx[2])}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            # Chức năng 3: Quan sát các mốc tăng dung lượng bộ nhớ của list
            raw_n = input("Số phần tử (1-100): ").strip()
            try:
                n_value = int(raw_n)
                if not (1 <= n_value <= 100):
                    raise ValueError
            except ValueError:
                print("Lỗi: Số phần tử phải là số nguyên từ 1 đến 100")
            else:
                print("số phần tử | getsizeof (byte)")
                for item_count, size_bytes in capacity_steps(n_value):
                    print(f"{item_count} | {size_bytes}")

        elif choice == "4":
            # Chức năng 4: Đo và so sánh hiệu năng bản cũ insert(0) với bản mới đọc từ cuối
            print("n | insert(0) (ms) | đọc từ cuối (ms)")
            for size, slow_ms, fast_ms in benchmark(SIZES):
                print(f"{size} | {slow_ms:.1f} | {fast_ms:.2f}")

        elif choice == "5":
            # Chức năng 5: Thoát chương trình
            print("Cảm ơn quý khách đã sử dụng MB Bank!")
            break

        else:
            # Bẫy 5: Người dùng nhập lựa chọn menu không nằm trong 1..5
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
