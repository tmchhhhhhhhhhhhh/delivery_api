from .database import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy_utils import ChoiceType
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(20), unique=True)
    password = Column(String)
    email = Column(String, unique=True)
    is_active = Column(Boolean, default=False)
    is_superuser = Column(Boolean, default=False)
    orders = relationship("Order", back_populates="user")
    
    def __repr__(self):
        return f"<username={self.username}>"
    
class Order(Base):

        ORDER_STATUS_CHOICES = (
            ('pending', 'Pending'),
            ('in_progress', 'In Progress'),
            ('delivered', 'Delivered'),
            ('cancelled', 'Cancelled')
        )

        PIZZA_SIZES = (
            ('small', 'Small'),
            ('medium', 'Medium'),
            ('large', 'Large')
        )

        PIZZA_TYPES = (
            ('pepperoni', 'Pepperoni'),
            ('margherita', 'Margherita'),
            ('bbq_chicken', 'BBQ Chicken'),
            ('vegetarian', 'Vegetarian'),
            ('4_sira_maserati', '4 Sira Maserati')
        )

        __tablename__ = 'orders'

        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
        status = Column(ChoiceType(choices=ORDER_STATUS_CHOICES),
                        nullable=False,
                        default='pending'
                        )
        quantity = Column(Integer, nullable=False, default=1)
        price = Column(Integer, nullable=False)
        pizza_size = Column(ChoiceType(choices=PIZZA_SIZES), nullable=False, default='medium')
        pizza_type = Column(ChoiceType(choices=PIZZA_TYPES), nullable=False, default='pepperoni')
        user = relationship("User", back_populates="orders")

        def __repr__(self):
            return f"<Order(id={self.id}, user_id={self.user_id})>"
        