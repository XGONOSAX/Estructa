from functools import lru_cache
import json, os, re, unicodedata
from pathlib import Path
from http.server import BaseHTTPRequestHandler
from calculadora import calcular_concreto
root=Path(__file__).resolve().parents[1]
catalogo=json.loads((root/'public/productos.json').read_text(encoding='utf8'))
docs=json.loads((root/'indice.json').read_text(encoding='utf8'))

def producto(codigo:int):
    """Consulta precio y stock por número de producto del catálogo."""
    return next((p for p in catalogo if p['id']==codigo),{'error':'Código inexistente'})

def cotizar(codigo:int,cantidad:int):
    """Calcula el total con IGV, sin flete, para un producto."""
    p=producto(codigo)
    if 'error' in p or not 1<=cantidad<=p['stock']:
        return 'Revisa el código o la cantidad disponible.'
    return f"{cantidad} x {p['nombre']} a S/ {p['precio']:.2f} = S/ {cantidad*p['precio']:.2f} con IGV, sin flete. Vigencia 48 horas."

def concreto(area_m2:float,espesor_cm:float):
    """Calcula el volumen de concreto de una losa maciza uniforme."""
    return f'{calcular_concreto(area_m2,espesor_cm):g} m³ sin desperdicio.'

def palabras(s):
    s=unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
    return {w[:5] for w in re.findall('[a-z]{3,}',s) if w not in 'que para del los una las como con por puedo hay cuanto tiene'.split()}

def manual(consulta:str):
    """Recupera fragmentos del manual con página mediante búsqueda léxica."""
    q=palabras(consulta)
    def score(i):
        lines=docs[i].splitlines()
        return len(q & palabras(docs[i]))+3*len(q & palabras(' '.join(lines[3:4])))
    return '\n'.join(f'Página {i+1}: {docs[i]}' for i in sorted(range(len(docs)),key=score,reverse=True)[:2] if score(i)) or 'Sin coincidencias'

def responder(m, usadas=None):
    if not os.getenv('GOOGLE_API_KEY'):
        if 'devol' in m.lower() or 'devolu' in m.lower():
            return manual(m).split('Página ',2)[1].strip().join(['Página ',''])
        nums=re.findall(r'\d+(?:[.,]\d+)?',m)
        if 'losa' in m.lower() and len(nums)==2:
            return concreto(*(float(x.replace(',','.')) for x in nums))
        if 'cemento' in m.lower() and 'tipo i' in m.lower() and 'tipo ii' not in m.lower():
            if 'cotiza' in m.lower() and len(nums)==1 and nums[0].isdigit():
                return cotizar(1,int(nums[0]))
            p=producto(1)
            return f"Cemento tipo I a S/ {p['precio']:.2f} por bolsa. Stock de {p['stock']} bolsas."
        return 'Prueba los ejemplos de arriba. La conversación libre requiere conectar Gemini.'
    from api.modelos import ejecutar
    texto,nombre=ejecutar(lambda nombre: consultar(m,nombre,usadas))
    return texto

@lru_cache(maxsize=3)
def crear_agente(nombre):
    from langchain.agents import create_agent
    from langchain_google_genai import ChatGoogleGenerativeAI
    model=ChatGoogleGenerativeAI(model=nombre,timeout=14,max_retries=1)
    names={p['id']:p['nombre'] for p in catalogo}
    return create_agent(model,tools=[producto,cotizar,concreto,manual],system_prompt=f"""Eres Jarvis de Estructa, tienda ficticia peruana. Responde en español en texto plano sin Markdown. Da el resultado primero. Llama a las herramientas independientes en paralelo en un solo turno.
    Catálogo por código {names}. Para precios y stock usa producto, para presupuestos cotizar por artículo y para losas macizas concreto. Solicita datos ambiguos.
    Para políticas e información técnica usa manual con términos de búsqueda específicos y cita página y frase literal relevante. No inventes datos ni confirmes pedidos. No solicites datos privados.""")

def consultar(m,nombre,usadas=None):
    agent=crear_agente(nombre)
    from time import perf_counter
    from langchain_core.callbacks import BaseCallbackHandler
    class Tiempos(BaseCallbackHandler):
        def on_chat_model_start(self,*args,**kwargs):
            self.inicio=perf_counter()
            print(f"Jarvis | Consultando {nombre}",flush=True)
        def on_llm_end(self,*args,**kwargs):
            print(f"Jarvis | Respuesta del modelo en {perf_counter()-self.inicio:.1f} s",flush=True)
        def on_tool_start(self,serialized,*args,**kwargs):
            print("Jarvis | Herramienta",serialized.get("name"),flush=True)
    msg=agent.invoke({'messages':[{'role':'user','content':m}]},config={'recursion_limit':10,'callbacks':[Tiempos()]})['messages']
    if usadas is not None:
        for paso in msg:
            if paso.type=='tool' and paso.name in ('producto','cotizar','concreto','manual') and paso.name not in usadas:
                usadas.append(paso.name)
    msg=msg[-1]
    return msg.text

# Solo se reutilizan preguntas públicas con datos estáticos del catálogo y PDF.
EJEMPLOS=('Stock de cemento tipo I','Cotiza 50 bolsas de cemento tipo I',
          'Losa de 80 m² y 15 cm','¿Puedo devolver cemento?')

@lru_cache(maxsize=4)
def ejemplo(m):
    acciones=[]
    texto=responder(m,acciones)
    return texto,tuple(acciones)

def diagnostico(exc):
    from api.modelos import SinModelo
    if isinstance(exc,SinModelo):
        return "No se encontró un modelo Flash compatible con esta cuenta."
    causas=[]
    while exc is not None and len(causas)<5:
        causas.append(f"{type(exc).__name__} {getattr(exc,'code','')} {exc}".lower())
        exc=exc.__cause__ or exc.__context__
    detalle=' '.join(causas)
    for patron,aviso in [
        (r'api_key_invalid|api key not valid|\b401\b','Google rechazó la clave. Revisa la clave de Estructa.'),
        (r'\b429\b|resource_exhausted','Gemini alcanzó el límite de consultas. Revisa la cuota en AI Studio.'),
        (r'\b403\b|permission_denied','Google denegó el acceso. Revisa los permisos del proyecto.'),
        (r'\b404\b|not_found','El modelo solicitado no está disponible.'),
        (r'timeout|timed out|deadline_exceeded|\b504\b','Gemini tardó demasiado. Inténtalo de nuevo.'),
        (r'\b50[023]\b|unavailable','El servicio de Gemini no está disponible temporalmente. Vuelve a intentar.'),
        (r'\b400\b|invalid_argument','Google rechazó el formato de la consulta. Prueba una pregunta más breve.'),
        (r'connecterror|connectionerror','No se pudo conectar con Google. Revisa la conexión a internet.')]:
        if re.search(patron,detalle):
            return aviso
    return 'No se pudo obtener respuesta de Gemini. Vuelve a intentar en unos momentos.'

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        usadas=[]
        reutilizada=False
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=4096: raise ValueError()
            m=json.loads(self.rfile.read(size))['mensaje']
            if not isinstance(m,str) or not 0<len(m.strip())<=500: raise ValueError()
        except (ValueError,KeyError,TypeError):
            status,result=400,'Revisa los datos de tu consulta.'
        else:
            try:
                if os.getenv('GOOGLE_API_KEY') and m in EJEMPLOS:
                    hits=ejemplo.cache_info().hits
                    result,acciones=ejemplo(m)
                    reutilizada=ejemplo.cache_info().hits>hits
                    usadas.extend(acciones)
                else:
                    result=responder(m,usadas)
                status=200
            except Exception as exc:
                status,result=503,diagnostico(exc)
                print(type(exc).__name__,result,flush=True)
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.end_headers()
        self.wfile.write(json.dumps(dict(texto=result,reutilizada=reutilizada,herramientas=usadas,demo=not bool(os.getenv('GOOGLE_API_KEY')))).encode())

