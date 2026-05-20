import os
import json
from dotenv import load_dotenv
from groq import Groq
from tavily import TavilyClient

load_dotenv()

client = Groq (api_key=os.getenv("GROQ_API_KEY"))
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# Tool search
def search_internet(query):
    hasil = tavily.search(query=query, max_results=3)
    ringkasan = ""
    for r in hasil["results"]:
        ringkasan += f"- {r['title']}: {r['content']}\n"
    return ringkasan

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_internet",
            "description": "Gunakan ini untuk mencari informasi terbaru di internet",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Kata kunci yang ingin dicari"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

messages = [
    {
        "role": "system",
        "content": """Kamu adalah research agent yang handal.
        Tugasmu adalah membantu user mencari dan merangkum informasi dari internet.
        Selalu gunakan tool search_internet untuk mencari informasi terbaru.
        Setelah dapat hasil, rangkum dengan jelas dan terstruktur dalam bahasa Indonesia."""
    }
]

print("Research Agent siap! Ketik 'keluar' untuk berhenti.")
print("Tanya apa saja — agent akan search internet dan rangkum hasilnya.\n")

while True:
    user_input = input("Kamu: ")
    
    if user_input.lower() == "keluar":
        print("Sampai jumpa!")
        break
    
    messages.append({"role": "user", "content": user_input})
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=messages,
        tools=tools,
        tool_choice="required"
    )
    
    reply = response.choices[0].message
    
    if reply.tool_calls:
        tool_call = reply.tool_calls[0]
        args = json.loads(tool_call.function.arguments)
        
        print(f"[Agent sedang search: '{args['query']}' ...]\n")
        
        hasil_search = search_internet(args["query"])
        
        messages.append({"role": "assistant", "tool_calls": reply.tool_calls})
        messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": hasil_search})
        
        final = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages
        )
        
        jawaban = final.choices[0].message.content
        messages.append({"role": "assistant", "content": jawaban})
        print(f"Agent: {jawaban}\n")
    else:
        messages.append({"role": "assistant", "content": reply.content})
        print(f"Agent: {reply.content}\n")