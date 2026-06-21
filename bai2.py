from abc import ABC, abstractmethod

class BaseProduct(ABC):
    warehouse_name = "Amazon Logistics"
    base_storage_fee = 5000

    def __init__(self, product_code, name):
        if not self.validate_product_code(product_code):
            raise ValueError("Mã sản phẩm không hợp lệ! Phải gồm đúng 10 ký tự.")
        self.product_code = product_code
        self.name = name
        self.__stock_quantity = 0

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = " ".join(value.split()).upper()

    @property
    def stock_quantity(self):
        return self.__stock_quantity

    def _update_stock(self, amount):
        self.__stock_quantity += amount

    @abstractmethod
    def import_stock(self, quantity):
        pass

    @abstractmethod
    def export_stock(self, quantity):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity + other.stock_quantity

    def __lt__(self, other):
        if not isinstance(other, BaseProduct):
            return NotImplemented
        return self.stock_quantity < other.stock_quantity

    @staticmethod
    def validate_product_code(product_code):
        return len(str(product_code)) == 10 and str(product_code)[:3].isalpha()

    @classmethod
    def update_warehouse_name(cls, new_name):
        cls.warehouse_name = new_name


class ColdStorageProduct(BaseProduct):
    def __init__(self, product_code, name, required_temperature):
        super().__init__(product_code, name)
        self.required_temperature = float(required_temperature)

    def import_stock(self, quantity):
        if quantity > 0:
            self._update_stock(quantity)

    def export_stock(self, quantity):
        if quantity > 0:
            loss = quantity * 0.05
            total_deduction = quantity + loss
            if self.stock_quantity >= total_deduction:
                self._update_stock(-total_deduction)
                return quantity, loss
            else:
                raise ValueError("Không đủ số lượng tồn kho để xuất và chịu hao hụt.")

    def apply_cooling_cost(self):
        return self.stock_quantity * 3000


class HazardousProduct(BaseProduct):
    def __init__(self, product_code, name, max_safety_limit):
        super().__init__(product_code, name)
        self.max_safety_limit = float(max_safety_limit)

    def import_stock(self, quantity):
        if quantity > 0:
            if self.stock_quantity + quantity > self.max_safety_limit:
                raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
            self._update_stock(quantity)

    def export_stock(self, quantity):
        if quantity > 0:
            if self.stock_quantity >= quantity:
                self._update_stock(-quantity)
                return quantity, 0
            else:
                raise ValueError("Số lượng tồn kho không đủ.")


class HybridPremiumProduct(ColdStorageProduct, HazardousProduct):
    def __init__(self, product_code, name, required_temperature, max_safety_limit):
        BaseProduct.__init__(self, product_code, name)
        self.required_temperature = float(required_temperature)
        self.max_safety_limit = float(max_safety_limit)

    def import_stock(self, quantity):
        if quantity > 0:
            if self.stock_quantity + quantity > self.max_safety_limit:
                raise ValueError(f"Giao dịch thất bại! Số lượng nhập vào khiến tồn kho vượt quá hạn mức an toàn cho phép (Tối đa: {self.max_safety_limit}).")
            self._update_stock(quantity)

    def export_stock(self, quantity):
        return ColdStorageProduct.export_stock(self, quantity)


class FedExCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống FedEx]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)


class DHLCarrier:
    def ship_package(self, product, quantity):
        print(f"[Hệ thống DHL]: Đang tiếp nhận mã sản phẩm {product.product_code}...")
        product.export_stock(quantity)


def dispatch_to_carrier(carrier_agent, product, quantity):
    if not hasattr(carrier_agent, 'ship_package') or not callable(getattr(carrier_agent, 'ship_package')):
        raise AttributeError("Đơn vị vận chuyển không hợp lệ hoặc chưa ký kết hợp đồng kỹ thuật.")
    carrier_agent.ship_package(product, quantity)


def main():
    products = []
    current_product = None

    while True:
        print("\n===== AMAZON INVENTORY SIMULATOR PRO =====")
        print("1. Đăng ký mã hàng hóa mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nhập / Xuất kho")
        print("4. Kiểm tra điều kiện bảo quản / Tính chi phí phụ trội")
        print("5. Kiểm tra tính năng gộp lô hàng & So sánh tồn kho")
        print("6. Điều phối vận chuyển qua Đối tác thứ ba")
        print("7. Thoát chương trình")
        print("==========================================")
        
        choice = input("Chọn chức năng (1-7): ")

        try:
            match choice:
                case '1':
                    print("--- CHỌN LOẠI SẢN PHẨM KHỞI TẠO ---")
                    print("1. Cold Storage Product")
                    print("2. Hazardous Product")
                    print("3. Hybrid Premium Product")
                    type_choice = input("Chọn loại sản phẩm (1-3): ")
                    prod_code = input("Nhập mã sản phẩm 10 ký tự: ")
                    name = input("Nhập tên sản phẩm: ")

                    match type_choice:
                        case '1':
                            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                            prod = ColdStorageProduct(prod_code, name, temp)
                        case '2':
                            limit = float(input("Nhập hạn mức an toàn tối đa: "))
                            prod = HazardousProduct(prod_code, name, limit)
                        case '3':
                            temp = float(input("Nhập nhiệt độ bảo quản yêu cầu (độ C): "))
                            limit = float(input("Nhập hạn mức an toàn tối đa: "))
                            prod = HybridPremiumProduct(prod_code, name, temp, limit)
                        case _:
                            print("Lựa chọn không hợp lệ!")
                            continue
                    
                    products.append(prod)
                    current_product = prod
                    print(f"\nĐăng ký sản phẩm thành công!\nTên sản phẩm: {prod.name}")

                case '2':
                    if not current_product:
                        print("\nHệ thống chưa có thông tin sản phẩm.")
                        continue
                    
                    print("\n--- THÔNG TIN SẢN PHẨM HIỆN TẠI ---")
                    print(f"Loại sản phẩm: {current_product.__class__.__name__}")
                    print(f"Chuỗi kho: {current_product.warehouse_name}")
                    print(f"Mã sản phẩm: {current_product.product_code}")
                    print(f"Tên sản phẩm: {current_product.name}")
                    print(f"Số lượng tồn kho: {current_product.stock_quantity} đơn vị")
                    
                    if hasattr(current_product, 'required_temperature'):
                        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                    if hasattr(current_product, 'max_safety_limit'):
                        print(f"Hạn mức an toàn tối đa: {current_product.max_safety_limit} đơn vị")
                        
                    print("\n[MRO của lớp này]:")
                    for cls in current_product.__class__.__mro__:
                        print(f" - {cls.__name__}")

                case '3':
                    if not current_product:
                        print("\nVui lòng đăng ký sản phẩm trước!")
                        continue
                    
                    print("\n--- GIAO DỊCH NHẬP / XUẤT KHO ---")
                    print("1. Nhập kho\n2. Xuất kho")
                    act = input("Chọn giao dịch (1-2): ")
                    
                    match act:
                        case '1':
                            qty = float(input("Nhập số lượng nhập kho: "))
                            current_product.import_stock(qty)
                            print("Nhập kho thành công!")
                            print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị")
                            
                        case '2':
                            qty = float(input("Nhập số lượng cần xuất: "))
                            result = current_product.export_stock(qty)
                            print("Xuất kho thành công!")
                            print(f"Số lượng yêu cầu: {result[0]} đơn vị")
                            if hasattr(current_product, 'required_temperature'):
                                print(f"Số lượng hao hụt bảo quản (5%): {result[1]} đơn vị")
                            print(f"Tổng số lượng khấu trừ trong kho: {result[0] + result[1]} đơn vị")
                        
                        case _:
                            print("Lựa chọn giao dịch không hợp lệ!")

                case '4':
                    if not current_product:
                        print("\nVui lòng đăng ký sản phẩm trước!")
                        continue
                        
                    if isinstance(current_product, ColdStorageProduct) or isinstance(current_product, HybridPremiumProduct):
                        print("\n--- TÍNH PHÍ BẢO QUẢN ĐÔNG LẠNH ---")
                        print(f"Số lượng tồn kho hiện tại: {current_product.stock_quantity} đơn vị")
                        print(f"Nhiệt độ yêu cầu: {current_product.required_temperature} độ C")
                        cost = current_product.apply_cooling_cost()
                        print(f"Chi phí làm lạnh phát sinh trong ngày: +{cost:,.0f} VND")
                    else:
                        print("\nSản phẩm Nguy hiểm thông thường không hỗ trợ tính năng làm lạnh.")

                case '5':
                    if len(products) < 2:
                        print("\nCần ít nhất 2 sản phẩm trong hệ thống để thực hiện tính năng này.")
                        continue
                        
                    print("\n--- ĐỒNG BỘ & SO SÁNH TỒN KHO ---")
                    print(f"Sản phẩm hiện tại (A): {current_product.name} (Tồn kho: {current_product.stock_quantity} đơn vị)")
                    
                    print("Danh sách sản phẩm đối ứng (B):")
                    for idx, prod in enumerate(products):
                        if prod != current_product:
                            print(f"{idx}. {prod.product_code} ({prod.name} - Tồn kho: {prod.stock_quantity} đơn vị)")
                    
                    b_idx = int(input("Chọn ID sản phẩm đối ứng: "))
                    prod_b = products[b_idx]
                    
                    if current_product < prod_b:
                        print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A ÍT HƠN tồn kho sản phẩm B.")
                    else:
                        print("[Kết quả So sánh (__lt__)]: Tồn kho sản phẩm A LỚN HƠN HOẶC BẰNG tồn kho sản phẩm B.")
                        
                    total = current_product + prod_b
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng số lượng tồn kho của cả 2 mã sản phẩm là: {total} đơn vị.")

                case '6':
                    if not current_product:
                        print("\nVui lòng đăng ký sản phẩm trước!")
                        continue
                        
                    print("\n--- ĐIỀU PHỐI ĐƠN VỊ VẬN CHUYỂN NGOÀI ---")
                    print("1. Vận chuyển qua đối tác FedEx")
                    print("2. Vận chuyển qua đối tác DHL")
                    gw_choice = input("Chọn đối tác vận chuyển (1-2): ")
                    qty = float(input("Nhập số lượng hàng hóa bàn giao: "))
                    
                    carrier = FedExCarrier() if gw_choice == '1' else DHLCarrier()
                    
                    dispatch_to_carrier(carrier, current_product, qty)
                    print("Xác thực đối tác bằng Duck Typing thành công!")
                    print(f"Đơn vị vận chuyển đã tiếp nhận đơn hàng số lượng: {qty} đơn vị.")
                    print(f"Số lượng tồn kho cập nhật: {current_product.stock_quantity} đơn vị.")

                case '7':
                    print("Cảm ơn đã sử dụng hệ thống Amazon Inventory Simulator Pro!")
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
            print(f"\n[LỖI CHỈ MỤC]: ID không tồn tại.")
        except Exception as e:
            print(f"\n[LỖI HỆ THỐNG]: Đã xảy ra lỗi không xác định - {e}")

if __name__ == "__main__":
    main()