from abc import ABC, abstractmethod

# ENTITY: Data Kamar

class Room:
    def __init__(self, room_number, room_type, base_price):
        self.room_number = room_number
        self.room_type = room_type
        self.base_price = base_price

# SRP: Repository hanya mengelola penyimpanan
class RoomRepository:
    def __init__(self):
        self.rooms = []

    def add(self, room):
        self.rooms.append(room)

    def get_all(self):
        return self.rooms.copy()

    def find_by_number(self, room_number):
        for room in self.rooms:
            if room.room_number == room_number:
                return room
        return None

# SRP: Service hanya mengelola proses kamar
class RoomService:
    def __init__(self, repository):
        self.repository = repository

    def create_room(self, room_number, room_type, base_price):
        if base_price <= 0:
            raise ValueError("Harga kamar harus lebih dari nol.")

        if self.repository.find_by_number(room_number):
            raise ValueError("Nomor kamar sudah digunakan.")

        room = Room(room_number, room_type, base_price)
        self.repository.add(room)

        return room

# OCP: Kontrak kebijakan harga
class PricingPolicy(ABC):

    @abstractmethod
    def calculate_price(self, base_price):
        pass

# Kebijakan harga standar
class StandardPricing(PricingPolicy):

    def calculate_price(self, base_price):
        return base_price

# Kebijakan harga premium
class PremiumPricing(PricingPolicy):

    def calculate_price(self, base_price):
        return base_price * 1.25

# OCP: Service tidak perlu diubah
# ketika kebijakan harga bertambah
class RoomPricingService:
    def calculate(self, room, pricing_policy):
        return pricing_policy.calculate_price(room.base_price)

# PENGUJIAN MODUL 2
if __name__ == "__main__":

    # Pengujian SRP
    repository = RoomRepository()
    room_service = RoomService(repository)

    room1 = room_service.create_room(
        "A01", "Standard", 1000000
    )

    room2 = room_service.create_room(
        "A02", "Premium", 1500000
    )

    print("=== PENGUJIAN SRP ===")
    for room in repository.get_all():
        print(
            f"Kamar {room.room_number} | "
            f"{room.room_type} | "
            f"Rp{room.base_price:,.0f}"
        )

    # Pengujian OCP dan LSP
    pricing_service = RoomPricingService()

    standard_price = pricing_service.calculate(
        room1, StandardPricing()
    )

    premium_price = pricing_service.calculate(
        room2, PremiumPricing()
    )

    print("\n=== PENGUJIAN OCP DAN LSP ===")
    print(f"Harga Standard: Rp{standard_price:,.0f}")
    print(f"Harga Premium: Rp{premium_price:,.0f}")
