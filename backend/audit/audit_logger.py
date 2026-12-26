
from collections import namedtuple, Counter, defaultdict
from datetime import datetime


# Immutable data structure
AuditEvent = namedtuple(
    "AuditEvent",
    [
        "user_id",
        "username",
        "action",
        "description",
        "timestamp"
    ]
)


class AuditLogger:
    def __init__(self):
        self.events = []
        self.activity_counter = Counter()
        self.user_activities = defaultdict(list)
        self.unique_users = set()

    def record_activity(
        self,
        user_id,
        username,
        action,
        description
    ):
        event = AuditEvent(
            user_id=user_id,
            username=username,
            action=action,
            description=description,
            timestamp=datetime.now().isoformat()
        )

        self.events.append(event)
        self.activity_counter[action] += 1
        self.user_activities[username].append(event)
        self.unique_users.add(user_id)

        return event

    def get_all_events(self):
        return self.events.copy()

    def get_activity_summary(self):
        return dict(self.activity_counter)

    def get_user_activities(self, username):
        return self.user_activities.get(username, []).copy()

    def get_unique_user_count(self):
        return len(self.unique_users)


# Pengujian sederhana
if __name__ == "__main__":
    audit = AuditLogger()

    audit.record_activity(
        1, "admin", "CREATE_ROOM",
        "Admin menambahkan kamar A01"
    )

    audit.record_activity(
        2, "penghuni01", "SUBMIT_COMPLAINT",
        "Penghuni mengirim pengaduan"
    )

    audit.record_activity(
        1, "admin", "VERIFY_PAYMENT",
        "Admin memverifikasi pembayaran"
    )

    print("\n=== AUDIT LOG ONEKOST ===")

    for event in audit.get_all_events():
        print(event)

    print("\n=== RINGKASAN AKTIVITAS ===")
    print(audit.get_activity_summary())

    print("\n=== JUMLAH PENGGUNA UNIK ===")
    print(audit.get_unique_user_count())
