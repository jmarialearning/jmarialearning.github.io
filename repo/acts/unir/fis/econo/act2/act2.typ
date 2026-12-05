#import "@preview/quadrille:0.1.0": *
#set document(
    title: [Actividad 1 Economía],
    author: "Jesús María Mora Mur",
    date: datetime.today(offset: auto)
)
#set page(
  paper: "a4",
  margin: 3cm,
)
#set par(justify: true)
#set list(indent: 1.5em)
#set heading(numbering: "1.")

#set text(
    font: "Liberation Serif",
    size: 12pt,
    hyphenate: auto,
    lang: "es"
)
#align(top+center,[
    #image("../../../img/logounir.png", width: 60%)
])
#align(horizon+center,text(19pt, hyphenate: false)[*Actividad 2. Boletín de coyuntura económica*])
#align(bottom+right, text(15pt)[
    Jesús María Mora Mur\
    Curso 2026-2027\
    Universidad Internacional de La Rioja\
    Métodos físicos para la economía\
    Grado en física\
])
#pagebreak()
#set page(numbering: "1")
#set par(leading: 1em)
#counter(page).update(1)
#set par(leading: 1.5em)
#align(top+center,text(19pt, hyphenate: false)[*Boletín de Coyuntura económica. España 3T 2026.*])
= Resumen ejecutivo

= Análisis de las magnitudes macroeconómicas.
== Producto Interior Bruto (PIB).
Para analizar el Producto Interior Bruto de España se va a utilizar la serie 67821 que publica el INE. En concreto, trabajaremos con los datos no ajustados del PIB de oferta a precios de mercado, en su dato base de precios corrientes. Se realiza asi, por considerar el dato acumulado general y se utiliza sin los efectos de inflación, pues supondrá este otro análisis.\
Vemos que en el último trimestre completo pasado del año 2026 el indicador mencionado arroja un valor en millones de euros de $441029$. La tendencia que se observa es la siguiente, de acuerdo con la gráfica que vemos a continuación:
#figure(
    image("apiData/out/datosPib.png"),
    caption:[Serie del PIB de precio de mercado de oferta base sin estacionalizar ni deflactar.]
)
Pueden notarse en esta serie diferentes cuestiones:
- Los datos han ido aumentando su valor. Al no contabilizarse la inflación en esta serie, se tendrán en cuenta a su vez índices que la midan.
- Es habitual que el primer trimestre tenga menor producción, a la vista de los datos.
Así lo vemos cuando consideramos la variación interanual en el largo plazo. Por ejemplo, en la última década:
#figure(
    image("apiData/out/pibInter.png"),
    caption:[Variación del PIB interanual sin estacionalizar ni ajustar a la inflación.]
)
De esta gráfica, podemos obtener las siguientes conclusiones:
- Habitualmente, la economía española ganaba entre 3 y 4 puntos porcentuales con respecto al año anterior hasta el año 2020, en el que existe una merma en el PIB interanual del $20%$.
- A partir de ese momento, la economía española vuelve a crecer, aunque a partir de 2022, la tasa interanual baja. Esto implica que se produce más, pero cada vez con menor diferencia respecto del periodo del año anterior.
=== Causas de las variaciones
La gran pérdida de producción en el año 2020, que se materializa en el segundo trimestre (marzo a junio) del año coincide con la época más restrictiva de la pandemia mundial de COVID-19, que forzó un confinamiento de la población, mermando sustancialmente la producción. Como se ve, la carencia supera los 20 puntos porcentuales, aunque fue recuperada con el levantamiento progresivo de las medidas restrictivas por parte de las autoridades del Estado.\
En la gráfica de valor base, vemos como después de un año, la economía española viene produciendo productos por el mismo valor que antaño. Cabe destacar que los datos que analizamos son de precios corrientes y no contemplan la subida de los mismos entre periodos. Por tanto, sería arriesgado afirmar que se produce _lo mismo_ sin comprobar los datos de la inflación en el periodo.
== Índice de precios al consumo (IPC)
Para analizar el IPC se va a utilizar la serie 76125 del INE. En concreto, se trabajará con la Variación anual del índice general, siendo el último dato arrojado (correspondiente a noviembre de 2026) de $4.1 %$.
#figure(
    image("apiData/out/ipcAnual.png"),
    caption:[Variación del IPC interanual.]
)
A la vista de la imagen, vemos que:
- La inflación era sustancialmente alta y fue bajando hasta quedarse entre el 2 y 4 por ciento. Vemos como en el año 2023 y en el 2026 hay repuntes de la inflación.
Por otro lado, la _inflación subyacente_ excluye alimentos frescos y energía:
#figure(
    image("apiData/out/subyacenteAnual.png"),
    caption:[Variación del IPC excluyendo lo especificado arriba.]
)