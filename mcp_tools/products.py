from mcp_services.product_services import productservices
from repository.product_repo import repository
from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name='mcp_prodcut_server')

productservices = productservices()


@mcp.tool()
async def query_product(product_id:int) -> dict:
      """ use this tool to fetch detial about 
      product of given id

      permmsion to access only these coluns
      id, product_name, description,  price, cateogery

      dont query any other column
      """
      try:
            product_id = int(product_id)
            result = await productservices.query_product(product_id)
            return result

      except ValueError:
                 return "i could not find info with the order id"


# Inside mcp_tools/mcp_tool_interferace.py
if __name__ == "__main__":
    mcp.run()