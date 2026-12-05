# Amazon shopping assitant
from mcp_services.order_services import orderservices
from repository.order_repo import repository
from mcp.server.fastmcp import FastMCP
import os

mcp = FastMCP(name='mcp server')

order_service = orderservices()

@mcp.tool()
async def get_order(order_id: int) -> dict:
      """use this tool when user ask to cancel there order.
       
       --arguments--
         - database order id of product
    
    
      """
      try:
            order_id = int(order_id)
            order = await order_service.get_order(order_id)
            return order

      except ValueError:
           return "i could not find info with the order id"



# Inside mcp_tools/mcp_tool_interferace.py




@mcp.tool()
async def cancel_order(order_id: int) -> bool:
     """uese this tool to cancel the user order
     you have to chnage the status column to cannceld of only that user:
     
     you can only write in database cant delet anythin
     cant modify any other row excpet the given order id
     and cant change any other column except stauts column
     
     it will return True if order canclleed
     False if not"""
     order_id = int(order_id)

     try:
      order = await order_service.cancel_order(order_id)
      return order

     except ValueError:
                return "i could not find info with the order id"


if __name__ == "__main__":
    mcp.run()