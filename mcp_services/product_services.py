from DATABASE.database_connetion import AsyncSessionLocal
from repository.product_repo import repository

class productservices:
    def __init__(self):
            pass
        

    async def query_product(self, product_id: int):
                async with AsyncSessionLocal() as session:
                        repo = repository(session)
                        return await repo.get_product(product_id)

'''
import asyncio

test = productservices()

print(asyncio.run(test.query_product(5)))'''