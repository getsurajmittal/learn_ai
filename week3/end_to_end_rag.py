import os
from groq import Groq
from dotenv import load_dotenv
import numpy as np
from sentence_transformers import SentenceTransformer


load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
groq_model = "openai/gpt-oss-120b"
client = Groq(api_key=api_key)

model = SentenceTransformer("all-MiniLM-L6-v2") #384

# step 1 - knowledge base
documents=[
    "employess receive 24 days of paid leaves in a year",
    "employees work from office on thursdays and fridays",
    "employees receive 3000 per month as a gym fee reimbursement",
    "employees receive 2000 per month for internet bills",
    "employees have a 90 days notice period"
]

document_embeddings = model.encode(documents)

def cosine_similarity(a,b):
    return np.dot(a,b)/(
        np.linalg.norm(a)*np.linalg.norm(b)
    )

def retrieve(query_embedding):
    scores=[]
    for i,document in enumerate(document_embeddings):
        score = cosine_similarity(query_embedding,document)
        scores.append((score,documents[i]))
    scores.sort(reverse=True)
    return scores[0]

query = "how many vacation days do i get?"
query_embedding = model.encode(query)

score,context = retrieve(query_embedding)
# print(score)
# print(context)

def ask_llm(question):
    system_prompt=f"answer in one line only, answer only based on this context in {context} and do not hallucinate"
    system_message={
        "role":"system",
        "content":system_prompt
    }


    message = {
        "role":"user",
        "content":question
    }

    messages = [system_message,message]
    response = client.chat.completions.create(model=groq_model, messages=messages)
    answer = response.choices[0].message.content
    return answer

print(ask_llm(query))