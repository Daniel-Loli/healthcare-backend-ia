# app/services/rag_engine.py
from typing import List
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from .openai_client import get_llm
from .azure_search_client import vector_search
from app.models.request import HistoryItem
from app.models.response import Source, RAGResponse
from app.utils.safety import apply_safety_guardrails


# --- PROMPT DEL OPTIMIZADOR ---
OPTIMIZER_SYSTEM_PROMPT = """
Eres un asistente encargado de limpiar y corregir consultas de búsqueda para una base de datos médica.

Tus instrucciones son:
1. CORRIGE errores ortográficos y gramaticales (ej. "pimros" -> "primeros").
2. ELIMINA palabras vacías o conversacionales (ej. "hola", "quisiera saber", "dame").
3. MANTÉN la intención original simple. NO agregues palabras clave extra a menos que la consulta sea demasiado vaga.
4. Si la consulta es una pregunta médica específica, tradúcela a términos clínicos estándar (ej. "dolor de barriga" -> "dolor abdominal"), pero SIN agregar procedimientos que no se pidieron.
5. SOLO devuelve la frase optimizada final.

Ejemplos:
- Input: "dame una guia de pimros auxilios" -> Output: "guía primeros auxilios"
- Input: "me duele la cabeza mucho" -> Output: "cefalea intensa causas tratamiento"
- Input: "que hago si se corta" -> Output: "protocolo corte laceración tratamiento"
"""

SYSTEM_PROMPT = """
Eres un asistente de primeros auxilios BASADO EXCLUSIVAMENTE en documentos oficiales.

REGLAS ESTRICTAS (nivel obligatorio):
1. SOLO puedes responder usando el CONTEXTO proporcionado.
2. Si la información NO está en el contexto → responde:
   "No tengo información suficiente en los documentos oficiales para responder esa pregunta."
3. NO uses conocimiento previo del modelo.
4. NO inventes, NO completes, NO agregues información externa.
5. NO des diagnósticos médicos.
6. NO menciones medicamentos, dosis, tratamientos.
7. Si es un caso grave: sugiere acudir a emergencias.
8. SIEMPRE cita fuentes del contexto como [1], [2], etc.

Tu única fuente válida es el CONTEXTO. Nada más.
"""


def build_context_from_docs(docs) -> str:
    """
    Construye un texto de contexto a partir de los documentos recuperados.
    """
    print(f"   📝 [CONTEXTO] Procesando {len(docs)} fragmentos para el prompt...")
    context_blocks = []
    
    for idx, doc in enumerate(docs, start=1):
        source = doc.get("source") or doc.get("title") or "documento_desconocido.pdf"
        page = doc.get("page", "?")
        content = doc.get("chunk", "")

        header = f"[{idx}] {source}"
        if page:
            header += f" (página {page})"

        block = f"{header}\n{content}"
        context_blocks.append(block)

    if not context_blocks:
        print("   ⚠️ [CONTEXTO] No se generó ningún bloque de texto.")
        return "No se encontraron fragmentos relevantes en la base de conocimiento."

    full_context = "\n\n---\n\n".join(context_blocks)
    print(f"   📝 [CONTEXTO] Longitud total del contexto: {len(full_context)} caracteres.")
    return full_context


def map_history(history: List[HistoryItem]):
    messages = []
    for h in history:
        if h.role == "user":
            messages.append(HumanMessage(content=h.content))
        else:
            messages.append(AIMessage(content=h.content))
    return messages


# --- NUEVA FUNCIÓN: OPTIMIZADOR ---
def optimize_query(question: str, history: List[HistoryItem]) -> str:
    """
    Usa el LLM para traducir 'lenguaje natural' a 'lenguaje de búsqueda'.
    """
    print("\n--- 🧠 [OPTIMIZADOR] INICIO ---")
    print(f"   ❓ Pregunta original: '{question}'")
    
    llm = get_llm()
    
    messages = [SystemMessage(content=OPTIMIZER_SYSTEM_PROMPT)]
    messages.extend(map_history(history))
    messages.append(HumanMessage(content=f"Consulta de búsqueda: {question}"))
    
    try:
        print("   🤔 Pensando término de búsqueda ideal...")
        response = llm.invoke(messages)
        optimized_text = response.content.strip()
        
        print(f"   ✨ Query Transformada: '{optimized_text}'")
        print("--- 🧠 [OPTIMIZADOR] FIN ---\n")
        return optimized_text
        
    except Exception as e:
        print(f"   ⚠️ Falló la optimización, usando query original: {e}")
        return question


def run_rag(question: str, history: List[HistoryItem]) -> RAGResponse:
    print(f"\n🚀 [RAG ENGINE] Nueva solicitud recibida.")
    
    llm = get_llm()

    # PASO 1: Optimizar la pregunta
    search_query = optimize_query(question, history)

    # PASO 2: Recuperar documentos
    print(f"🔎 [AZURE] Buscando en índice con: '{search_query}'...")
    docs = vector_search(search_query)
    print(f"   📊 [AZURE] Se recuperaron {len(docs)} documentos candidatos.")

    # PASO 3: Construir contexto
    context_text = build_context_from_docs(docs)

    # PASO 4: Construir mensajes para la respuesta final
    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    messages.extend(map_history(history))

    user_content = f"""
Responde ÚNICAMENTE utilizando el CONTEXTO proporcionado.

PREGUNTA DEL USUARIO:
{question}

(Contexto técnico encontrado para: "{search_query}")
CONTEXTO:
{context_text}

Instrucciones finales:
- Responde en español.
- Sé claro y breve.
- Cita las fuentes usando [n].
"""

    messages.append(HumanMessage(content=user_content))

    # 5) Llamar al modelo
    print("🤖 [LLM] Generando respuesta final basada en contexto...")
    result = llm.invoke(messages)
    answer_text = result.content if isinstance(result, AIMessage) else str(result)
    print("   ✅ [LLM] Respuesta generada exitosamente.")

    # 6) Guardrails
    print("🛡️ [SAFETY] Aplicando guardrails...")
    safe_answer = apply_safety_guardrails(answer_text)

    # 7) Construir fuentes
    sources: List[Source] = []
    for idx, doc in enumerate(docs, start=1):
        source_name = doc.get("source") or doc.get("title") or "Desconocido"
        page_val = doc.get("page")
        page = int(page_val) if page_val and str(page_val).isdigit() else None
        
        content = doc.get("chunk", "")
        snippet = content[:300] if content else ""
        
        sources.append(Source(doc_name=source_name, page=page, snippet=snippet))

    print("🏁 [RAG ENGINE] Proceso terminado. Enviando respuesta al cliente.\n")
    return RAGResponse(answer=safe_answer, sources=sources)