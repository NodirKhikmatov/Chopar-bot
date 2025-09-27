"""
Database operations and connection management
"""
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import selectinload
from sqlalchemy import select, update
from typing import Optional, List
import random
import string
from datetime import datetime

from database.models import Base, User, Package, Payment, Feedback
from config import config

class DatabaseManager:
    def __init__(self):
        # Convert postgresql:// to postgresql+asyncpg://
        db_url = config.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://")
        self.engine = create_async_engine(db_url, echo=False)
        self.async_session = async_sessionmaker(self.engine, class_=AsyncSession, expire_on_commit=False)

    async def init_db(self):
        """Initialize database tables"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def get_session(self) -> AsyncSession:
        """Get database session"""
        return self.async_session()

    # User operations
    async def get_user_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by telegram ID"""
        async with self.async_session() as session:
            result = await session.execute(
                select(User).where(User.telegram_id == telegram_id)
            )
            return result.scalar_one_or_none()

    async def create_user(self, telegram_id: int, name: str = None) -> User:
        """Create new user"""
        async with self.async_session() as session:
            user = User(telegram_id=telegram_id, name=name)
            session.add(user)
            await session.commit()
            await session.refresh(user)
            return user

    async def update_user(self, user_id: int, **kwargs) -> Optional[User]:
        """Update user information"""
        async with self.async_session() as session:
            await session.execute(
                update(User).where(User.id == user_id).values(**kwargs)
            )
            await session.commit()
            return await self.get_user_by_id(user_id)

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        async with self.async_session() as session:
            result = await session.execute(select(User).where(User.id == user_id))
            return result.scalar_one_or_none()

    # Package operations
    def generate_tracking_number(self) -> str:
        """Generate unique tracking number"""
        return 'CC' + ''.join(random.choices(string.digits, k=8))

    async def create_package(self, user_id: int, recipient_name: str, recipient_phone: str,
                           recipient_address: str, description: str, weight: float,
                           delivery_type: str = "standard") -> Package:
        """Create new package"""
        async with self.async_session() as session:
            tracking_number = self.generate_tracking_number()
            
            # Calculate cost based on weight and delivery type
            base_cost = weight * config.TARIFFS[delivery_type]
            
            package = Package(
                user_id=user_id,
                tracking_number=tracking_number,
                recipient_name=recipient_name,
                recipient_phone=recipient_phone,
                recipient_address=recipient_address,
                description=description,
                weight=weight,
                delivery_type=delivery_type,
                total_cost=base_cost,
                status="accepted"
            )
            session.add(package)
            await session.commit()
            await session.refresh(package)
            return package

    async def get_package_by_tracking(self, tracking_number: str) -> Optional[Package]:
        """Get package by tracking number"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Package).options(selectinload(Package.user))
                .where(Package.tracking_number == tracking_number)
            )
            return result.scalar_one_or_none()

    async def update_package_status(self, package_id: int, status: str) -> Optional[Package]:
        """Update package status"""
        async with self.async_session() as session:
            await session.execute(
                update(Package).where(Package.id == package_id)
                .values(status=status, updated_at=datetime.utcnow())
            )
            await session.commit()
            result = await session.execute(select(Package).where(Package.id == package_id))
            return result.scalar_one_or_none()

    async def get_user_packages(self, user_id: int) -> List[Package]:
        """Get all packages for user"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Package).where(Package.user_id == user_id)
                .order_by(Package.created_at.desc())
            )
            return result.scalars().all()

    # Payment operations
    async def create_payment(self, user_id: int, package_id: int, amount: float, method: str) -> Payment:
        """Create payment record"""
        async with self.async_session() as session:
            payment = Payment(
                user_id=user_id,
                package_id=package_id,
                amount=amount,
                method=method,
                transaction_id=f"TXN_{random.randint(100000, 999999)}"
            )
            session.add(payment)
            await session.commit()
            await session.refresh(payment)
            return payment

    async def update_payment_status(self, payment_id: int, status: str) -> Optional[Payment]:
        """Update payment status"""
        async with self.async_session() as session:
            await session.execute(
                update(Payment).where(Payment.id == payment_id).values(status=status)
            )
            await session.commit()
            result = await session.execute(select(Payment).where(Payment.id == payment_id))
            return result.scalar_one_or_none()

    # Feedback operations
    async def create_feedback(self, user_id: int, package_id: int, rating: int, comment: str = None) -> Feedback:
        """Create feedback record"""
        async with self.async_session() as session:
            feedback = Feedback(
                user_id=user_id,
                package_id=package_id,
                rating=rating,
                comment=comment
            )
            session.add(feedback)
            await session.commit()
            await session.refresh(feedback)
            return feedback

# Global database manager instance
db = DatabaseManager()

