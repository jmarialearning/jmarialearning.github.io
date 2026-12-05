from pathlib import Path
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd
import requests

URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_SERIE/IPC290750"
DIRECTORIO_OUT = Path(__file__).resolve().parent / "out"


def normalizar(texto):
    """Pasa a minúsculas y elimina tildes para facilitar la detección."""
    texto = texto.lower().strip()
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


def detectar_frecuencia(consulta):
    texto = normalizar(consulta)

    if "ipc" not in texto and "precios" not in texto:
        return None

    if any(palabra in texto for palabra in ("trim", "trimestre", "trimestral")):
        return "trimestral"

    if any(palabra in texto for palabra in ("anual", "ano", "anos", "year")):
        return "anual"

    if any(palabra in texto for palabra in ("mensual", "mes", "meses")):
        return "mensual"

    return None


def descargar_ipc_mensual():
    respuesta = requests.get(
        URL,
        params={"nult": 120, "tip": "A"},
        timeout=30
    )
    respuesta.raise_for_status()

    contenido = respuesta.json()

    if not isinstance(contenido, dict) or "Data" not in contenido:
        raise ValueError(
            "La respuesta del INE no tiene la estructura esperada. "
            f"Tipo: {type(contenido).__name__}; "
            f"contenido: {str(contenido)[:500]}"
        )

    df = pd.DataFrame(contenido["Data"])

    if df.empty:
        raise ValueError("La API no devolvió observaciones.")

    if "Fecha" not in df.columns or "Valor" not in df.columns:
        raise ValueError(
            "Faltan las columnas Fecha o Valor. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    df["Fecha"] = pd.to_datetime(df["Fecha"], unit="ms", utc=True)
    df["Valor"] = pd.to_numeric(df["Valor"], errors="coerce")
    df = df.dropna(subset=["Fecha", "Valor"]).copy()
    df = df.sort_values("Fecha")

    return df


def preparar_datos(df_mensual, frecuencia):
    if frecuencia == "mensual":
        resultado = df_mensual.tail(60).copy()
        resultado["Periodo"] = resultado["Fecha"].dt.strftime("%Y-%m")
        nombre_columna = "Variación interanual del IPC (%)"
        titulo = "IPC mensual: variación interanual"
        nombre_archivo = "ipc_mensual"

    elif frecuencia == "trimestral":
        df = df_mensual.copy()
        df["Periodo"] = df["Fecha"].dt.to_period("Q")

        resultado = (
            df.groupby("Periodo", as_index=False)["Valor"]
            .mean()
            .sort_values("Periodo")
            .tail(20)
        )
        resultado["Periodo"] = resultado["Periodo"].astype(str)
        nombre_columna = "Variación interanual media del IPC (%)"
        titulo = "IPC trimestral: media de las variaciones mensuales"
        nombre_archivo = "ipc_trimestral"

    else:  # anual: dato de diciembre de cada año
        df = df_mensual.copy()
        df["Año"] = df["Fecha"].dt.year
        df["Mes"] = df["Fecha"].dt.month

        resultado = (
            df.loc[df["Mes"] == 12, ["Año", "Valor"]]
            .drop_duplicates(subset="Año", keep="last")
            .sort_values("Año")
            .tail(5)
            .copy()
        )
        resultado["Periodo"] = resultado["Año"].astype(str)
        nombre_columna = "Variación interanual del IPC en diciembre (%)"
        titulo = "IPC anual: variación de diciembre"
        nombre_archivo = "ipc_anual"

    if resultado.empty:
        raise ValueError(
            f"No hay observaciones suficientes para la frecuencia {frecuencia}."
        )

    resultado = resultado[["Periodo", "Valor"]].rename(
        columns={
            "Periodo": "Periodo",
            "Valor": nombre_columna
        }
    )

    return resultado, nombre_columna, titulo, nombre_archivo


def mostrar_datos(df, titulo):
    print(f"\n{titulo}", flush=True)
    print(df.to_string(index=False), flush=True)


def exportar_csv(df, nombre_archivo):
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.csv"
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    print(f"CSV guardado en: {ruta}", flush=True)


def generar_grafico(df, nombre_columna, titulo, nombre_archivo):
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.png"

    plt.figure(figsize=(11, 5))
    plt.plot(
        df["Periodo"],
        df[nombre_columna],
        marker="o"
    )
    plt.title(titulo)
    plt.xlabel("Periodo")
    plt.ylabel("Variación (%)")
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)

    print(f"Gráfico guardado en: {ruta}", flush=True)
    plt.show()
    plt.close()


def main():
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de salida: {DIRECTORIO_OUT}", flush=True)

    consulta = input(
        "¿Qué dato quieres? "
        "(por ejemplo: IPC Trim, IPC anual o IPC mensual): "
    )

    frecuencia = detectar_frecuencia(consulta)

    if frecuencia is None:
        print(
            "No he reconocido la consulta. Prueba con "
            "'IPC mensual', 'IPC trimestral' o 'IPC anual'.",
            flush=True
        )
        return

    try:
        df_mensual = descargar_ipc_mensual()
        df, nombre_columna, titulo, nombre_archivo = preparar_datos(
            df_mensual,
            frecuencia
        )
    except (requests.RequestException, ValueError, KeyError) as error:
        print(f"No se pudieron obtener o preparar los datos: {error}", flush=True)
        return

    print(f"Consulta reconocida como IPC {frecuencia}.", flush=True)

    while True:
        print(
            "\n¿Qué quieres hacer?\n"
            "1. Mostrar los datos en pantalla\n"
            "2. Exportar a CSV\n"
            "3. Generar y mostrar un gráfico\n"
            "4. Hacer todo\n"
            "0. Salir",
            flush=True
        )

        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            mostrar_datos(df, titulo)
        elif opcion == "2":
            exportar_csv(df, nombre_archivo)
        elif opcion == "3":
            generar_grafico(df, nombre_columna, titulo, nombre_archivo)
        elif opcion == "4":
            mostrar_datos(df, titulo)
            exportar_csv(df, nombre_archivo)
            generar_grafico(df, nombre_columna, titulo, nombre_archivo)
        elif opcion == "0":
            print("Programa terminado.", flush=True)
            break
        else:
            print("Opción no válida. Elige 0, 1, 2, 3 o 4.", flush=True)


if __name__ == "__main__":
    main()
