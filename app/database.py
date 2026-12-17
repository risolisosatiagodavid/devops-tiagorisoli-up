import os
from pathlib import Path

from sqlalchemy import Float, Integer, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

DEFAULT_DATABASE_PATH = Path(__file__).resolve().parent.parent / "inventory.db"
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{DEFAULT_DATABASE_PATH}",
)

# check_same_thread solo existe en SQLite; otros drivers rechazan el argumento.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# (name, price, quantity): datos de ejemplo para la demo.
SEED_ITEMS = (
    ("Teclado Mecánico", 75.5, 10),
    ("Mouse Inalámbrico", 45.0, 25),
    ("Monitor 24 pulgadas", 150.0, 5),
    ("Auriculares Gaming", 60.0, 15),
    ("Webcam HD", 80.0, 8),
    ("Disco Duro Externo 1TB", 100.0, 12),
    ("Memoria USB 32GB", 15.0, 30),
    ("Router Wi-Fi 6", 120.0, 7),
    ("Placa de Video", 800.0, 3),
)


class Base(DeclarativeBase):
    pass


class ItemModel(Base):
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if session.scalar(select(func.count()).select_from(ItemModel)) == 0:
            session.add_all(
                ItemModel(name=name, price=price, quantity=quantity)
                for name, price, quantity in SEED_ITEMS
            )
            session.commit()
