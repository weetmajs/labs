from pydantic import BaseModel, ConfigDict


class QuestResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str
    max_players: int
    duration_minutes: int
    price: float


class TimeSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quest_id: int
    start: str
    end: str


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    quest_id: int
    time_slot_id: int
    customer_name: str
    participants_count: int
    is_paid: bool
    used_gift_certificate: bool


class BookingRequest(BaseModel):
    quest_id: int
    time_slot_id: int
    customer_name: str
    participants_count: int
    gift_code: str | None = None
