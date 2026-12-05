from pathlib import Path
import re
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd
import readchar
import requests


URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/76130"
DIRECTORIO_OUT = Path(__file__).resolve().parent / "out"
SERIES_POR_PAGINA = 10

TERMINOS_SECTORIALES = {
    "sector", "sectores", "rama", "ramas", "actividad", "actividades",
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


def descargar_series():
    respuesta = requests.get(URL, params={"tip": "AM"}, timeout=30)
    respuesta.raise_for_status()
    contenido = respuesta.json()

    if isinstance(contenido, dict):
        if isinstance(contenido.get("Data"), list):
            contenido = contenido["Data"]
        else:
            raise ValueError(
                "La respuesta no contiene una lista de series. "
                f"Claves recibidas: {list(contenido.keys())}"
            )

    if not isinstance(contenido, list):
        raise ValueError(
            f"Se esperaba una lista de series; llegó "
            f"{type(contenido).__name__}."
        )

    series = [
        serie
        for serie in contenido
        if isinstance(serie, dict) and isinstance(serie.get("Data"), list)
    ]

    if not series:
        raise ValueError("No se encontraron series con observaciones.")

    return series


def parece_desglose_sectorial(nombre):
    return bool(set(palabras(nombre)) & TERMINOS_SECTORIALES)


def separar_consulta(consulta):
    """Grupos OR; los términos dentro de cada grupo se combinan con AND."""
    grupos_or = re.split(r"\s+or\s+", normalizar(consulta))
    grupos = []

    for grupo in grupos_or:
        terminos = [termino for termino in palabras(grupo) if termino != "and"]
        if terminos:
            grupos.append(terminos)

    return grupos


def nombre_indica_no_ajustado(nombre):
    return bool(
        re.search(
            r"\bno\s+(?:esta|estan\s+)?ajustad\w*\b",
            normalizar(nombre),
        )
    )


def filtrar_series(series, consulta):
    grupos = separar_consulta(consulta)

    if not grupos:
        return [
            (serie, 0)
            for serie in series
            if not parece_desglose_sectorial(serie.get("Nombre", ""))
        ]

    todos_los_terminos = [termino for grupo in grupos for termino in grupo]
    busca_ajustados = any(t.startswith("ajustad") for t in todos_los_terminos)
    busca_no_ajustados = "no" in todos_los_terminos

    resultados = []

    for serie in series:
        nombre = serie.get("Nombre", "")

        if parece_desglose_sectorial(nombre):
            continue

        if (
            busca_ajustados
            and not busca_no_ajustados
            and nombre_indica_no_ajustado(nombre)
        ):
            continue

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
            "Ejemplo: general OR alimentos. Escribe 'salir' para terminar: "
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
            print(f"{indice + 1}. {nombre} [coincidencias: {coincidencias}]")

        print(
            f"\nNúmero del {inicio + 1} al {fin} + Enter; "
            "F3 siguiente; F4 anterior; 'buscar' + Enter para otra búsqueda:"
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


def pedir_numero_anios():
    while True:
        try:
            anios = int(input("\n¿Cuántos años de datos quieres? ").strip())
            if anios > 0:
                return anios
        except ValueError:
            pass

        print("Introduce un entero mayor que cero.")


def preparar_serie(serie, anios):
    df = pd.DataFrame(serie["Data"])

    if df.empty:
        raise ValueError("La serie no contiene observaciones.")

    if "Valor" not in df.columns:
        raise ValueError(
            "No aparece la columna 'Valor'. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    df["Valor"] = pd.to_numeric(df["Valor"], errors="coerce")
    df = df.dropna(subset=["Valor"]).copy()

    # Usar Anyo y T3_Periodo primero evita desplazar el mes al
    # interpretar la fecha de la observación.
    if "Anyo" in df.columns and "T3_Periodo" in df.columns:
        df["Anyo"] = pd.to_numeric(df["Anyo"], errors="coerce")

        meses_numero = (
            df["T3_Periodo"]
            .astype(str)
            .str.extract(r"M(\d{1,2})", flags=re.IGNORECASE)[0]
        )
        df["Mes"] = pd.to_numeric(meses_numero, errors="coerce")

        df = df.dropna(subset=["Anyo", "Mes"]).copy()
        df["Anyo"] = df["Anyo"].astype(int)
        df["Mes"] = df["Mes"].astype(int)
        df = df[df["Mes"].between(1, 12)].copy()

        df["Periodo"] = (
            df["Anyo"].astype(str)
            + "-"
            + df["Mes"].astype(str).str.zfill(2)
        )
        df["Periodo_orden"] = df["Anyo"] * 12 + df["Mes"]

    elif "Fecha" in df.columns:
        fechas = df["Fecha"]

        if pd.api.types.is_numeric_dtype(fechas):
            fechas = pd.to_datetime(
                fechas, unit="ms", utc=True, errors="coerce"
            )
        else:
            fechas = pd.to_datetime(fechas, utc=True, errors="coerce")

        df["Fecha_parseada"] = fechas
        df = df.dropna(subset=["Fecha_parseada"]).copy()
        df["Periodo"] = df["Fecha_parseada"].dt.strftime("%Y-%m")
        df["Periodo_orden"] = (
            df["Fecha_parseada"].dt.year * 12
            + df["Fecha_parseada"].dt.month
        )

    else:
        raise ValueError(
            "No se encontró Anyo y T3_Periodo ni un campo Fecha. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    df = df.sort_values("Periodo_orden")

    if df.empty:
        raise ValueError(
            "No se pudieron obtener observaciones mensuales válidas."
        )

    # Doce observaciones por año, porque el IPC es mensual.
    return (
        df.tail(anios * 12)[["Periodo", "Valor"]]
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
    plt.xlabel("Mes")
    plt.ylabel("Valor")
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=60)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)

    print(f"Gráfico guardado en: {ruta}")
    plt.show()
    plt.close()


def menu_serie(serie, nombre, indice_serie, anios):
    while True:
        try:
            df = preparar_serie(serie, anios)
        except (ValueError, KeyError) as error:
            print(f"No se pudo preparar la serie: {error}")
            return "buscar"

        nombre_archivo = f"ipc_serie_{indice_serie}_{anios}_anios"

        print(
            f"\nSerie elegida: {nombre}"
            f"\nAños de datos: {anios}"
            "\n1. Mostrar datos"
            "\n2. Exportar a CSV"
            "\n3. Generar y mostrar gráfico"
            "\n4. Hacer todo"
            "\n5. Buscar otra serie"
            "\n6. Cambiar número de años"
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
            anios = pedir_numero_anios()
        elif opcion == "0":
            return "salir"
        else:
            print("Opción no válida.")


def main():
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de salida: {DIRECTORIO_OUT}")

    try:
        series = descargar_series()
    except (requests.RequestException, ValueError) as error:
        print(f"No se pudieron descargar las series: {error}")
        return

    print(f"Se descargaron {len(series)} series.")

    while True:
        resultados = pedir_series(series)

        if resultados is None:
            print("Programa terminado.")
            return

        indice = seleccionar_serie_paginada(resultados)

        if indice is None:
            continue

        anios = pedir_numero_anios()
        serie = resultados[indice][0]
        nombre = serie.get("Nombre", f"Serie {indice + 1}")

        resultado = menu_serie(
            serie=serie,
            nombre=nombre,
            indice_serie=indice + 1,
            anios=anios,
        )

        if resultado == "salir":
            print("Programa terminado.")
            return


if __name__ == "__main__":
    main()
