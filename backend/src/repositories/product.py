from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import Product, EvaluationGroupProduct, IndustryProfile


async def get_default_profile_id(db: AsyncSession) -> int:
    result = await db.execute(select(IndustryProfile.id).where(IndustryProfile.is_default == True))
    return result.scalar_one()


async def list_products(db: AsyncSession, profile_id: int) -> list[dict]:
    stmt = (
        select(
            Product,
            func.count(EvaluationGroupProduct.id).label("group_count"),
        )
        .outerjoin(EvaluationGroupProduct, EvaluationGroupProduct.product_id == Product.id)
        .where(Product.industry_profile_id == profile_id)
        .group_by(Product.id)
        .order_by(Product.id)
    )
    result = await db.execute(stmt)
    rows = result.all()
    return [
        {
            "product": row[0],
            "group_count": row[1],
        }
        for row in rows
    ]


async def get_product(db: AsyncSession, product_id: int) -> Product | None:
    result = await db.execute(select(Product).where(Product.id == product_id))
    return result.scalar_one_or_none()


async def create_product(db: AsyncSession, profile_id: int, name: str, type_: str, description: str) -> Product:
    p = Product(name=name, type=type_, description=description, industry_profile_id=profile_id)
    db.add(p)
    await db.flush()
    return p


async def update_product(db: AsyncSession, product: Product, name: str | None, type_: str | None, description: str | None) -> Product:
    if name is not None:
        product.name = name
    if type_ is not None:
        product.type = type_
    if description is not None:
        product.description = description
    await db.flush()
    return product


async def delete_product(db: AsyncSession, product: Product):
    await db.delete(product)
    await db.flush()
