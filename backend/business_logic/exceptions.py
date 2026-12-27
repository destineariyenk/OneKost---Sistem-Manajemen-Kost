
class BusinessRuleError(Exception):
    """Exception dasar untuk pelanggaran aturan bisnis."""
    pass


class KamarTerisiError(BusinessRuleError):
    """Kamar masih memiliki sewa aktif."""
    pass


class TunggakanBelumLunasError(BusinessRuleError):
    """Penghuni masih memiliki tunggakan."""
    pass


class PembayaranTidakValidError(BusinessRuleError):
    """Nominal pembayaran tidak memenuhi ketentuan."""
    pass


class DataTidakDitemukanError(BusinessRuleError):
    """Data yang diminta tidak ditemukan."""
    pass

class AksesDitolakError(BusinessRuleError):
    """Pengguna mencoba mengakses data milik pengguna lain."""
    pass