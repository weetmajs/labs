from dal import UnitOfWork
from bll import QuestService, BookingService


def print_menu() -> None:
    print()
    print("=== Система бронювання квест-кімнат ===")
    print("1. Показати всі квести")
    print("2. Знайти квести за кількістю учасників")
    print("3. Показати доступні часові слоти для квесту")
    print("4. Забронювати квест")
    print("0. Вихід")


def list_quests(quest_service: QuestService) -> None:
    quests = quest_service.list_all_quests()
    if not quests:
        print("Немає доступних квестів.")
        return
    for quest in quests:
        print(
            f"[{quest.id}] {quest.name} | Макс: {quest.max_players} | "
            f"Тривалість: {quest.duration_minutes} хв | Ціна: {quest.price:.2f} грн"
        )


def search_quests(quest_service: QuestService) -> None:
    value = input("Введіть кількість учасників: ").strip()
    if not value.isdigit():
        print("Потрібно ввести число.")
        return
    participants = int(value)
    quests = quest_service.find_quests_by_players(participants)
    if not quests:
        print("Немає квестів для такої кількості учасників.")
        return
    for quest in quests:
        print(f"[{quest.id}] {quest.name} (макс {quest.max_players})")


def show_available_slots(quest_service: QuestService) -> None:
    value = input("Введіть ID квесту: ").strip()
    if not value.isdigit():
        print("Потрібно ввести число.")
        return
    quest_id = int(value)
    quest = quest_service.get_quest(quest_id)
    if quest is None:
        print("Квест не знайдено.")
        return
    slots = quest_service.get_available_time_slots(quest_id)
    if not slots:
        print("Немає вільних часових слотів для цього квесту.")
        return
    print(f"Доступні слоти для '{quest.name}':")
    for slot in slots:
        print(f"Слот {slot.id}: {slot.start} - {slot.end}")


def create_booking(quest_service: QuestService, booking_service: BookingService) -> None:
    quest_id_value = input("Введіть ID квесту: ").strip()
    if not quest_id_value.isdigit():
        print("Потрібно ввести число.")
        return
    quest_id = int(quest_id_value)

    quest = quest_service.get_quest(quest_id)
    if quest is None:
        print("Квест не знайдено.")
        return

    participants_value = input("Кількість учасників: ").strip()
    if not participants_value.isdigit():
        print("Потрібно ввести число.")
        return
    participants = int(participants_value)

    slots = quest_service.get_available_time_slots(quest_id)
    if not slots:
        print("Немає вільних часових слотів для цього квесту.")
        return

    print("Доступні часові слоти:")
    for slot in slots:
        print(f"{slot.id}: {slot.start} - {slot.end}")

    slot_id_value = input("Оберіть ID слоту: ").strip()
    if not slot_id_value.isdigit():
        print("Потрібно ввести число.")
        return
    slot_id = int(slot_id_value)

    matched_slot = None
    for slot in slots:
        if slot.id == slot_id:
            matched_slot = slot
            break

    if matched_slot is None:
        print("Обрано недоступний часовий слот.")
        return

    customer_name = input("Ім'я замовника: ").strip()
    if not customer_name:
        print("Ім'я не може бути порожнім.")
        return

    use_gift = input("Є подарунковий сертифікат? (y/n): ").strip().lower()
    gift_code = None
    if use_gift == "y":
        gift_code = input("Введіть код сертифікату: ").strip()

    try:
        booking = booking_service.book_quest(
            quest_id=quest_id,
            time_slot_id=slot_id,
            customer_name=customer_name,
            participants_count=participants,
            gift_code=gift_code,
        )
        if booking.used_gift_certificate:
            print("Квест успішно заброньовано. Оплата за сертифікатом.")
        else:
            print("Квест успішно заброньовано. Необхідна оплата згідно ціни квесту.")
    except ValueError as error:
        print(f"Помилка: {error}")


def main() -> None:
    uow = UnitOfWork()
    quest_service = QuestService(uow)
    booking_service = BookingService(uow)

    while True:
        print_menu()
        choice = input("Оберіть дію: ").strip()
        if choice == "1":
            list_quests(quest_service)
        elif choice == "2":
            search_quests(quest_service)
        elif choice == "3":
            show_available_slots(quest_service)
        elif choice == "4":
            create_booking(quest_service, booking_service)
        elif choice == "0":
            print("Вихід із програми.")
            break
        else:
            print("Невірний вибір. Спробуйте ще раз.")


if __name__ == "__main__":
    main()
