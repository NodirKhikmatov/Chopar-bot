"""
FSM States for Chopar Cargo Bot
"""
from aiogram.fsm.state import State, StatesGroup

class SendPackageStates(StatesGroup):
    waiting_for_recipient_name = State()
    waiting_for_recipient_phone = State()
    waiting_for_recipient_address = State()
    waiting_for_description = State()
    waiting_for_weight = State()
    waiting_for_delivery_type = State()
    waiting_for_confirmation = State()

class TrackPackageStates(StatesGroup):
    waiting_for_tracking_number = State()

class ProfileStates(StatesGroup):
    viewing_profile = State()
    editing_name = State()
    editing_phone = State()
    editing_address = State()

class PaymentStates(StatesGroup):
    selecting_method = State()
    processing_payment = State()

class FeedbackStates(StatesGroup):
    waiting_for_rating = State()
    waiting_for_comment = State()