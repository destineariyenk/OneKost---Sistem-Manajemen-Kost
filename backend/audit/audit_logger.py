from abc import ABC, abstractmethod
from collections import namedtuple, Counter, defaultdict


# 1. Immutable Data Structure
LogEntry = namedtuple(
    "LogEntry",
    ["ip_address", "endpoint", "status_code"]
)


# 2. Abstract Interface
class ILogTracker(ABC):

    @abstractmethod
    def record_log(self, entry: LogEntry):
        pass

    @abstractmethod
    def get_frequency_by_status(self):
        pass


# 3. Memory Implementation
class MemoryLogTracker(ILogTracker):

    def __init__(self):
        self.logs = []
        self.status_counter = Counter()
        self.endpoint_by_status = defaultdict(list)
        self.unique_ips = set()

    def record_log(self, entry: LogEntry):

        self.logs.append(entry)

        # Menghitung frekuensi status HTTP
        self.status_counter[entry.status_code] += 1

        # Mengelompokkan endpoint berdasarkan status
        self.endpoint_by_status[entry.status_code].append(
            entry.endpoint
        )

        # Mencatat IP unik
        self.unique_ips.add(entry.ip_address)

    def get_frequency_by_status(self):
        return dict(self.status_counter)

    def get_total_requests(self):
        return len(self.logs)

    def get_endpoints_by_status(self):
        return dict(self.endpoint_by_status)

    def get_unique_ip_count(self):
        return len(self.unique_ips)

    def get_history(self):
        return self.logs.copy()
