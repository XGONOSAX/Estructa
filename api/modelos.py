from functools import lru_cache
import os, re

class SinModelo(Exception):
    pass

@lru_cache(maxsize=1)
def modelos():
    from google import genai
    with genai.Client(api_key=os.environ["GOOGLE_API_KEY"], http_options={"timeout":6000,"retry_options":{"attempts":1}}) as client:
        nombres = [m.name.removeprefix("models/") for m in client.models.list()
                   if m.name and "generateContent" in (m.supported_actions or [])]
    return ordenar(nombres)

def ordenar(nombres):
    opciones = [n for n in nombres if re.fullmatch(
        r"gemini-(?:[0-9.]+-)?flash(?:-lite)?(?:-latest|-preview(?:-[0-9-]+)?|-[0-9]+)?",n)]
    def prioridad(n):
        v = re.search(r"[0-9]+(?:\.[0-9]+)?",n)
        return ("preview" in n, "lite" not in n, "latest" not in n, -float(v[0]) if v else 0)
    return sorted(set(opciones),key=prioridad)

def ejecutar(consulta):
    fijo=os.getenv("GEMINI_MODEL")
    candidatos=[fijo] if fijo else modelos()
    if not candidatos:
        raise SinModelo()
    for nombre in candidatos[:2]:
        try:
            respuesta=consulta(nombre)
        except Exception as exc:
            if str(getattr(exc,"code","")) not in ("404","503") and not re.search(r"\b(404|503)\b|NOT_FOUND|UNAVAILABLE",str(exc)):
                raise
            if nombre == candidatos[:2][-1]:
                raise
            continue
        return respuesta,nombre
    raise SinModelo()
