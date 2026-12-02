from sqlalchemy import select
from DATABASE.tables import Product


class repository:
    def __init__(self, session):
        self.session = session


    async def get_product(self, product_id: int):
        query = select(
            Product.id,
            Product.product_name,
            Product.description,
            Product.price,
            Product.category,
        ).where(Product.id == product_id)
        
        result = await self.session.execute(query)
        product = result.mappings().first()
        return dict(product) if product is not None else None