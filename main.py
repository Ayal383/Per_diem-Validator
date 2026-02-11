import pandas as pd
from datetime import datetime

# =============================
# CARGAR ARCHIVOS EXCEL
# =============================

mileaje_df = pd.read_excel("Mileaje rate.xlsx")
perdiem_df = pd.read_excel("OCONUS and OVERSEAS Per Diem Rates Query Results.xlsx")

print("\nCOLUMNAS REALES PERDIEM:")
print(perdiem_df.columns.tolist())


# Convertir fechas
mileaje_df["Effective Date"] = pd.to_datetime(mileaje_df["Effective Date"], errors="coerce")


# =============================
# FUNCION MILLAGE
# =============================

def calcular_millaje():

    # ---- AÑO ----
    while True:
        año_input = input("Ingrese el año del viaje (ej. 2024): ").strip()
        if año_input.isdigit():
            año = int(año_input)
            break
        else:
            print("❌ Ingrese un año válido.")

    # ---- TRANSPORTE ----
    print("\nSeleccione el medio de transporte:")
    print("1. Car")
    print("2. Motorcycle")
    print("3. Airplane")
    print("4. MALT")
    print("5. Other")

    opcion = input("Opción: ").strip()

    columnas = {
        "1": "Car",
        "2": "Motorcycle",
        "3": "Airplane",
        "4": "MALT",
        "5": "Other"
    }

    if opcion not in columnas:
        print("❌ Medio de transporte inválido.")
        return

    transporte = columnas[opcion]

    tarifas_validas = mileaje_df[
        mileaje_df["Effective Date"].dt.year <= año
    ].sort_values("Effective Date", ascending=False)

    if tarifas_validas.empty:
        print("❌ No hay tarifas disponibles para ese año.")
        return

    tarifa = tarifas_validas.iloc[0][transporte]

    print(f"\n✅ Tarifa encontrada para {transporte} en {año}: ${tarifa}")

    # ---- MILLAS ----
    while True:
        millas_input = input("Ingrese el millaje recorrido: ").strip()
        try:
            millas = float(millas_input)
            if millas >= 0:
                break
            else:
                print("❌ Las millas no pueden ser negativas.")
        except ValueError:
            print("❌ Ingrese un número válido.")

    total = millas * tarifa

    print("\n--- RESULTADO MILLAGE ---")
    print(f"Millas: {millas}")
    print(f"Tarifa: ${tarifa}")
    print(f"Total a pagar: ${total:.2f}")

# =============================
# FUNCION PER DIEM
# =============================

def calcular_per_diem():

    # ---- FECHA DEL VIAJE ----
    while True:
        fecha_input = input("Ingrese la fecha del viaje (MM/DD): ").strip()
        try:
            fecha = datetime.strptime(fecha_input, "%m/%d")
            mes_dia = fecha.strftime("%m/%d")
            break
        except ValueError:
            print("❌ Formato inválido. Use MM/DD (ej: 07/15)")

    # ---- SELECTOR DE LOCALIDADES ----
    localidades = sorted(perdiem_df["Locality"].dropna().unique())

    print("\nSeleccione la localidad:")
    for i, loc in enumerate(localidades, 1):
        print(f"{i}. {loc}")

    while True:
        opcion_input = input("Opción: ").strip()
        if opcion_input.isdigit() and 1 <= int(opcion_input) <= len(localidades):
            localidad = localidades[int(opcion_input) - 1]
            break
        else:
            print("❌ Selección inválida.")

    # Filtrar por localidad
    df_local = perdiem_df[perdiem_df["Locality"] == localidad]

    # ---- BUSCAR TEMPORADA CORRECTA ----
    fila_valida = None

    for _, row in df_local.iterrows():
        temporada = row["Seasons (Beg-End)"]
        inicio, fin = temporada.split(" - ")

        if inicio <= fin:
            if inicio <= mes_dia <= fin:
                fila_valida = row
                break
        else:
            # Para temporadas que cruzan año (ej: 12/01 - 06/30)
            if mes_dia >= inicio or mes_dia <= fin:
                fila_valida = row
                break

    if fila_valida is None:
        print("❌ No se encontró temporada válida para esa fecha.")
        return

    lodging = fila_valida["Maximum Lodging"]
    meals = fila_valida["Local Meals"]
    incidental = fila_valida["Local Incidental"]

    meals_diario = meals + incidental

    # ---- DIAS ----
    while True:
        dias_input = input("Ingrese la cantidad de días: ").strip()
        if dias_input.isdigit():
            dias = int(dias_input)
            break
        else:
            print("❌ Ingrese un número válido de días.")

    total_lodging = lodging * dias
    total_meals = meals_diario * dias
    total_perdiem = total_lodging + total_meals

    print("\n--- RESULTADO PER DIEM ---")
    print(f"Localidad: {localidad}")
    print(f"Temporada aplicada: {fila_valida['Seasons (Beg-End)']}")
    print(f"Lodging diario: ${lodging}")
    print(f"Meals + Incidental diario: ${meals_diario}")
    print(f"Días: {dias}")
    print(f"Total Lodging: ${total_lodging}")
    print(f"Total Meals: ${total_meals}")
    print(f"TOTAL PER DIEM: ${total_perdiem}")

# =============================
# MENU PRINCIPAL
# =============================

def main():
    while True:
        print("\n==============================")
        print("  VALIDADOR DE VIATICOS")
        print("==============================")
        print("1. Calcular Millaje")
        print("2. Calcular Per Diem (Meals & Lodging)")
        print("3. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            calcular_millaje()
        elif opcion == "2":
            calcular_per_diem()
        elif opcion == "3":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción inválida.")

if __name__ == "__main__":
    main()

