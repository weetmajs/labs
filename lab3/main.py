from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .dal import UnitOfWork
from .bll import QuestService, BookingService
from .api_models import (
    QuestResponse,
    TimeSlotResponse,
    BookingResponse,
    BookingRequest,
)

app = FastAPI(
    title="Quest Room Booking API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


uow_singleton = UnitOfWork()


def get_uow() -> UnitOfWork:
    return uow_singleton


def get_quest_service(uow: UnitOfWork = Depends(get_uow)) -> QuestService:
    return QuestService(uow)


def get_booking_service(uow: UnitOfWork = Depends(get_uow)) -> BookingService:
    return BookingService(uow)


@app.get("/api/quests", response_model=list[QuestResponse])
def get_quests(service: QuestService = Depends(get_quest_service)):
    quests = service.list_all_quests()
    return [QuestResponse.model_validate(quest) for quest in quests]


@app.get("/api/quests/search", response_model=list[QuestResponse])
def search_quests(
    participants: int,
    service: QuestService = Depends(get_quest_service),
):
    if participants <= 0:
        raise HTTPException(
            status_code=400,
            detail="Кількість учасників повинна бути більшою за 0.",
        )
    quests = service.find_quests_by_players(participants)
    return [QuestResponse.model_validate(q) for q in quests]


@app.get("/api/quests/{quest_id}/slots", response_model=list[TimeSlotResponse])
def get_available_slots(
    quest_id: int,
    service: QuestService = Depends(get_quest_service),
):
    quest = service.get_quest(quest_id)
    if quest is None:
        raise HTTPException(status_code=404, detail="Квест не знайдено.")
    slots = service.get_available_time_slots(quest_id)
    return [TimeSlotResponse.model_validate(s) for s in slots]


@app.get("/api/bookings", response_model=list[BookingResponse])
def get_bookings(service: BookingService = Depends(get_booking_service)):
    bookings = service.list_all_bookings()
    return [BookingResponse.model_validate(b) for b in bookings]


@app.post("/api/bookings", response_model=BookingResponse, status_code=201)
def create_booking(
    request: BookingRequest,
    service: BookingService = Depends(get_booking_service),
):
    try:
        booking = service.book_quest(
            quest_id=request.quest_id,
            time_slot_id=request.time_slot_id,
            customer_name=request.customer_name,
            participants_count=request.participants_count,
            gift_code=request.gift_code,
        )
        return BookingResponse.model_validate(booking)
    except ValueError as ex:
        raise HTTPException(status_code=400, detail=str(ex))


@app.delete("/api/bookings/{booking_id}", status_code=204)
def delete_booking(
    booking_id: int,
    service: BookingService = Depends(get_booking_service),
):
    try:
        service.delete_booking(booking_id)
    except ValueError as ex:
        raise HTTPException(status_code=404, detail=str(ex))
