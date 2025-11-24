# 🧠 HealthCare RAG Engine - Microservicio de IA

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-High_Performance-005571?logo=fastapi)
![LangChain](https://img.shields.io/badge/LangChain-Orchestration-1C3C3C?logo=langchain)
![Azure AI Search](https://img.shields.io/badge/Azure%20AI%20Search-Hybrid-0078D4?logo=microsoftazure)

Este es el **Motor de Inteligencia Artificial** del ecosistema HealthCare. Es una API de alto rendimiento construida con **FastAPI** y **LangChain** que implementa un pipeline RAG (Retrieval-Augmented Generation) avanzado para responder consultas médicas basándose exclusivamente en documentos oficiales indexados.

## ⚙️ Arquitectura del Pipeline RAG

A diferencia de un RAG simple, este motor implementa un flujo de 5 etapas definido en `rag_engine.py`:

1.  **🧠 Optimización de Consulta (Query Rewriting):**
    * Antes de buscar, un LLM analiza la pregunta del usuario para corregir ortografía y traducirla a terminología médica clínica (ej: *"me duele la panza"* → *"dolor abdominal causas"*).
2.  **🔎 Búsqueda Híbrida (Vectorial + Semántica):**
    * Utiliza `AzureKeyCredential` y `SearchClient` para realizar una búsqueda vectorial (`text_vector`) combinada con búsqueda de palabras clave, asegurando la máxima relevancia.
3.  **📝 Construcción de Contexto:**
    * Ensambla los fragmentos recuperados citando explícitamente la fuente y número de página.
4.  **🤖 Generación Controlada (Hallucination Guard):**
    * El `SYSTEM_PROMPT` instruye estrictamente al modelo a responder **solo** con la información encontrada, prohibiendo inventar datos o diagnósticos médicos.
5.  **🛡️ Guardrails de Seguridad:**
    * Aplica un disclaimer médico automático (`safety.py`) a todas las respuestas salientes.

## 🛠️ Stack Tecnológico

* **Framework:** FastAPI (Asíncrono)
* **Orquestación:** LangChain Core & LangChain OpenAI
* **Base de Datos Vectorial:** Azure AI Search (Índices con Embeddings)
* **Modelos LLM:**
    * *Chat:* Azure OpenAI GPT-3.5
    * *Embeddings:* Azure OpenAI Embeddings (`text-embedding-ada-002`)
* **Validación:** Pydantic (Modelos estrictos para Request/Response)

## 📂 Estructura del Proyecto

La estructura sigue una separación limpia de responsabilidades:

```text
HEALTHCARE-BACKEND-IA/
├── .venv/                     # Entorno virtual
├── app/
│   ├── models/                # Esquemas Pydantic
│   │   ├── request.py         # Modelo RAGRequest (pregunta + historial)
│   │   └── response.py        # Modelo RAGResponse (respuesta + fuentes)
│   ├── services/              # Lógica de conexión externa
│   │   ├── azure_search_client.py  # Cliente de búsqueda híbrida
│   │   ├── openai_client.py        # Configuración de AzureChatOpenAI
│   │   └── rag_engine.py           # Orquestador principal del flujo
│   ├── utils/
│   │   └── safety.py          # Inyección de disclaimers de seguridad
│   └── main.py                # Endpoints de FastAPI y config CORS
├── .env                       # Credenciales (Azure, OpenAI, Endpoints backend negocio - Express)
├── .gitignore                 # Exclusiones de Git
└── requirements.txt           # Dependencias (fastapi, langchain, azure-search, etc.)
