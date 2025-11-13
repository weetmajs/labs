from typing import List, Optional
from .entities import Quest, TimeSlot, Booking, GiftCertificate


class QuestRepository:
    def __init__(self, quests: List[Quest]):
        self._quests = quests

    def get_all(self) -> List[Quest]:
        return list(self._quests)

    def get_by_id(self, quest_id: int) -> Optional[Quest]:
        for quest in self._quests:
            if quest.id == quest_id:
                return quest
        return None


class TimeSlotRepository:
    def __init__(self, slots: List[TimeSlot]):
        self._slots = slots

    def get_by_id(self, slot_id: int) -> Optional[TimeSlot]:
        for slot in self._slots:
            if slot.id == slot_id:
                return slot
        return None

    def get_by_quest(self, quest_id: int) -> List[TimeSlot]:
        return [s for s in self._slots if s.quest_id == quest_id]


class BookingRepository:
    def __init__(self, bookings: List[Booking]):
        self._bookings = bookings

    def add(self, booking: Booking) -> None:
        self._bookings.append(booking)

    def get_all(self) -> List[Booking]:
        return list(self._bookings)

    def get_by_id(self, booking_id: int) -> Optional[Booking]:
        for booking in self._bookings:
            if booking.id == booking_id:
                return booking
        return None

    def remove(self, booking_id: int) -> bool:
        for i, booking in enumerate(self._bookings):
            if booking.id == booking_id:
                del self._bookings[i]
                return True
        return False

    def get_by_quest_and_time(self, quest_id: int, time_slot_id: int) -> Optional[Booking]:
        for booking in self._bookings:
            if booking.quest_id == quest_id and booking.time_slot_id == time_slot_id:
                return booking
        return None


class GiftCertificateRepository:
    def __init__(self, certificates: List[GiftCertificate]):
        self._certificates = certificates

    def get_by_code(self, code: str) -> Optional[GiftCertificate]:
        for cert in self._certificates:
            if cert.code == code:
                return cert
        return None


class UnitOfWork:
    def __init__(self):
        quests = self._seed_quests()
        slots = self._seed_time_slots()
        certificates = self._seed_certificates()

        self.quests = QuestRepository(quests)
        self.time_slots = TimeSlotRepository(slots)
        self.bookings = BookingRepository([])
        self.gift_certificates = GiftCertificateRepository(certificates)

        self._next_booking_id = 1

    def create_booking(
        self,
        quest_id: int,
        time_slot_id: int,
        customer_name: str,
        participants_count: int,
        is_paid: bool,
        used_gift_certificate: bool,
    ) -> Booking:
        booking = Booking(
            id=self._next_booking_id,
            quest_id=quest_id,
            time_slot_id=time_slot_id,
            customer_name=customer_name,
            participants_count=participants_count,
            is_paid=is_paid,
            used_gift_certificate=used_gift_certificate,
        )
        self.bookings.add(booking)
        self._next_booking_id += 1
        return booking

    def save_changes(self) -> None:
       
        pass

    def _seed_quests(self) -> List[Quest]:
        return [
            Quest(
                id=1,
                name="Таємниця старого маєтку",
                description="Атмосферний детективний квест.",
                max_players=5,
                duration_minutes=60,
                price=1500.0,
            ),
            Quest(
                id=2,
                name="Втеча з в'язниці",
                description="Динамічний квест на логіку та командну роботу.",
                max_players=4,
                duration_minutes=60,
                price=1400.0,
            ),
            Quest(
                id=3,
                name="Космічна місія",
                description="Науково-фантастичний квест для компанії друзів.",
                max_players=6,
                duration_minutes=75,
                price=1800.0,
            ),
        ]

    def _seed_time_slots(self) -> List[TimeSlot]:
        return [
            TimeSlot(id=1, quest_id=1, start="10:00", end="11:00"),
            TimeSlot(id=2, quest_id=1, start="12:00", end="13:00"),
            TimeSlot(id=3, quest_id=2, start="10:00", end="11:00"),
            TimeSlot(id=4, quest_id=2, start="18:00", end="19:00"),
            TimeSlot(id=5, quest_id=3, start="16:00", end="17:15"),
            TimeSlot(id=6, quest_id=3, start="19:00", end="20:15"),
        ]

    def _seed_certificates(self) -> List[GiftCertificate]:
        return [
            GiftCertificate(code="GIFT100"),
            GiftCertificate(code="GIFT200"),
        ]
