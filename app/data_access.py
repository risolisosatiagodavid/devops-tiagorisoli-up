from sqlalchemy import delete, select

from app.database import ItemModel, SessionLocal
from app.schemas import Item


def _to_item(item_model: ItemModel) -> Item:
    # Los datos de la base son de confianza: se omite la revalidación de Pydantic.
    return Item.model_construct(
        name=item_model.name,
        price=item_model.price,
        quantity=item_model.quantity,
    )


class InventoryRepository:
    def get_all(self) -> dict[int, Item]:
        with SessionLocal() as session:
            item_models = session.scalars(select(ItemModel).order_by(ItemModel.id))
            return {item_model.id: _to_item(item_model) for item_model in item_models}

    def get_by_id(self, item_id: int) -> Item | None:
        with SessionLocal() as session:
            item_model = session.get(ItemModel, item_id)
            return None if item_model is None else _to_item(item_model)

    def create(self, item: Item) -> int:
        with SessionLocal() as session:
            item_model = ItemModel(**item.model_dump())
            session.add(item_model)
            session.commit()
            return item_model.id

    def update(self, item_id: int, changes: dict) -> Item | None:
        with SessionLocal() as session:
            item_model = session.get(ItemModel, item_id)
            if item_model is None:
                return None

            for field, value in changes.items():
                setattr(item_model, field, value)

            session.commit()
            return _to_item(item_model)

    def delete(self, item_id: int) -> bool:
        with SessionLocal() as session:
            result = session.execute(delete(ItemModel).where(ItemModel.id == item_id))
            session.commit()
            return result.rowcount > 0

    def clear(self) -> None:
        with SessionLocal() as session:
            session.execute(delete(ItemModel))
            session.commit()
