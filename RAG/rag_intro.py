import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
model = "openai/gpt-oss-120b"
client = Groq(api_key=api_key)

# step 1 - knowledge base
knowledge_base={
    "about":"engineer",
    "age":"suraj is 26",
    "networth":"2000" 
}

# step 2 - retrieval
def retrieve_info(question):
    question = question.lower()
    if "who" in question:
        return knowledge_base["about"]
    elif "age" in question:
        return knowledge_base["age"]
    else:
        return None

def ask_llm(question):
    context = retrieve_info(question)
    system_prompt=f"answer in one line only, answer only based on this {context} and do not hallucinate"
    system_message={
        "role":"system",
        "content":system_prompt
    }


    message = {
        "role":"user",
        "content":question
    }

    messages = [system_message,message]
    response = client.chat.completions.create(model=model, messages=messages)
    answer = response.choices[0].message.content
    return answer


question = "what is the age of suraj's wife?"
print(ask_llm(question))