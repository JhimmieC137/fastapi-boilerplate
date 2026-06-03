from typing import Any, Dict, Generic, List, Optional, Type, TypeVar
from sqlalchemy.orm import Query
from math import ceil

T = TypeVar('T')


class Page(Generic[T]):
    """Pagination class for SQLAlchemy queries."""
    
    def __init__(self, items: List[T], total: int, page: int, size: int):
        self.items = items
        self.total = total
        self.page = page
        self.size = size
        self.pages = ceil(total / size) if size > 0 else 0


def paginate(query: Query, page: int = 1, size: int = 10) -> Page:
    """
    Paginate a SQLAlchemy query.
    
    Args:
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        size: Number of items per page
    
    Returns:
        Page object with pagination metadata and items
    """
    if page < 1:
        page = 1
    
    if size < 1:
        size = 10
    
    items = query.limit(size).offset((page - 1) * size).all()
    total = query.order_by(None).count()
    
    return Page(
        items=items,
        total=total,
        page=page,
        size=size
    )
