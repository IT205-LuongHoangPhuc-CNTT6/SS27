from abc import ABC, abstractmethod


class BaseAccount(ABC):
    """Lớp trừu tượng định nghĩa bộ khung cho mọi tài khoản"""
    bank_name = "Vietcombank"

    def __init__(self, account_number, name):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        
        self.account_number = account_number
        self.name = name  
        self.__balance = 0 

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = " ".join(value.split()).upper()

    @property
    def balance(self):
        return self.__balance

    def _update_balance(self, amount):
        self.__balance += amount

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return len(str(account_number)) == 10 and str(account_number).isdigit()

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    """Tài khoản tiết kiệm"""
    def __init__(self, account_number, name, interest_rate):
        super().__init__(account_number, name)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount):
        if amount > 0:
            self._update_balance(amount)

    def withdraw(self, amount):
        if amount > 0:
            penalty = amount * 0.02 
            total_deduction = amount + penalty
            if self.balance >= total_deduction:
                self._update_balance(-total_deduction)
                return amount, penalty
            else:
                raise ValueError("Số dư không đủ để rút và trả phí phạt.")

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._update_balance(interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number, name, credit_limit):
        super().__init__(account_number, name)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount):
        if amount > 0:
            self._update_balance(amount) 

    def withdraw(self, amount):
        if amount > 0:
            if self.balance - amount >= -self.credit_limit:
                self._update_balance(-amount)
            else:
                raise ValueError("Vượt quá hạn mức thấu chi cho phép!")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5000000:
            return amount * 0.01 # Hoàn 1%
        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number, name, interest_rate):
        super().__init__(account_number, name, interest_rate)

    def deposit(self, amount):
        super().deposit(amount)
        cashback = self.cashback_reward(amount)
        if cashback > 0:
            self._update_balance(cashback)
        return cashback


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)

class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)

def process_payment(gateway, account, amount):
    if not hasattr(gateway, 'execute_pay') or not callable(getattr(gateway, 'execute_pay')):
        raise AttributeError("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
    gateway.execute_pay(account, amount)


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh")
        print("6. Thanh toán hóa đơn qua Cổng trung gian")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ")

        try:
            match choice:
                case '1':
                    print("--- CHỌN LOẠI TÀI KHOẢN ---")
                    print("1. Savings Account")
                    print("2. Credit Account")
                    print("3. Hybrid Account")
                    type_choice = input("Chọn loại tài khoản (1-3): ")
                    acc_num = input("Nhập số tài khoản 10 chữ số: ")
                    name = input("Nhập tên chủ tài khoản: ")

                    # Sử dụng match-case cho menu phụ
                    match type_choice:
                        case '1':
                            rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
                            acc = SavingsAccount(acc_num, name, rate)
                        case '2':
                            limit = float(input("Nhập hạn mức tín dụng: "))
                            acc = CreditAccount(acc_num, name, limit)
                        case '3':
                            rate = float(input("Nhập lãi suất năm: "))
                            acc = HybridAccount(acc_num, name, rate)
                        case _:
                            print("Lựa chọn loại tài khoản không hợp lệ!")
                            continue # Quay lại menu chính
                    
                    accounts.append(acc)
                    current_account = acc
                    print(f"\nMở tài khoản thành công!\nChủ tài khoản: {acc.name}")

                case '2':
                    if not current_account:
                        print("\nHệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                        continue
                    
                    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
                    print(f"Loại tài khoản: {current_account.__class__.__name__}")
                    print(f"Ngân hàng: {current_account.bank_name}")
                    print(f"Số tài khoản: {current_account.account_number}")
                    print(f"Chủ tài khoản: {current_account.name}")
                    print(f"Số dư: {current_account.balance:,.0f} VND")
                    
                    if isinstance(current_account, (SavingsAccount, HybridAccount)):
                        print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
                    if isinstance(current_account, CreditAccount):
                        print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")
                        
                    print("\n[MRO của lớp này]:")
                    for cls in current_account.__class__.__mro__:
                        print(f" - {cls.__name__}")

                case '3':
                    if not current_account:
                        print("\nVui lòng tạo tài khoản trước!")
                        continue
                    
                    print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
                    print("1. Nạp tiền\n2. Rút tiền")
                    act = input("Chọn giao dịch (1-2): ")
                    
                    match act:
                        case '1':
                            amount = float(input("Nhập số tiền nạp: "))
                            if isinstance(current_account, HybridAccount):
                                cb = current_account.deposit(amount)
                                print("Nạp tiền thành công!")
                                if cb > 0:
                                    print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cb:,.0f} VND) vào tài khoản!")
                            else:
                                current_account.deposit(amount)
                                print("Nạp tiền thành công!")
                            print(f"Số dư mới: {current_account.balance:,.0f} VND")
                            
                        case '2':
                            amount = float(input("Nhập số tiền cần rút: "))
                            if isinstance(current_account, (SavingsAccount, HybridAccount)):
                                _, penalty = current_account.withdraw(amount)
                                print("\nRút tiền thành công!")
                                print(f"Số tiền rút: {amount:,.0f} VND")
                                print(f"Phí phạt rút trước hạn (2%): {penalty:,.0f} VND")
                            else:
                                current_account.withdraw(amount)
                                print("\nRút tiền thành công! (Sử dụng hạn mức thấu chi nếu dư nợ)")
                                print(f"Số tiền rút: {amount:,.0f} VND")
                                
                            print(f"Số dư hiện tại: {current_account.balance:,.0f} VND")
                        
                        case _:
                            print("Lựa chọn giao dịch không hợp lệ!")

                case '4':
                    if not current_account:
                        print("\nVui lòng tạo tài khoản trước!")
                        continue
                        
                    if isinstance(current_account, (SavingsAccount, HybridAccount)):
                        print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
                        print(f"Số dư trước tính lãi: {current_account.balance:,.0f} VND")
                        interest = current_account.apply_interest()
                        print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
                        print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")
                    else:
                        print("\nTài khoản Tín dụng không hỗ trợ tính năng sinh lãi.")

                case '5':
                    if len(accounts) < 2:
                        print("\nCần ít nhất 2 tài khoản trong hệ thống để thực hiện tính năng này.")
                        continue
                        
                    print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
                    print(f"Tài khoản hiện tại (A): {current_account.name} (Số dư: {current_account.balance:,.0f} VND)")
                    
                    print("Danh sách tài khoản đối ứng (B):")
                    for idx, acc in enumerate(accounts):
                        if acc != current_account:
                            print(f"{idx}. {acc.account_number} ({acc.name} - Số dư: {acc.balance:,.0f} VND)")
                    
                    b_idx = int(input("Chọn ID tài khoản đối ứng: "))
                    acc_b = accounts[b_idx]
                    
                    if current_account < acc_b:
                        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
                    else:
                        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")
                        
                    total = current_account + acc_b
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total:,.0f} VND.")

                case '6':
                    if not current_account:
                        print("\nVui lòng tạo tài khoản trước!")
                        continue
                        
                    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
                    print("1. Thanh toán qua VNPay")
                    print("2. Thanh toán qua Viettel Money")
                    gw_choice = input("Chọn cổng thanh toán (1-2): ")
                    amount = float(input("Nhập số tiền hóa đơn: "))
                    
                    gateway = VNPayGateway() if gw_choice == '1' else ViettelMoneyGateway()
                    
                    process_payment(gateway, current_account, amount)
                    print("Xác thực thanh toán bằng Duck Typing thành công!")
                    print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
                    print(f"Số dư mới: {current_account.balance:,.0f} VND.")

                case '7':
                    print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
                    break

                case _:
                    print("\nLựa chọn không hợp lệ! Vui lòng chọn từ 1 đến 7.")

        except ValueError as ve:
            print(f"\n[LỖI DỮ LIỆU]: {ve}")
        except AttributeError as ae:
            print(f"\n[LỖI THUỘC TÍNH/DUCK TYPING]: {ae}")
        except TypeError as te:
            print(f"\n[LỖI KIỂU DỮ LIỆU]: {te}")
        except IndexError:
             print(f"\n[LỖI CHỈ MỤC]: ID tài khoản không tồn tại.")
        except Exception as e:
            print(f"\n[LỖI HỆ THỐNG]: Đã xảy ra lỗi không xác định - {e}")

if __name__ == "__main__":
    main()