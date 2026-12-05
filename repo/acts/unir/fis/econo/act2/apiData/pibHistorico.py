from pathlib import Path
import re
import unicodedata

import matplotlib.pyplot as plt
import pandas as pd
import readchar
import requests

URL = "https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/67821"
DIRECTORIO_OUT = Path(__file__).resolve().parent / "out"
SERIES_POR_PAGINA = 10

TERMINOS_SECTORIALES = {
    "sector",
    "sectores",
    "rama",
    "ramas",
    "actividad",
    "actividades",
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
            f"Se esperaba una lista de series, llegó "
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


def parece_desglose_sectorial(nombre):
    nombre_palabras = set(palabras(nombre))
    return bool(nombre_palabras & TERMINOS_SECTORIALES)


def separar_consulta(consulta):
    """
    Separa la búsqueda en grupos OR.
    Las palabras dentro de cada grupo se combinan con AND.

    Ejemplos:
        "datos ajustados"       -> datos AND ajustados
        "datos OR ajustados"    -> datos OR ajustados
        "datos AND ajustados"   -> datos AND ajustados
    """
    consulta_normalizada = normalizar(consulta)
    grupos_or = re.split(r"\s+or\s+", consulta_normalizada)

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


def nombre_indica_no_ajustado(nombre):
    """Detecta nombres como «datos no ajustados» o «serie no ajustada»."""
    nombre_normalizado = normalizar(nombre)

    return bool(
        re.search(
            r"\bno\s+(?:esta|estan\s+)?ajustad\w*\b",
            nombre_normalizado
        )
    )


def filtrar_series(series, consulta):
    grupos = separar_consulta(consulta)

    # Si no se escriben palabras, muestra todas salvo posibles desgloses sectoriales.
    if not grupos:
        return [
            (serie, 0)
            for serie in series
            if not parece_desglose_sectorial(serie.get("Nombre", ""))
        ]

    todos_los_terminos = [
        termino
        for grupo in grupos
        for termino in grupo
    ]

    busca_ajustados = any(
        termino.startswith("ajustad")
        for termino in todos_los_terminos
    )

    busca_expresamente_no_ajustados = (
        "no" in todos_los_terminos
        or "noajustados" in todos_los_terminos
    )

    resultados = []

    for serie in series:
        nombre = serie.get("Nombre", "")

        if parece_desglose_sectorial(nombre):
            continue

        nombre_normalizado = normalizar(nombre)

        # Si se buscan datos ajustados, excluye los que dicen «no ajustados».
        if (
            busca_ajustados
            and not busca_expresamente_no_ajustados
            and nombre_indica_no_ajustado(nombre)
        ):
            continue

        # Cada grupo usa AND; los distintos grupos se combinan con OR.
        coincidencias_por_grupo = []

        for grupo in grupos:
            terminos_encontrados = [
                termino
                for termino in grupo
                if termino in nombre_normalizado
            ]

            if len(terminos_encontrados) == len(grupo):
                coincidencias_por_grupo.append(len(terminos_encontrados))

        if coincidencias_por_grupo:
            numero_coincidencias = max(coincidencias_por_grupo)
            resultados.append((serie, numero_coincidencias))

    resultados.sort(key=lambda elemento: elemento[1], reverse=True)
    return resultados


def pedir_series(series):
    while True:
        consulta = input(
            "\nEscribe palabras para buscar "
            "(por defecto se combinan con AND; también puedes usar OR). "
            "Ejemplo: datos ajustados. Escribe 'salir' para terminar: "
        ).strip()

        if normalizar(consulta) in {"salir", "s"}:
            return None

        encontradas = filtrar_series(series, consulta)

        if encontradas:
            return encontradas

        print(
            f"No encontré series para «{consulta}». "
            "Prueba con otras palabras o con OR.",
            flush=True
        )


def seleccionar_serie_paginada(resultados):
    """
    Muestra las series de 10 en 10.

    F3 avanza a la página siguiente.
    F4 retrocede a la página anterior.
    El número de serie se escribe y se confirma con Enter.
    Devuelve el índice elegido o None para cambiar la búsqueda.
    """
    inicio = 0
    total = len(resultados)

    while True:
        fin = min(inicio + SERIES_POR_PAGINA, total)

        print(
            f"\nSeries {inicio + 1}-{fin} de {total}; "
            "mejor coincidencia primero:",
            flush=True
        )

        for indice in range(inicio, fin):
            serie, coincidencias = resultados[indice]
            nombre = serie.get("Nombre", f"Serie {indice + 1}")

            print(
                f"{indice + 1}. {nombre} "
                f"[coincidencias: {coincidencias}]",
                flush=True
            )

        print(
            f"\nEscribe un número del {inicio + 1} al {fin} y pulsa Enter, "
            "F3 para avanzar o F4 para retroceder. Escribe 'buscar' "
            "y pulsa Enter para cambiar la búsqueda:",
            flush=True
        )

        entrada = ""

        while True:
            tecla = readchar.readkey()

            if tecla == readchar.key.F3:
                if fin < total:
                    inicio = fin
                    break

                print("\nYa se han mostrado todas las series.", flush=True)
                continue

            if tecla == readchar.key.F4:
                if inicio > 0:
                    inicio = max(0, inicio - SERIES_POR_PAGINA)
                    break

                print("\nYa estás en la primera página.", flush=True)
                continue

            if tecla in (readchar.key.ENTER, "\r", "\n"):
                seleccion = entrada.strip().lower()
                print()

                if normalizar(seleccion) in {"buscar", "b"}:
                    return None

                try:
                    numero = int(seleccion)
                except ValueError:
                    print(
                        "Escribe un número válido o 'buscar'.",
                        flush=True
                    )
                    break

                if inicio + 1 <= numero <= fin:
                    return numero - 1

                if 1 <= numero <= total:
                    print(
                        f"Esa serie no está en esta página. "
                        f"Elige un número del {inicio + 1} al {fin}.",
                        flush=True
                    )
                else:
                    print(
                        f"Número fuera de rango. Hay {total} series.",
                        flush=True
                    )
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
        entrada = input(
            "\n¿Cuántos años de datos quieres? "
            "(escribe un entero positivo): "
        ).strip()

        try:
            anios = int(entrada)
            if anios > 0:
                return anios
        except ValueError:
            pass

        print("Introduce un número entero mayor que cero.", flush=True)


def convertir_trimestre(valor):
    """
    Convierte valores trimestrales comunes a un número entre 1 y 4.

    Reconoce, por ejemplo: 1, '1', '1T', 'T1', '1º trimestre',
    'primer trimestre' y 'Q1'.
    """
    texto = normalizar(valor).strip()

    if texto.isdigit():
        numero = int(texto)
        if 1 <= numero <= 4:
            return numero

    coincidencia = re.search(r"\b([1-4])\s*(?:t|trimestre|trim)\b", texto)
    if coincidencia:
        return int(coincidencia.group(1))

    coincidencia = re.search(r"\b(?:t|q)\s*([1-4])\b", texto)
    if coincidencia:
        return int(coincidencia.group(1))

    nombres = {
        "primer trimestre": 1,
        "primero": 1,
        "segundo trimestre": 2,
        "segundo": 2,
        "tercer trimestre": 3,
        "tercero": 3,
        "cuarto trimestre": 4,
        "cuarto": 4,
    }

    for nombre, numero in nombres.items():
        if nombre in texto:
            return numero

    return None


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

    # Prioriza los campos explícitos de año y trimestre si existen.
    # Esto evita inferir el trimestre a partir de una fecha que pudiera
    # representar el cierre del período o tener otra convención.
    if "Anyo" in df.columns and "T3_Periodo" in df.columns:
        df["Anyo"] = pd.to_numeric(df["Anyo"], errors="coerce")
        df["Trimestre"] = df["T3_Periodo"].apply(convertir_trimestre)
        df = df.dropna(subset=["Anyo", "Trimestre"]).copy()

        df["Anyo"] = df["Anyo"].astype(int)
        df["Trimestre"] = df["Trimestre"].astype(int)
        df["Periodo_orden"] = (
            df["Anyo"] * 4 + df["Trimestre"]
        )
        df["Periodo"] = (
            df["Anyo"].astype(str)
            + "Q"
            + df["Trimestre"].astype(str)
        )
        df = df.sort_values("Periodo_orden")

    elif "Fecha" in df.columns:
        df["Fecha"] = pd.to_datetime(
            df["Fecha"],
            unit="ms",
            utc=True,
            errors="coerce"
        )
        df = df.dropna(subset=["Fecha"]).copy()

        # Quita UTC antes de convertir a trimestre.
        df["Fecha"] = df["Fecha"].dt.tz_localize(None)
        df = df.sort_values("Fecha")
        df["Periodo"] = df["Fecha"].dt.to_period("Q").astype(str)

        # pandas representa el trimestre como 2026Q3; se conserva ese formato.
        df["Periodo_orden"] = (
            df["Fecha"].dt.year * 4
            + df["Fecha"].dt.quarter
        )

    else:
        columna_periodo = next(
            (
                columna
                for columna in df.columns
                if "periodo" in columna.lower()
            ),
            None
        )

        if columna_periodo:
            df["Periodo"] = df[columna_periodo].astype(str)
            df = df.sort_values(columna_periodo)
        else:
            raise ValueError(
                "No se encontró un campo de fecha o período. "
                f"Columnas recibidas: {df.columns.tolist()}"
            )

    if df.empty:
        raise ValueError(
            "No se pudieron obtener observaciones con período válido. "
            f"Columnas recibidas: {df.columns.tolist()}"
        )

    return (
        df.tail(anios * 4)[["Periodo", "Valor"]]
        .reset_index(drop=True)
    )


def mostrar_datos(df, nombre):
    print(f"\n{nombre}", flush=True)
    print(df.to_string(index=False), flush=True)


def exportar_csv(df, nombre_archivo):
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.csv"
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    print(f"CSV guardado en: {ruta}", flush=True)


def generar_grafico(df, nombre, nombre_archivo):
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    ruta = DIRECTORIO_OUT / f"{nombre_archivo}.png"

    plt.figure(figsize=(12, 6))
    plt.plot(df["Periodo"], df["Valor"], marker="o")
    plt.title(nombre)
    plt.xlabel("Trimestre")
    plt.ylabel("Valor")
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=60)
    plt.tight_layout()
    plt.savefig(ruta, dpi=150)

    print(f"Gráfico guardado en: {ruta}", flush=True)
    plt.show()
    plt.close()


def menu_serie(serie, nombre, indice_serie, anios):
    while True:
        try:
            df = preparar_serie(serie, anios)
        except ValueError as error:
            print(f"No se pudo preparar la serie: {error}", flush=True)
            return "buscar"

        nombre_archivo = f"pib_serie_{indice_serie}_{anios}_anios"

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
            print(
                f"Se actualizarán los datos para los últimos {anios} años.",
                flush=True
            )

        elif opcion == "0":
            return "salir"

        else:
            print("Opción no válida.", flush=True)


def main():
    DIRECTORIO_OUT.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de salida: {DIRECTORIO_OUT}", flush=True)

    try:
        series = descargar_series()
    except (requests.RequestException, ValueError) as error:
        print(f"No se pudieron descargar las series: {error}", flush=True)
        return

    while True:
        resultados = pedir_series(series)

        if resultados is None:
            print("Programa terminado.", flush=True)
            return

        indice = seleccionar_serie_paginada(resultados)

        if indice is None:
            continue

        anios = pedir_numero_anios()
        serie = resultados[indice][0]
        nombre = serie.get("Nombre", f"Serie {indice + 1}")

        resultado_menu = menu_serie(
            serie=serie,
            nombre=nombre,
            indice_serie=indice + 1,
            anios=anios
        )

        if resultado_menu == "salir":
            print("Programa terminado.", flush=True)
            return


if __name__ == "__main__":
    main()
