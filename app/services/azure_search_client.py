# app/services/azure_search_client.py

import os
from dotenv import load_dotenv
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from .openai_client import get_embeddings

load_dotenv()

print("\n=== CLIENTE OFICIAL DE AZURE SEARCH ACTIVADO ===")

SEARCH_ENDPOINT = os.getenv("AZURE_SEARCH_ENDPOINT")
SEARCH_INDEX = os.getenv("AZURE_SEARCH_INDEX_NAME")
SEARCH_KEY = os.getenv("AZURE_SEARCH_API_KEY")


if not all([SEARCH_ENDPOINT, SEARCH_INDEX, SEARCH_KEY]):
    raise ValueError("❌ Faltan credenciales en el archivo .env")

# Cliente
search_client = SearchClient(
    endpoint=SEARCH_ENDPOINT,
    index_name=SEARCH_INDEX,
    credential=AzureKeyCredential(SEARCH_KEY)
)

embeddings = get_embeddings()

def vector_search(query: str, k: int = 5):
    """
    Búsqueda Híbrida optimizada para tu índice.
    Campos según tu imagen: 'chunk', 'title', 'text_vector'
    """
    print(f"\n🔎 Buscando: '{query}' en índice: {SEARCH_INDEX}")
    
    try:
        # 1. Generar Vector (Embedding)
        vector = embeddings.embed_query(query)
        print(f"✅ Vector generado (longitud: {len(vector)})")

        # 2. Ejecutar Búsqueda Híbrida (Texto + Vector)
        # Usamos search_text=query para que si el vector falla, busque por palabras clave en 'chunk'
        results = search_client.search(
            search_text=query,  
            vector_queries=[{
                "kind": "vector",
                "vector": vector,
                "k": k,
                "fields": "text_vector"  
            }],
            select=["chunk", "title"],  
            top=k
        )

        # 3. Procesar resultados
        results_list = list(results)
        print(f"📊 Documentos encontrados: {len(results_list)}")
        
        if len(results_list) > 0:
            print(f"   Primer resultado: {results_list[0].get('title', 'Sin título')}")
        else:
            print("⚠️  Azure devolvió 0 resultados. Revisa si el documento indexado contiene esa información.")

        return results_list

    except Exception as e:
        print(f"❌ Error CRÍTICO buscando en Azure: {e}")
        return []