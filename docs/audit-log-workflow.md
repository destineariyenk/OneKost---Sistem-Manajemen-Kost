# Audit Log Feature

Fitur Audit Log OneKost digunakan untuk mencatat aktivitas request pengguna.

Informasi yang dicatat:
- IP Address pengguna.
- Endpoint yang diakses.
- HTTP Status Code.
- Waktu request.

Penyimpanan log dilakukan melalui PostgreSQL dan MemoryLogTracker.