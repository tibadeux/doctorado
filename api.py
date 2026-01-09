from fastapi import FastAPI, Request
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from weaviate.auth import AuthApiKey
from weaviate import connect_to_weaviate_cloud
import weaviate
from sentence_transformers import SentenceTransformer
import os

# 🔐 Configura tus credenciales
WEAVIATE_URL="https://vn7gc8oyrpsqyvnpiufo9a.c0.us-west3.gcp.weaviate.cloud"
WEAVIATE_API_KEY="N3NYVXM1ZGFPNWdjZzdKQl91akh6ejd3UXJNYWhyNHN6dndYSGJUaUN1M09lTGFHOVFqd1RvRzBqNmFvPV92MjAw"

# ✅ Cargar modelo de embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")

# ✅ Inicializar cliente de Weaviate
client = weaviate.connect_to_weaviate_cloud(
    cluster_url=WEAVIATE_URL,
    auth_credentials=AuthApiKey(WEAVIATE_API_KEY),
)
# ✅ Verificar conexión
try:
    client.connect()
except Exception as e:
    raise RuntimeError(f"❌ No se pudo conectar a Weaviate: {e}")

# ✅ Definir app
app = FastAPI(title="Vector Search API")

# 📦 Modelo de entrada
class QueryRequest(BaseModel):
    query: str
    limit: int = 5

# ✅ Ruta de prueba
@app.get("/")
def root():
    return {"message": "✅ API activa"}

# ✅ Ruta principal para consultas
@app.post("/query")
def search_query(req: QueryRequest):
    try:
        vector = model.encode(req.query).tolist()

        response = client.collections.get("TesisTexto").query.near_vector(
            near_vector=vector,
            limit=req.top_k
        )

        results = []
        for o in response.objects:
            results.append({
                "filename": o.properties.get("filename", ""),
                "content": o.properties.get("content", ""),
            })

        return {"results": results}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
