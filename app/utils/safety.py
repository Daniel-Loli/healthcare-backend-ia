# app/utils/safety.py
FIRST_AID_DISCLAIMER = (
    "⚠️ Aviso importante: Esta información es solo de primeros auxilios y "
    "no reemplaza la evaluación ni el tratamiento de un profesional de la salud. "
    "Ante cualquier duda o síntoma grave, acude inmediatamente a un centro médico."
)


def apply_safety_guardrails(answer: str) -> str:
    """
    Aplica un mensaje de seguridad al final de la respuesta.
    Aquí podrías agregar más lógica (detectar palabras prohibidas, etc).
    """
    if FIRST_AID_DISCLAIMER not in answer:
        return f"{answer}\n\n{FIRST_AID_DISCLAIMER}"
    return answer
