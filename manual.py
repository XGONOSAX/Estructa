from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
from pypdf import PdfReader
import json
from pathlib import Path
out=Path('public')
data="""Cemento Portland tipo I|bolsa de 42.5 kg|31.90|210|Uso general. Verifica que el proyecto admita cemento tipo I antes de solicitarlo. Mantén los sacos sobre tarimas, lejos de filtraciones. Separa los que presenten terrones endurecidos.
Cemento tipo V|bolsa de 42.5 kg|39.50|85|Para especificaciones que exigen alta resistencia a sulfatos. Confirma el tipo con el responsable del diseño y revisa el lote impreso. No intercambies tipos de cemento sin aprobación.
Acero corrugado 1/2|barra de 9 m|37.80|320|Barra de refuerzo de grado 60. Para comparar ofertas verifica longitud, grado y diámetro. Solicita el certificado de colada antes del despacho y coteja las marcas al recibir.
Acero corrugado 3/8|barra de 9 m|22.60|420|Se comercializa por barra completa. Para 45 metros lineales sin cortes ni traslapes se requieren cinco barras. Consulta el despiece del plano para calcular la cantidad real.
Arena gruesa|m³|78|45|Venta por volumen suelto. Confirma procedencia y granulometría según la especificación. Prepara un área limpia de descarga y evita mezclar la arena con tierra o residuos.
Piedra chancada 1/2|m³|95|36|Agregado grueso. Confirma el tamaño máximo con el diseño de mezcla. Un metro cúbico de piedra suelta no equivale a un metro cúbico de concreto terminado.
Ladrillo King Kong|unidad|1.45|4200|Pieza de arcilla de 18 huecos. Revisa dimensiones y ficha del fabricante antes de calcular el rendimiento. El nombre comercial por sí solo no acredita uso estructural.
Ladrillo de techo 15 cm|unidad|3.20|930|Unidad de aligeramiento. Verifica la altura en planos y separa las piezas rotas al recibir. La calculadora de losa maciza no descuenta estos vacíos.
Alambre recocido N° 16|kg|6.90|115|Para amarres de armaduras. Se despacha por kilogramo y no por rollo. Si el pedido indica rollos, confirma el peso de cada uno para poder cotizar.
Clavos de 3 pulgadas|kg|7.50|66|Para trabajos de carpintería y encofrado según diseño. Indica la longitud en pulgadas y la cantidad en kilos. Almacena en un envase seco y cerrado.
Triplay fenólico 18 mm|plancha|129|48|Formato de 1.22 por 2.44 m. Cada cara cubre 2.9768 m² antes de cortes. Conserva las planchas en posición horizontal sobre apoyos nivelados y protege sus cantos.
Tubo PVC de 4 pulgadas|tubo de 3 m|34.90|95|Línea de desagüe. No se ofrece para agua a presión. Confirma compatibilidad con los accesorios y descuenta el empalme útil al estimar la longitud instalada."""
items=[]
pages=[]
for i,line in enumerate(data.splitlines(),1):
    n,u,p,s,d=line.split('|')
    items.append(dict(id=i,nombre=n,unidad=u,precio=float(p),stock=int(s)))
    pages.append((n,'Presentación',f'Código E{i:02}. Venta por {u}. Precio de referencia con IGV incluido S/ {float(p):.2f}. Inventario inicial de {s} unidades de venta.','Antes de comprar',d))
pages.extend(tuple(x.split('|')) for x in """Horario de atención|Mostrador de Lima|Atendemos de lunes a viernes de 8 a 18 horas y los sábados de 8 a 13 horas. Domingos y feriados no hay despacho.|Consultas digitales|El chat permite consultar el catálogo a cualquier hora. Las solicitudes que requieren revisión humana se atienden el siguiente día hábil.
Cobertura de reparto|Lima Metropolitana|El reparto regular cubre Lima Cercado, Breña y Jesús María. Otros distritos requieren evaluación de ruta. No hacemos envíos a provincias.|Datos necesarios|Indica distrito, referencia de acceso y volumen de compra. No compartas documentos personales por el chat.
Costo de transporte|Tarifa regular|Para pedidos de hasta 500 kg dentro de la cobertura regular el flete cuesta S/ 45 por viaje. Se paga aparte de los materiales.|Cargas especiales|Barras de nueve metros, agregados a granel y cargas mayores necesitan evaluación de vehículo. Diez bolsas de 42.5 kg suman 425 kg.
Programación de entregas|Plazo de coordinación|Las compras confirmadas antes del mediodía se programan en 24 a 48 horas hábiles según disponibilidad. El plazo empieza con la validación del pago.|Cambio de fecha|Solicita reprogramación con 12 horas de anticipación. Si el vehículo ya partió se evalúa un nuevo flete.
Recepción en obra|Control de entrega|Compara la guía con el pedido antes de firmar. Revisa cantidades, medidas y estado del embalaje. Registra en la guía las diferencias observadas.|Descarga|La tarifa regular incluye entrega a pie de vehículo. El cliente coordina personal para trasladar el material al interior de la obra.
Devolución de cemento|Plazo y requisitos|Puedes solicitar la devolución de cemento dentro de los 7 días calendario posteriores a la entrega. Presenta el comprobante y conserva las bolsas cerradas, secas y con lote legible.|Evaluación|El almacén revisa cada bolsa antes de aprobar la devolución voluntaria. No acepta sacos abiertos o endurecidos por almacenamiento inadecuado. Los reclamos por defectos se tramitan por separado.
Cambios de materiales|Productos sin uso|Para acero sin cortar, tubos completos y planchas intactas puedes solicitar cambio dentro de 10 días calendario con comprobante.|Excepciones|No hay cambios voluntarios de agregados ya descargados o material cortado a medida. Esto no limita los derechos por falta de conformidad.
Reclamos por daños|Evidencias|Conserva el comprobante, código del producto y fotos del daño. Para agilizar la inspección se recomienda avisar durante las primeras 24 horas.|Seguimiento|El asesor entrega un número de caso tras registrar el reclamo. La recomendación de aviso temprano no reduce los plazos legales.
Vigencia de cotizaciones|Precio referencial|La cotización tiene vigencia de 48 horas desde su emisión. Los importes incluyen IGV y excluyen flete. La disponibilidad se confirma antes del pago.|Ejemplo de cálculo|Para tres unidades a S/ 31.90 el subtotal es S/ 95.70. Si cambia la cantidad, genera una nueva cotización. Cotizar no reserva inventario.
Pagos y comprobantes|Validación|La tienda admite pago en caja o transferencia validada por un asesor. El asistente no procesa pagos ni solicita números de tarjeta, claves o códigos de verificación.|Facturación|Solicita boleta o factura antes de pagar en caja. Para factura presenta los datos fiscales directamente al asesor.
Retiro en almacén|Coordinación|El retiro es gratuito previa confirmación del almacén. Reserva una franja de 30 minutos dentro del horario de atención y lleva el comprobante.|Transporte seguro|Informa si retirarás barras largas. El responsable de despacho puede suspender la carga si el vehículo carece de soportes o sujeción adecuada.
Cálculo de losas macizas|Unidades|Multiplica el área en metros cuadrados por el espesor en centímetros dividido entre cien. Para 80 m² y 15 cm se obtienen 12 m³ de concreto teórico.|Alcance|El cálculo supone espesor uniforme y no incluye desperdicio, vigas ni huecos. No sirve para dimensionar elementos ni determinar la resistencia del concreto.
Reservas y disponibilidad|Confirmación|El catálogo muestra existencias de referencia. Solo el asesor de almacén puede confirmar una reserva de 24 horas tras verificar el inventario físico.|Faltantes|Si falta material, puedes solicitar entrega parcial o esperar reposición. No se sustituye un diámetro o tipo de producto sin autorización.""".splitlines())
(out/'productos.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
pdf=out/'manual.pdf'
c=Canvas(str(pdf),pagesize=(595,842))
c.setTitle('Estructa | Guía de compra y atención')
(out/'temas.json').write_text(json.dumps([x[0] for x in pages],ensure_ascii=False),encoding='utf8')
def label(x,y,t,size=13,color='#173539',font='Helvetica'):
    c.setFillColor(color); c.setFont(font,size); c.drawString(x,y,t)
def block(x,y,w,h,color):
    c.setFillColor(color); c.roundRect(x,y,w,h,10,fill=1,stroke=0)
def parrafo(text,y):
    lines=simpleSplit(text,'Helvetica',14,451)
    assert len(lines)<=6
    for j,l in enumerate(lines):
        label(71,y-j*21,l,14)
for i,(title,a,b,d,e) in enumerate(pages,1):
    key='p'+str(i)
    c.bookmarkPage(key)
    c.addOutlineEntry(f'{i:02}  {title}',key)
    c.setFillColor('#f6f5ef'); c.rect(0,0,595,842,fill=1,stroke=0)
    c.setFillColor('#123b3b'); c.rect(0,641,595,201,fill=1,stroke=0)
    label(44,792,'ESTRUCTA    /    GUÍA DE COMPRA',13,'#ffffff','Helvetica-Bold')
    label(502,792,f'{i:02} / 25',12,'#c7e6df')
    label(44,729,'CATÁLOGO' if i<=12 else 'ATENCIÓN Y SERVICIOS',11,'#b1dfce','Helvetica-Bold')
    label(44,682,title,26,'#ffffff','Helvetica-Bold')
    if i<=12:
        item=items[i-1]
        block(44,435,507,169,'#ffffff')
        label(71,564,'Presentación',16,'#087369','Helvetica-Bold')
        label(71,533,'Código E%02d   /   Venta por %s'%(i,item['unidad']),14)
        label(71,488,'PRECIO CON IGV',10,'#087369','Helvetica-Bold')
        label(305,488,'STOCK INICIAL',10,'#087369','Helvetica-Bold')
        label(71,458,"S/ %.2f"%item["precio"],21,'#173539','Helvetica-Bold')
        label(305,458,str(item['stock']),21,'#173539','Helvetica-Bold')
    else:
        block(44,403,507,201,'#ffffff')
        label(71,565,a,18,'#087369','Helvetica-Bold')
        parrafo(b,529)
    block(44,180,507,201,'#e3efe9')
    label(71,341,d,18,'#087369','Helvetica-Bold')
    parrafo(e,305)
    label(44,123,'IR A',10,'#087369','Helvetica-Bold')
    for x,j,t in [(44,1,'Materiales'),(196,13,'Atención'),(335,18,'Devoluciones'),(478,24,'Cálculo')]:
        label(x,95,t,12,'#173539','Helvetica-Bold')
        c.linkRect('', 'p'+str(j),(x,90,x+100,113),relative=0,thickness=0)
    label(44,42,'Empresa ficticia    /    Proyecto académico',10)
    label(464,42,f'Página {i} de 25',10)
    c.showPage()
c.save()
docs=[p.extract_text().split('\nIR A')[0].strip() for p in PdfReader(pdf).pages]
assert len(docs)==25 and '7 días' in docs[17]
Path('indice.json').write_text(json.dumps(docs,ensure_ascii=False),encoding='utf8')
