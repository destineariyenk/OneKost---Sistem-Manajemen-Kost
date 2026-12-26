
from abc import ABC, abstractmethod


# ==================================================
# ENTITY
# ==================================================

class Room:
    """Menyimpan informasi dasar kamar."""

    def __init__(self, room_number, room_type, base_price):
        self.room_number = room_number
        self.room_type = room_type
        self.base_price = base_price


# ==================================================
# 1. SINGLE RESPONSIBILITY PRINCIPLE (SRP)
# ==================================================

class RoomRepository:
    """Bertanggung jawab mengelola penyimpanan data kamar."""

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


class RoomService:
    """Bertanggung jawab menjalankan logika bisnis kamar."""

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


# ==================================================
# 2. OPEN/CLOSED PRINCIPLE (OCP)
# ==================================================

class PricingPolicy(ABC):
    """Abstraksi untuk berbagai kebijakan harga."""

    @abstractmethod
    def calculate_price(self, base_price):
        pass


class StandardPricing(PricingPolicy):
    """Harga normal tanpa perubahan."""

    def calculate_price(self, base_price):
        return base_price


class PremiumPricing(PricingPolicy):
    """Harga premium dengan tambahan 25%."""

    def calculate_price(self, base_price):
        return base_price * 1.25


class DiscountPricing(PricingPolicy):
    """Harga diskon dengan potongan 10%."""

    def calculate_price(self, base_price):
        return base_price * 0.90


# ==================================================
# 3. DEPENDENCY INVERSION PRINCIPLE (DIP)
# ==================================================

class RoomPricingService:
    """
    Bergantung pada abstraksi PricingPolicy,
    bukan pada implementasi kebijakan harga tertentu.
    """

    def __init__(self, pricing_policy: PricingPolicy):
        # Constructor Injection
        self.pricing_policy = pricing_policy

    def calculate(self, room):
        return self.pricing_policy.calculate_price(
            room.base_price
        )


# ==================================================
# 4. INTERFACE SEGREGATION PRINCIPLE (ISP)
# ==================================================

class IReportGenerator(ABC):
    """Interface khusus untuk pembuatan laporan."""

    @abstractmethod
    def generate_report(self, rooms):
        pass


class IDataExporter(ABC):
    """Interface khusus untuk ekspor data."""

    @abstractmethod
    def export_data(self, rooms):
        pass


class RoomReportGenerator(IReportGenerator):
    """Implementasi pembuatan laporan kamar."""

    def generate_report(self, rooms):

        report = []

        for room in rooms:
            report.append(
                f"Kamar {room.room_number}: "
                f"{room.room_type}, "
                f"Rp{room.base_price:,.0f}"
            )

        return "\n".join(report)


class RoomCSVExporter(IDataExporter):
    """Implementasi ekspor data kamar ke format CSV."""

    def export_data(self, rooms):

        lines = ["Nomor,Tipe,Harga"]

        for room in rooms:
            lines.append(
                f"{room.room_number},"
                f"{room.room_type},"
                f"{room.base_price}"
            )

        return "\n".join(lines)


# ==================================================
# 5. PENGUJIAN SELURUH PRINSIP SOLID
# ==================================================

if __name__ == "__main__":

    # ----------------------------------------------
    # PENGUJIAN SRP
    # ----------------------------------------------

    print("=== PENGUJIAN SRP ===")

    repository = RoomRepository()
    room_service = RoomService(repository)

    room1 = room_service.create_room(
        "A01", "Standard", 1000000
    )

    room2 = room_service.create_room(
        "A02", "Premium", 1500000
    )

    for room in repository.get_all():
        print(
            f"Kamar {room.room_number} | "
            f"{room.room_type} | "
            f"Rp{room.base_price:,.0f}"
        )

    # ----------------------------------------------
    # PENGUJIAN OCP
    # ----------------------------------------------

    print("\n=== PENGUJIAN OCP ===")

    standard_service = RoomPricingService(
        StandardPricing()
    )

    premium_service = RoomPricingService(
        PremiumPricing()
    )

    discount_service = RoomPricingService(
        DiscountPricing()
    )

    print(
        f"Harga Standard: "
        f"Rp{standard_service.calculate(room1):,.0f}"
    )

    print(
        f"Harga Premium: "
        f"Rp{premium_service.calculate(room1):,.0f}"
    )

    print(
        f"Harga Discount: "
        f"Rp{discount_service.calculate(room1):,.0f}"
    )

    # ----------------------------------------------
    # PENGUJIAN LSP
    # ----------------------------------------------

    print("\n=== PENGUJIAN LSP ===")

    pricing_services = [
        RoomPricingService(StandardPricing()),
        RoomPricingService(PremiumPricing()),
        RoomPricingService(DiscountPricing())
    ]

    for service in pricing_services:

        result = service.calculate(room1)

        print(
            f"{service.pricing_policy.__class__.__name__}: "
            f"Rp{result:,.0f}"
        )

    # ----------------------------------------------
    # PENGUJIAN ISP
    # ----------------------------------------------

    print("\n=== PENGUJIAN ISP ===")

    report_generator = RoomReportGenerator()
    csv_exporter = RoomCSVExporter()

    rooms = repository.get_all()

    print("\nLaporan Kamar:")
    print(report_generator.generate_report(rooms))

    print("\nEkspor Data CSV:")
    print(csv_exporter.export_data(rooms))

    # ----------------------------------------------
    # PENGUJIAN DIP
    # ----------------------------------------------

    # PENGUJIAN DIP
    print("\n=== PENGUJIAN DIP ===")

    pricing_service = RoomPricingService(
        StandardPricing()
    )

    print(
        "Implementasi awal (Standard): "
        f"Rp{pricing_service.calculate(room1):,.0f}"
    )

    # Mengganti dependensi melalui constructor
    pricing_service = RoomPricingService(
        PremiumPricing()
    )

    print(
        "Implementasi pengganti (Premium): "
        f"Rp{pricing_service.calculate(room1):,.0f}"
    )