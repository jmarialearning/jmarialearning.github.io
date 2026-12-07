from pathlib import Path
import re
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd
import readchar
import requests


URL_BASE = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/{}"
DIRECTORIO_OUT = Path(__file__).resolve().parent / "out"
SERIES_POR_PAGINA = 10

TIPOS_TABLA = {
    "65080": "valores",
    "65081": "tasas",
    "65109": "ocupados (valores)",
}


def normalizar(texto):
    texto = str(texto).lower().strip()
    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


def palabras(texto):
    return re.findall(r"[a-z0-9]+", normalizar(texto))


def pedir_tipo_tabla(tabla_actual=None):
    while True:
        print("\n¿Qué tipo de series quieres consultar?")
        print("1. Valores (tabla 65080)")
        print("2. Tasas (tabla 65081)")
        print("3. Ocupados — valores (tabla 65109)")

        if tabla_actual is not None:
            print("0. Volver sin cambiar")

        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            return "65080"
        elif opcion == "2":
            return "65081"
        elif opcion == "3":
            return "65109"
        elif opcion == "0" and tabla_actual is not None:
            return tabla_actual

        print("Opción no válida.")


def descargar_series(tabla):
    url = URL_BASE.format(tabla)

    respuesta = requests.get(
        url,
        params={"tip": "AM"},
        timeout=30,
    )
    respuesta.raise_for_status()
    contenido = respuesta.json()

    if isinstance(contenido, dict):
        if isinstance(contenido.get("Data"), list):
            contenido = contenido["Data"]
        else:
            raise ValueError(
                "La respuesta del INE no contiene una lista de series. "
                f"Claves recibidas: {list(contenido.keys())}"
            )

    if not isinstance(contenido, list):
        raise ValueError(
            "Se esperaba una lista de series, pero llegó "
            f"{type(contenido).__name__}."
        )

    series = [
        serie
        for serie in contenido
        if isinstance(serie, dict)
        and isinstance(serie.get("Data"), list)
    ]

    if not series:
        raise ValueError("No se encontraron series con observaciones.")

    return series


def separar_consulta(consulta):
    """Los grupos separados por OR son alternativas; dentro se usa AND."""
    grupos_or = re.split(r"\s+or\s+", normalizar(consulta))
    grupos = []

    for grupo in grupos_or:
        terminos = [
            termino
            for termino in palabras(grupo)
            if termino != "and"
        ]
        if terminos:
            grupos.append(terminos)

    return grupos


def filtrar_series(series, consulta):
    grupos = separar_consulta(consulta)

    if not grupos:
        return [(serie, 0) for serie in series]

    resultados = []

    for serie in series:
        nombre = str(serie.get("Nombre", ""))
        nombre_normalizado = normalizar(nombre)
        coincidencias = []

        for grupo in grupos:
            if all(termino in nombre_normalizado for termino in grupo):
                coincidencias.append(len(grupo))

        if coincidencias:
            resultados.append((serie, max(coincidencias)))

    resultados.sort(key=lambda elemento: elemento[1], reverse=True)
    return resultados


def pedir_series(series):
    while True:
        consulta = input(
            "\nBusca una serie (AND por defecto; también puedes usar OR). "
            "Escribe 'salir' para terminar: "
        ).strip()

        if normalizar(consulta) in {"salir", "s"}:
            return None

        encontradas = filtrar_series(series, consulta)

        if encontradas:
            return encontradas

        print(
            f"No encontré series para «{consulta}». "
            "Prueba con otras palabras o con OR.",
            flush=True,
        )


def seleccionar_serie_paginada(resultados):
    inicio = 0
    total = len(resultados)

    while True:
        fin = min(inicio + SERIES_POR_PAGINA, total)
        print(f"\nSeries {inicio + 1}-{fin} de {total}:")

        for indice in range(inicio, fin):
            serie, coincidencias = resultados[indice]
            nombre = serie.get("Nombre", f"Serie {indice + 1}")
            print(
                f"{indice + 1}. {nombre} "
                f"[coincidencias: {coincidencias}]"
            )

        print(
            f"\nEscribe un número del {inicio + 1} al {fin} y pulsa Enter; "
            "F3: siguiente; F4: anterior; "
            "'buscar' + Enter: hacer otra búsqueda:"
        )

        entrada = ""

        while True:
            tecla = readchar.readkey()

            if tecla == readchar.key.F3:
                if fin < total:
                    inicio = fin
                    break
                print("\nYa se han mostrado todas las series.")
                continue

            if tecla == readchar.key.F4:
                if inicio > 0:
                    inicio = max(0, inicio - SERIES_POR_PAGINA)
                    break
                print("\nYa estás en la primera página.")
                continue

            if tecla in (readchar.key.ENTER, "\r", "\n"):
                seleccion = entrada.strip().lower()
                print()

                if normalizar(seleccion) in {"buscar", "b"}:
                    return None

                try:
                    numero = int(seleccion)
                except ValueError:
                    print("Escribe un número válido o 'buscar'.")
                    break

                if inicio + 1 <= numero <= fin:
                    return numero - 1

                print(f"Elige un número de esta página: {inicio + 1}-{fin}.")
                break

            if tecla in (readchar.key.BACKSPACE, "\b", "\x7f"):
                if entrada:
                    entrada = entrada[:-1]
                    print("\b \b", end="", flush=True)
                continue

            if len(tecla) == 1 and tecla.isprintable():
                entrada += tecla
                print(tecla, end="", flush=True)


def pedir_numero_periodos():
    while True:
        try:
            cantidad = int(
                input(
                    "\n¿Cuántas observaciones recientes quieres mostrar? "
                ).strip()
            )
            if cantidad > 0:
                return cantidad
        except ValueError:
            pass

        print("Introduce un entero mayor que cero.")


def extraer_periodo(periodo):
    """
    Interpreta etiquetas del INE como M01 (mensual), T1 o Q1
    (trimestral), S1 (semestral) y A (anual).
    """
    texto = str(periodo).strip().upper()
    coincidencia = re.search(r"([A-Z]+)\s*0*(\d+)?", texto)

    if not coincidencia:
        return texto, 0

    tipo = coincidencia.group(1)
    numero = int(coincidencia.group(2) or 1)

    meses_por_periodo = {
        "M": 1,
        "T": 3,
        "Q": 3,
        "S": 6,
        "A": 12,
    }.get(tipo, 1)

    orden = meses_por_periodo * (numero - 1)
    return f"{tipo}{numero}", orden


def preparar_serie(serie, cantidad):
    datos = serie.get("Data")

    if not isinstance(datos, list) or not datos:
        raise ValueError("La serie no contiene observaciones.")

    df = pd.DataFrame(datos)

    if df.empty:
        raise ValueError("La serie no contiene observaciones.")

    if "Valor" not in df.columns:
        raise ValueError(
            "No aparece la columna 'Valor'. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    df["Valor"] = pd.to_numeric(df["Valor"], errors="coerce")
    df = df.dropna(subset=["Valor"]).copy()

    if "Anyo" in df.columns and "T3_Periodo" in df.columns:
        df["Anyo_num"] = pd.to_numeric(df["Anyo"], errors="coerce")
        df = df.dropna(subset=["Anyo_num"]).copy()
        df["Anyo_num"] = df["Anyo_num"].astype(int)

        periodos = df["T3_Periodo"].apply(extraer_periodo)
        df["Periodo_nombre"] = periodos.apply(
            lambda resultado: resultado[0]
        )
        df["Periodo_orden"] = periodos.apply(
            lambda resultado: resultado[1]
        )

        df["Periodo"] = (
            df["Anyo_num"].astype(str)
            + " "
            + df["Periodo_nombre"].astype(str)
        )
        df["Orden_final"] = (
            df["Anyo_num"] * 100 + df["Periodo_orden"]
        )

    elif "Fecha" in df.columns:
        fechas = df["Fecha"]

        if pd.api.types.is_numeric_dtype(fechas):
            fechas = pd.to_datetime(
                fechas,
                unit="ms",
                utc=True,
                errors="coerce",
            )
        else:
            fechas = pd.to_datetime(
                fechas,
                utc=True,
                errors="coerce",
            )

        df["Fecha_parseada"] = fechas
        df = df.dropna(subset=["Fecha_parseada"]).copy()
        df["Periodo"] = df["Fecha_parseada"].dt.strftime("%Y-%m-%d")
        df["Orden_final"] = df["Fecha_parseada"].astype("int64")

    else:
        raise ValueError(
            "No se encontraron las columnas 'Anyo' y 'T3_Periodo', "
            "ni una columna 'Fecha'. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    df = df.sort_values("Orden_final")

    if df.empty:
        raise ValueError("No se pudieron obtener observaciones válidas.")

    return (
        df.tail(cantidad)[["Periodo", "Valor"]]
        .reset_index(drop=True)
    )


def mostrar_datos(df, nombre):
    print(f"\n{nombre}")
    print(df.to_string(index=False))


def exportar_csv(df, nombre_archivo):
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.csv"
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    print(f"CSV guardado en: {ruta}")


def generar_grafico(df, nombre, nombre_archivo):
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.png"

    plt.figure(figsize=(12, 6))
    plt.plot(df["Periodo"], df["Valor"], marker="o")
    plt.title(nombre)
    plt.xlabel("Periodo")
    plt.ylabel("Valor")
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=60)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)

    print(f"Gráfico guardado en: {ruta}")
    plt.show()
    plt.close()


def menu_serie(serie, nombre, indice_serie, cantidad, tabla):
    while True:
        try:
            df = preparar_serie(serie, cantidad)
        except (ValueError, KeyError, TypeError) as error:
            print(f"No se pudo preparar la serie: {error}")
            return "buscar"

        nombre_archivo = (
            f"ine_{tabla}_serie_{indice_serie}_{cantidad}_periodos"
        )

        print(
            f"\nTabla consultada: {tabla} "
            f"({TIPOS_TABLA.get(tabla, 'series')})"
            f"\nSerie elegida: {nombre}"
            f"\nObservaciones mostradas: {len(df)}"
            "\n1. Mostrar datos"
            "\n2. Exportar a CSV"
            "\n3. Generar y mostrar gráfico"
            "\n4. Hacer todo"
            "\n5. Buscar otra serie"
            "\n6. Cambiar número de observaciones"
            "\n7. Cambiar tipo de tabla"
            "\n0. Salir"
        )

        opcion = input("Elige una opción: ").strip()

        if opcion == "1":
            mostrar_datos(df, nombre)
        elif opcion == "2":
            exportar_csv(df, nombre_archivo)
        elif opcion == "3":
            generar_grafico(df, nombre, nombre_archivo)
        elif opcion == "4":
            mostrar_datos(df, nombre)
            exportar_csv(df, nombre_archivo)
            generar_grafico(df, nombre, nombre_archivo)
        elif opcion == "5":
            return "buscar"
        elif opcion == "6":
            cantidad = pedir_numero_periodos()
        elif opcion == "7":
            return "cambiar_tabla"
        elif opcion == "0":
            return "salir"
        else:
            print("Opción no válida.")


def main():
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de salida: {DIRECTORIO_OUT}")

    tabla = pedir_tipo_tabla()

    while True:
        try:
            series = descargar_series(tabla)
        except (requests.RequestException, ValueError) as error:
            print(f"No se pudieron descargar las series: {error}")
            return

        tipo = TIPOS_TABLA.get(tabla, "series")
        print(
            f"Se descargaron {len(series)} series de {tipo} "
            f"(tabla {tabla})."
        )

        while True:
            resultados = pedir_series(series)

            if resultados is None:
                print("Programa terminado.")
                return

            indice = seleccionar_serie_paginada(resultados)

            if indice is None:
                continue

            cantidad = pedir_numero_periodos()
            serie, _ = resultados[indice]
            nombre = serie.get("Nombre", f"Serie {indice + 1}")

            resultado = menu_serie(
                serie=serie,
                nombre=nombre,
                indice_serie=indice + 1,
                cantidad=cantidad,
                tabla=tabla,
            )

            if resultado == "salir":
                print("Programa terminado.")
                return

            if resultado == "cambiar_tabla":
                nueva_tabla = pedir_tipo_tabla(tabla_actual=tabla)

                if nueva_tabla != tabla:
                    tabla = nueva_tabla
                    print(f"Cambiando a la tabla {tabla}…")
                    break


if __name__ == "__main__":
    main()
