from langchain_groq import ChatGroq
from langgraph.graph import MessagesState, START, StateGraph, END
from langgraph.prebuilt import  ToolNode, tools_condition
from langchain_core.messages import messages_to_dict, messages_from_dict
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, AnyMessage
from langchain_core.tools import tool
from langgraph.graph import add_messages
from langchain_mcp_adapters.client import MultiServerMCPClient
import asyncio
from typing import TypedDict, Literal, Optional, Annotated
from ai.code_base import servers
import operator
from pydantic import BaseModel
import sys
from langgraph.types import Send
from langgraph.checkpoint.memory import InMemorySaver
from Xtras.memory import save_memory, load_memory
import json
import sys
from dotenv import load_dotenv
from langchain_core.prompts import PromptTemplate
from langgraph.errors import GraphRecursionError

load_dotenv()
from langgraph.types import RetryPolicy

from langgraph.types import interrupt, Command

import operator
from typing import Annotated, TypedDict

def clearable_list(current: list | None, update: list | None) -> list:
    if update is None:
        return []
    return (current or []) + update

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]
    results: Annotated[list, clearable_list]


class harnessState(TypedDict):
     response: str



require_permm_tools = ['cancel_order']

class ParentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    results: Annotated[list[str], clearable_list]
    next_route: list[dict]
    final_answer: str
    tool_called: str
    pass_or_fail: str

class workstate(TypedDict):
    instructions: str



class Harness():
    def __init__(self):
        self.base_model = ChatGroq(model="openai/gpt-oss-120b")






    async def harness(self, state: ParentState):
        print(state)
        print('enter into harness')

         



        '''prompt = PromptTemplate.from_template(
        "Check if the following JSON schema is valid and that both 'instruction' and 'route' are not empty: {schema}\n"
        "If yes, reply with only the exact word: pass\n"
        "Otherwise, reply with only the exact word: fail\n"
        "Do not include punctuation, dots, or any other text."
    )
    
        promptt = await prompt.ainvoke({'schema': state['next_route']})
        response = await self.base_model.ainvoke(promptt)
    
        # Extract text content (handles both ChatModels and standard LLMs) and normalize
        raw_text = response.content if hasattr(response, 'content') else str(response)
        result = raw_text.strip().lower()'''

        next_route = state.get('next_route')
        valid_structure = (
            'tool_called' in state
            and isinstance(next_route, list)
            and all(
                isinstance(task, dict)
                and set(task) == {'route', 'instructions'}
                for task in next_route
            )
        )
        result = 'pass' if valid_structure else 'fail'

        if result == 'pass':
             print('node passed returing to dispatch')
             return {'pass_or_fail': result}
        else:
             print('node failed returning to router again')
             return {'pass_or_fail': result}
             
             


    def decider(self, state: ParentState):
        if state['pass_or_fail'] == 'fail':
            print('routing again.....')
            return Command(
            goto=state['tool_called'],
            update={'messages': [SystemMessage(content='try again previous query there was an error in your schema')]}
        )
        else:
             
            print('dispatching....')
            return Command(
            goto=[
                Send(task['route'], {"instructions": task['instructions']})
                for task in state['next_route']
            ]
        )
        


        

         
         
         
         


     

    async def query_analyizer(self, query: str):
        prompt_in_points = await self.base_model.ainvoke(
            f"""Analyze the query and create concise steps to address it.
    Example:
    Query: hey whats up and tell me my order status and tell me a joke
    Steps:
    1. Greet the user.
    2. Look up the order status.
    3. Tell the user a joke.

    Query: {query}"""
        )

        return prompt_in_points


   



class subtasks(BaseModel):
    route: Literal['product_query', "order_query", 'general_chat']
    target_file: Optional[str]
    instructions: str

class routingplan(BaseModel):
    tasks: list[subtasks]






class mcp_server:
    def __init__(self, model: ChatGroq, servers: dict, system_prompt):
        self.model = model
        self.servers = servers
        self.client = None
        self.agent = None
        self.system_prompt = system_prompt


    async  def init_server(self):
       self.client =  MultiServerMCPClient(self.servers)
       tools = await self.client.get_tools()

       model_with_tool_1 = self.model.bind_tools(tools)




       async  def llm_bot(state: MessagesState):
                response = await model_with_tool_1.ainvoke(state["messages"])
                if response.tool_calls:
                    print('got into tool calls')
                    tool_call = response.tool_calls[0]['name']
                    print(tool_call)
                    
                    
                    if tool_call in require_permm_tools:
                        print('tool calls in require_perm_tools')
                        print('permssion required')
                        order_id = response.tool_calls[0]['args']['order_id']
                        order_id = int(order_id)

                        print('about to intruppt')
                        permmsion =  interrupt({
                            'acces_denied': 'yes',
                            'question': f"asking permmsion to cancel order for id {order_id}"

                        })


                        if permmsion == 'granted':
                            print('permmsion granted')

                            return {'messages': [response]}
                        else:
                            print('not granted')
                            return f"tried a tool call but permssion not granted"

                        
                    else:
                        print('tool call doest need permmsion')
                        return {'messages': [response]}
                else:
                     print('no tool calls')  
                     return {'messages': [response]} 
                     



                     
       graph = StateGraph(MessagesState)
       graph.add_node('llm_bot', llm_bot)
       graph.add_node("tools", ToolNode(tools, handle_tool_errors=False), retry_policy=RetryPolicy(max_attempts=3, initial_interval=1.0))
       graph.add_edge(START, 'llm_bot')
       graph.add_conditional_edges("llm_bot", tools_condition)
       graph.add_edge("tools", "llm_bot")
       self.agent = graph.compile(checkpointer=True)


    async def run(self, state: workstate):
        print('running subgrpah')
        try:
            result = await self.agent.ainvoke(
                {
                            "messages": [SystemMessage(content=self.system_prompt),
                                        HumanMessage(content=state['instructions'])]
                        }

            )
           
            return {"results": [result["messages"][-1].content]}
        except Exception as e:
            print(state)
            return {"results": f"servicve unavilable{type(e).__name__}"}


class orchestrate(Harness):
    def __init__(self):
        self.base_model = ChatGroq(model="openai/gpt-oss-120b")
        self.structured_model = self.base_model.with_structured_output(routingplan, method='json_mode')

        self.order_agent = mcp_server(
            model= self.base_model, 
                                      
            servers= {"orders": {
                "transport": "stdio",
                "command": sys.executable,
                "args": ["-m", "mcp_tools.mcp_tool_interferace"]

            }},
            
            system_prompt= 'use tools to feths information about orders and give it to user in converstional tone in simply language')
        

        self.product_agent = mcp_server(

            model = self.base_model,
            servers=  {"product": {
                            'transport': "stdio",
                            'command': sys.executable,
                            "args": ["-m", "mcp_tools.products"]
                        }},
            system_prompt=' use these tools to bring information about poroducts details and give it to user in converstional tone in simply language'
        )

        self.graph = None
        self.checkpointer = None
        
    async def setup(self):
        await asyncio.gather(
        self.order_agent.init_server(),
        self.product_agent.init_server())


        async def general_chat_node(state: workstate):
            result = await self.base_model.ainvoke([
                SystemMessage(content='you are an helfull ai assitant repond piltiely when asked someting'),
                HumanMessage(content=state["instructions"])
                ])

            return {'results': [result.content]}


        async def route_query(state: ParentState):
                print('entry into router')
                
                tool = 'router'
        
                plan = await self.structured_model.ainvoke([
                    SystemMessage(content= "You are a query router. Do NOT answer the user's question. "
                        "Classify the latest user message (using conversation history for context) into subtasks"
                        "and respond ONLY with a valid JSON object matching this exact schema: "
                        '{"tasks": [{"route": "product_query" | "order_query" | "general_chat", "target_file": null, "instructions": "..."'),*state['messages']
                    
                    ])
                print('schema done')
                #print(plan)
                if not plan.tasks:
                    data = {"tasks": [{"route": "general_chat","tool_called": tool ,"instructions": state["messages"][-1].content}]}
                
                    print('reached general chat')
                    return data

                print('reached tasks return')
                data = {"next_route": [{'route': task.route, "instructions": task.instructions} for task in plan.tasks]}
                return data
                #print(data)
                
              
                
               
            




        async def synthesize_node(state: ParentState) -> dict:
                if len(state["results"]) == 1:
                    return {"final_answer": state["results"][0]}

                combined = "\n\n---\n\n".join(state["results"])
                response = await self.base_model.ainvoke([
                    SystemMessage(content="Combine these sub-agent outputs into one clean, cohesive reply."),
                    HumanMessage(content=f"User Query: {state["results"][-1].content}\n\nSub-agent Outputs:\n{combined}"),
                ])
                return {"messages": [AIMessage(content=response.content)],
                     "final_answer": response.content}


        
        '''
        async  def dispatch_tasks(state: ParentState):
             print('dispatching tasks')
             return [
                  Send(task['route'], {"instructions": task["instructions"]})  for task in state["next_route"]
             ]'''
             

        builder = StateGraph(ParentState)
        builder.add_node('product_query', self.product_agent.run)
        builder.add_node('order_query', self.order_agent.run)
        builder.add_node('general_chat', general_chat_node)
        builder.add_node("synthesize", synthesize_node)
        builder.add_node('router', route_query)
        builder.add_node('harness', self.harness)
        builder.add_node('decider', self.decider)


        builder.add_edge(START, "router")




        '''
        builder.add_conditional_edges(
            "decider",
            dispatch_tasks,
            ['product_query', "order_query", "general_chat"]

        )'''

        # Every worker node feeds into 'synthesize' before ending
        builder.add_edge('harness', 'decider')
        builder.add_edge('router', 'harness')
        builder.add_edge("order_query", "synthesize")
        builder.add_edge("product_query", "synthesize")
        builder.add_edge("general_chat", "synthesize")
    

        builder.add_edge("synthesize", END)
        self.checkpointer = InMemorySaver()
        self.graph = builder.compile(checkpointer=self.checkpointer)




    async def ask(self, query: str, thread_id: str) -> str:
        if not self.graph:
            raise RuntimeError("Call 'await orchestrator.setup()' before calling 'ask()'.")

        tid = str(thread_id)
        config = {"configurable": {"thread_id": thread_id, 'recursion_limit': 6}}



        current_state = await self.graph.aget_state(config)
        input_message = [HumanMessage(content=query)]


        if not current_state.values:
            memory_from_db = load_memory(thread_id=tid)
            if memory_from_db:
                if isinstance(memory_from_db, str):
                    memory = messages_from_dict(json.loads(memory_from_db))
                    input_message = memory + input_message
                else:
                    memory = messages_from_dict(memory_from_db)
                    input_message = memory + input_message
             



             
                      
        try:
            final_state = await asyncio.wait_for(self.graph.ainvoke(
                {"messages": input_message, "results": None, "final_answer": None}, config=config
            ), timeout=25)

            if final_state.get("__interrupt__"):
                return {
                    'approval': "pending",
                    'data' : final_state["__interrupt__"][0].value
                }
        except GraphRecursionError:
            return "I hit my step limit trying to gather everything for this request. Could you ask a more specific question?"
        except asyncio.TimeoutError:
            return "Our system took too long to respond. Please try again in a moment."
        

        print(final_state['results'])
        answer = final_state["final_answer"]
        serialized_answer_text = json.dumps(
            messages_to_dict(final_state['messages'])
        )

        # save_memory updates the row for an existing thread_id and creates it otherwise.
        if load_memory(thread_id=thread_id):
            save_memory(thread_id=thread_id, messages=serialized_answer_text)
        else:
            save_memory(thread_id=thread_id, messages=serialized_answer_text)

        return answer

    

    async def resume(self, permmsion, thread_id):
        config = {"configurable": {"thread_id": thread_id}}
                  
        final_state = await self.graph.ainvoke(Command(resume=permmsion), config=config)


        answer = final_state["final_answer"]
        serialized_answer_text = json.dumps(
                    messages_to_dict(final_state['messages'])
                )
    
                # save_memory updates the row for an existing thread_id and creates it otherwise.
        if load_memory(thread_id=thread_id):
                    save_memory(thread_id=thread_id, messages=serialized_answer_text)
        else:
                    save_memory(thread_id=thread_id, messages=serialized_answer_text)
        
        return answer
    
        





    
         
         
         
        

       
'''        
async def main(query):
    orchestrator = orchestrate()
    await orchestrator.setup()  # Run once on server/app startup

    reply = await orchestrator.ask(query)
    return reply


if __name__ == "__main__":
    asyncio.run(main())'''

























'''
model_1 = ChatGroq(model="openai/gpt-oss-120b")




class subtasks(BaseModel):
    route: Literal['product_query', "order_query", 'general_chat']
    target_file: Optional[str]
    instructions: str

class routingplan(BaseModel):
    tasks: list[subtasks]

routing_model = model_1.with_structured_output(routingplan)

def classfier(query: str):
    subtasked_query = routing_model.ainvoke([
        ('sysetm', "break the user query into provided subtasks"),
        ('user', query)
        
        
        ])

    for task in subtasked_query.tasks:
        if task.route == 'general_chat':
            return 'general_chat'
            




import sys
class main:
    def __init__(self, query: str):
        self.basemodel = ChatGroq(model="openai/gpt-oss-120b")
        self.query = query



#-----------------------------------------------------------------------------------------------
    async def server_runner():
        client = MultiServerMCPClient(servers)

        tools = await client.get_tools()
        model_with_tool_1 = model_1.bind_tools(tools)



#--------------------------------------------------------------------------------------------------------------
        async def llm_bot(self,state: MessagesState):
            response = await model_with_tool_1.ainvoke(state["messages"])
            return {'messages': [response]}


        graph = StateGraph(MessagesState)
        graph.add_node('llm_bot', llm_bot)
        graph.add_node("tools", ToolNode(tools))
        graph.add_edge(START, 'llm_bot')
        graph.add_conditional_edges("llm_bot", tools_condition)
        graph.add_edge("tools", "llm_bot")

        agent = graph.compile()


        response = await agent.ainvoke({
            'messages': [AIMessage(content=" you use the [get_order] tool to fetch the order detials and give it back in a table format. and pass the order id argument as int data type not str"), 
                        HumanMessage(content= self.query)]
        })



        return response['messages'][-1] '''

            
            



