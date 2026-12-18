"""Primera herramienta de Jarvis. Las medidas deben ser positivas."""
from math import isfinite

def calcular_concreto(area_m2: float, espesor_cm: float) -> float:
    """Calcula el volumen teórico de una losa maciza uniforme en m³."""
    if not all(isfinite(x) and x > 0 for x in (area_m2, espesor_cm)):
        raise ValueError("Ingresa medidas positivas y finitas.")
    return area_m2 * (espesor_cm / 100)

if __name__ == "__main__":
    print("ESTRUCTA | Concreto para una losa maciza")
    try:
        area = float(input("Área en m²: ").replace(",", "."))
        espesor = float(input("Espesor en cm: ").replace(",", "."))
        volumen = calcular_concreto(area, espesor)
        print(f"{area:g} m² × {espesor/100:g} m = {volumen:g} m³ de concreto (sin desperdicio)")
    except ValueError:
        print("Ingresa números positivos y finitos.")
