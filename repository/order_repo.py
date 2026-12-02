from sqlalchemy import select, update
from DATABASE.tables import CustomerOrder


class repository:
    def __init__(self, session):
        self.session = session

    async def get_order(self, order_id):
        result = await self.session.execute(
             select(CustomerOrder).where(
                CustomerOrder.id == order_id
            )
        )

        order = result.scalar_one_or_none()
        if order is None:
            return f"could not find the order with order id"

        return {
            column.name: getattr(order, column.name)
            for column in CustomerOrder.__table__.columns
        }




    async def cancel_order(self, order_id: int):
        try:
            result = await self.session.execute(
                update(CustomerOrder)
                .where(CustomerOrder.id == order_id)
                .values(status="cancelled")
            )
        except Exception as e:
            raise type(e)(f"failed database query cause of{e}") from e



        await self.session.commit()
        return result.rowcount > 0


    
        