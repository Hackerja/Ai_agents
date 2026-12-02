from DATABASE.database_connetion import AsyncSessionLocal
from repository.order_repo import repository
from langgraph.types import interrupt, Command

class orderservices:
    def __init__(self):
            pass
        

    async def get_order(self, order_id: int):
                async with AsyncSessionLocal() as session:
                        repo = repository(session)
                        return await repo.get_order(order_id)
            

    async def cancel_order(self, order_id: int):
                async with AsyncSessionLocal() as session:
                        repo = repository(session=session)
                        return await repo.cancel_order(order_id)


        

'''                    
import asyncio
os =  orderservices()
print(asyncio.run(os.cancel_order(10)))'''