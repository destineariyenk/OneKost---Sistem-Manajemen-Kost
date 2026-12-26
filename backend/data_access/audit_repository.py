from sqlalchemy.orm import Session

from backend.models.audit_log import AuditLog


class AuditRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_log(self, ip_address, endpoint, status_code):

        log = AuditLog(
            ip_address=ip_address,
            endpoint=endpoint,
            status_code=status_code
        )

        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)

        return log

    def get_all_logs(self):
        return (
            self.db.query(AuditLog)
            .order_by(AuditLog.id.desc())
            .all()
        )

    def get_total_logs(self):
        return self.db.query(AuditLog).count()
