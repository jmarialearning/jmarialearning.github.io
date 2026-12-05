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
