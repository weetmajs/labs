from typing import List, Optional
from .dal import UnitOfWork
from .entities import Quest, TimeSlot, Booking

class QuestService:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def list_all_quests(self) -> List[Quest]:
        return self._uow.quests.get_all()

    def find_quests_by_players(self, participants_count: int) -> List[Quest]:
        result: List[Quest] = []
        for quest in self._uow.quests.get_all():
            if participants_count <= quest.max_players:
                result.append(quest)
        return result

    def get_quest(self, quest_id: int) -> Optional[Quest]:
        return self._uow.quests.get_by_id(quest_id)

    def get_available_time_slots(self, quest_id: int) -> List[TimeSlot]:
        slots = self._uow.time_slots.get_by_quest(quest_id)
        available: List[TimeSlot] = []
        for slot in slots:
            existing = self._uow.bookings.get_by_quest_and_time(quest_id, slot.id)
            if existing is None:
                available.append(slot)
        return available


class BookingService:
    def __init__(self, uow: UnitOfWork):
        self._uow = uow

    def list_all_bookings(self) -> List[Booking]:
        return self._uow.bookings.get_all()

    def book_quest(
        self,
        quest_id: int,
        time_slot_id: int,
        customer_name: str,
        participants_count: int,
        gift_code: str | None = None,
    ) -> Booking:
        quest = self._uow.quests.get_by_id(quest_id)
        if quest is None:
            raise ValueError("Квест не знайдено.")

        if participants_count <= 0:
            raise ValueError("Кількість учасників повинна бути більшою за 0.")

        if participants_count > quest.max_players:
            raise ValueError("Кількість учасників перевищує ліміт для цього квесту.")

        slot = self._uow.time_slots.get_by_id(time_slot_id)
        if slot is None or slot.quest_id != quest_id:
            raise ValueError("Неправильний часовий слот для цього квесту.")

        existing = self._uow.bookings.get_by_quest_and_time(quest_id, time_slot_id)
        if existing is not None:
            raise ValueError("Цей часовий слот уже заброньовано.")

        is_paid = True
        used_gift_certificate = False

        if gift_code:
            cert = self._uow.gift_certificates.get_by_code(gift_code)
            if cert is None:
                raise ValueError("Подарунковий сертифікат не знайдено.")
            if cert.is_used:
                raise ValueError("Подарунковий сертифікат вже використано.")
            cert.is_used = True
            is_paid = False
            used_gift_certificate = True

        booking = self._uow.create_booking(
            quest_id=quest_id,
            time_slot_id=time_slot_id,
            customer_name=customer_name,
            participants_count=participants_count,

            is_paid=is_paid,
            used_gift_certificate=used_gift_certificate,
        )

        self._uow.save_changes()
        return booking

    def delete_booking(self, booking_id: int) -> None:
        removed = self._uow.bookings.remove(booking_id)
        if not removed:
            raise ValueError("Бронювання не знайдено.")
        self._uow.save_changes()
