# Estructa | Materiales de construcción
Proyecto académico de una tienda ficticia de Lima. Precios en soles con IGV. El inventario es de referencia y las cotizaciones no reservan productos.

## Ejecución local
Con Python 3.12, instala las dependencias con `python -m pip install -r requirements.txt`. Ejecuta `python iniciar.py` en un equipo con Tk. Introduce una clave de Google AI Studio en la ventana local. Abre http://127.0.0.1:8766 y conserva la terminal abierta. La clave dura una sesión. El lanzador Iniciar.cmd está adaptado al equipo de desarrollo.

## Arquitectura
La web en public envía cada consulta independiente a POST /api/chat. LangChain y Gemini seleccionan funciones Python. producto consulta el catálogo, concreto calcula el volumen de una losa maciza y cotizar valida cantidades y calcula subtotales por artículo. manual busca coincidencias textuales en las páginas extraídas del PDF y aporta hasta dos páginas al modelo. Esta recuperación léxica no usa Pinecone. Las etiquetas del chat provienen de las llamadas efectivas del agente.

Para regenerar el PDF, catálogo e índice instala reportlab y pypdf y ejecuta python manual.py desde la raíz. Edita los datos en manual.py antes de regenerar.

## Vercel
Importa la raíz del repositorio con el preset Other, sirve public y configura GOOGLE_API_KEY como secreto del servidor. GEMINI_MODEL es opcional. Sin clave hay ejemplos locales por reglas que no validan la IA. No incluyas claves en el repositorio. Verifica las cuotas del proyecto antes de compartir el enlace.

## Pruebas en la web publicada
- Consulta acero de 1/2 pulgada. Debe indicar S/ 37.80 y 320 barras.
- Losa maciza de 120 m² por 20 cm. Resultado teórico de 24 m³.
- Cotiza 30 bolsas de cemento tipo I y 15 barras de 3/8. Total de S/ 1,296.00 sin flete.
- Consulta la devolución de cemento y contrasta los siete días calendario con la página 18 de public/manual.pdf.
- Prueba un pedido de 211 bolsas de cemento tipo I. La disponibilidad es 210.
