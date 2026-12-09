import os
from groq import Groq
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance,VectorParams,PointStruct

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_CLUSTER = os.getenv("QDRANT_CLUSTER_ENDPOINT")

# connecting to qdrant
client = QdrantClient(
    url=QDRANT_CLUSTER,
    api_key=QDRANT_API_KEY
)

COLLECTION_NAME = "knowledge"
EMBEDDING_SIZE = 384

if client.collection_exists(COLLECTION_NAME):
    print("deleting existing collection")
    client.delete_collection(COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(
        size=EMBEDDING_SIZE,
        distance=Distance.COSINE
    ),
)

with open("knowledge.txt", "r", encoding="utf-8") as file:
    documents=[
        line.strip() for line in file if line.strip()
    ]

model = SentenceTransformer("all-MiniLM-L6-v2") #384
embeddings = model.encode(documents)

# push to qdrant
points=[]
for i,embedding in enumerate(embeddings):
    point = PointStruct(
        id=i+1,
        vector=embedding.tolist(),
        payload={"text":documents[i]}
    )
    points.append(point)

client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)

def search(query,top_k=3):
    query_vector = model.encode(query).tolist()

    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True
    ).points

    return result

query = "how many vacation days do i get"
results = search(query)

for result in results:
    print(f"search result for query: {query}\n")
    print(f"score:{result.score}")
    print(f"payload:{result.payload["text"]}")