"""evening discounts, bakery coordinates and the fifth bakery

Revision ID: 3f8a1c6d2b7e
Revises: ee322f023d36
Create Date: 2026-12-10 12:00:00.000000

"""
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "3f8a1c6d2b7e"
down_revision: Union[str, None] = "ee322f023d36"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_COORDINATES = (
    ("%Сходненск%", 55.848495, 37.439143),
    ("%Химкинск%", 55.849491, 37.442632),
    ("%Тушинск%", 55.828209, 37.439402),
    ("%Василевского%", 55.808948, 37.462725),
)
_OLD_COORDINATES = (
    ("%Сходненск%", 55.8583, 37.4553),
    ("%Химкинск%", 55.8917, 37.4295),
    ("%Тушинск%", 55.8264, 37.4407),
    ("%Василевского%", 55.8103, 37.4581),
)
_FIFTH_BAKERY = {
    "name": "Ленинградский",
    "address": "Ленинградский проспект, 74 к1",
    "hours_text": "Открыто с 07:00 до 22:00",
    "latitude": 55.804862,
    "longitude": 37.517871,
    "sort_order": 5,
}
_EVENING_TITLE = "Вечерние скидки на выпечку"
_EVENING_SUBTITLE = "Хлеб, пироги, пицца и сладкая выпечка"
_EVENING_TIME = "С 20:00 до 23:00"
_EVENING_DESCRIPTION = (
    "4 пекарни (Химкинский бульвар 21, Маршала Василевского 17, Сходненская ул. 35 к1, "
    "Тушинская ул. 24 ст15): с 21:00 до 22:00 скидка 33%, с 22:00 до 23:00 скидка 50%.\n"
    "Ленинградский проспект, 74: с 20:00 до 21:00 скидка 33%, с 21:00 до 22:00 скидка 50%.\n\n"
    "Действуют на: хлеб, сытную, сладкую и слоёную выпечку, пироги (включая 500 г и осетинские), "
    "пиццу, хот-доги, роллы и пампушки.\n\n"
    "Не действуют на: торты и пирожные, венские вафли, эклеры, «Десерты со скидкой 50%», напитки, "
    "«выпечку Промо», сухари, «орешки со сгущёнкой» и «пирожное картошка».\n\n"
    "Не суммируется со скидками по карте."
)

bakeries = sa.table(
    "bakeries",
    sa.column("id", sa.UUID()),
    sa.column("name", sa.String()),
    sa.column("address", sa.String()),
    sa.column("metro", sa.String()),
    sa.column("hours_text", sa.String()),
    sa.column("latitude", sa.Float()),
    sa.column("longitude", sa.Float()),
    sa.column("sort_order", sa.Integer()),
    sa.column("is_active", sa.Boolean()),
)

promotions = sa.table(
    "promotions",
    sa.column("id", sa.UUID()),
    sa.column("kind", sa.String()),
    sa.column("title", sa.String()),
    sa.column("subtitle", sa.String()),
    sa.column("description", sa.String()),
    sa.column("time_text", sa.String()),
    sa.column("show_on_home", sa.Boolean()),
    sa.column("sort_order", sa.Integer()),
    sa.column("is_active", sa.Boolean()),
    sa.column("audience", sa.String()),
)


def upgrade() -> None:
    conn = op.get_bind()

    for pattern, latitude, longitude in _COORDINATES:
        conn.execute(
            sa.update(bakeries)
            .where(bakeries.c.name.ilike(pattern))
            .values(latitude=latitude, longitude=longitude)
        )

    exists = conn.execute(
        sa.select(bakeries.c.id).where(bakeries.c.name.ilike("%Ленинградск%")).limit(1)
    ).first()
    if exists is None:
        conn.execute(
            sa.insert(bakeries).values(
                id=uuid.uuid4(),
                metro=None,
                is_active=True,
                **_FIFTH_BAKERY,
            )
        )

    evening_exists = conn.execute(
        sa.select(promotions.c.id).where(promotions.c.title == _EVENING_TITLE).limit(1)
    ).first()
    if evening_exists is None:
        conn.execute(
            sa.insert(promotions).values(
                id=uuid.uuid4(),
                kind="happy_hours",
                title=_EVENING_TITLE,
                subtitle=_EVENING_SUBTITLE,
                description=_EVENING_DESCRIPTION,
                time_text=_EVENING_TIME,
                show_on_home=False,
                sort_order=0,
                is_active=True,
                audience="all",
            )
        )


def downgrade() -> None:
    conn = op.get_bind()

    conn.execute(sa.delete(promotions).where(promotions.c.title == _EVENING_TITLE))
    conn.execute(sa.delete(bakeries).where(bakeries.c.address == _FIFTH_BAKERY["address"]))

    for pattern, latitude, longitude in _OLD_COORDINATES:
        conn.execute(
            sa.update(bakeries)
            .where(bakeries.c.name.ilike(pattern))
            .values(latitude=latitude, longitude=longitude)
        )
