from dataclasses import dataclass


@dataclass
class Quest:
    id: int
    name: str
    description: str
    max_players: int
    duration_minutes: int
    price: float


@dataclass
class TimeSlot:
    id: int
    quest_id: int
    start: str
    end: str


@dataclass
class Booking:
    id: int
    quest_id: int
    time_slot_id: int
    customer_name: str
    participants_count: int
    is_paid: bool
    used_gift_certificate: bool


@dataclass
class GiftCertificate:
    code: str
    is_used: bool = False
