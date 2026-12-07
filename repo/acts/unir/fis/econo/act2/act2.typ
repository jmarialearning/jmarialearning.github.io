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
La economía española mantiene el crecimiento aunque con una desaceleración fruto de la subida de precios de los últimos trimestres motivada por la situación geopolítica y la guerra energética. La disipación de estos efectos debería permitir una desaceleración de la inflación y mayor crecimiento del PIB en el futuro. He ahí la incertidumbre, en tanto en cuanto, se hace difícil conocer el devenir militar de las dos contiendas que afectan a España principalmente (Ucrania e Irán), involucrando directamente a aliados OTAN o europeos. Actualmente, las dos guerras están casi estáticas, con dificultades por parte de los dos bandos para conseguir los objetivos militares que motivan la beligerancia. Por último, es difícil analizar los datos del mercado laboral, al estar afectados por los procesos migratorios y de regularización extraordinaria, habiendo sido introducidas numerosas personas como activas, que pudieron realizar antes trabajo en economía sumergida.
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
En la gráfica de valor base, vemos como después de un año, la economía española viene produciendo productos por el mismo valor que antaño. Cabe destacar que los datos que analizamos son de precios corrientes y no contemplan la subida de los mismos entre periodos. Por tanto, sería arriesgado afirmar que se produce _lo mismo_ sin comprobar los datos de la inflación en el periodo.\
Como consecuencia de las guerras en Ucrania e Irán, el crecimiento se va frenando fruto de las subidas de la inflación.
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
Vemos como:
- La inflación subyacente es más estable y no tiene tantos picos como la inflación general. Ocurre esto por la volatilidad de los precios de los alimentos frescos y la energía, condicionados por el contexto geopolítico.
=== Causas de las variaciones
Las grandes subidas del índice coinciden con el conflicto de Ucrania, que derivó en una crisis energética. Vemos también como el índice tiene una tendencia más alcista en el último año, lo que puede deberse a la guerra en Oriente Medio y a la crisis energética que se ha derivado de ella nuevamente. La inflación subyacente se mantiene más estable dadas las exclusiones energéticas del índice.\
Las rebajas y subvenciones a los combustibles y transporte público permitieron en los ejercicios 2023, 2024 y 2025 que la inflación general bajase más rápido que la subyacente, convirtiéndose este indicador en un mejor reflejo de la situación del mercado al estar menos intervenido. Ahí, se ve una progresiva subida de los precios por la repercusión en los productos finales de la situación relatada.
== Tasa de paro
Para analizar la tasa de paro se utilizarán dos series:
- Series 65218 y 65219, de parados y tasa sobre la población.
- Serie 65080 y 65081 de ocupados y tasa sobre la población.
El último dato de la serie para parados y ocupados es de $2591200$ parados, lo que supone el $10.18 %$ de la población. Viendo las series históricas de valores y tasa:
#figure(
    image("apiData/out/paroAbsRaw.png"),
    caption:[Variación de las personas paradas en la última década.]
)
#figure(
    image("apiData/out/paroTasaRaw.png"),
    caption:[Variación de la tasa de paro en la última década.]
)
De estas gráficas, se advierte:
- Un claro descenso de la tasa de paro en tiempos largos. La tendencia es evidentemente bajista y actualmente, el país tiene una tasa de paro muy baja en comparación con la serie analizada. Hay que remontarse a los años previos a la crisis financiera (2005-2007) para ver tasas de paro más bajas.
- El inicio de la serie (2016) continuó la tendencia bajista. Sin embargo, la pandemia de COVID-19 volvió a hacer repuntar la tasa, que se redujo pasado prácticamente un año a los niveles anteriores. Se ve así una línea similar a los otros datos macroeconómicos analizados.
- Cabe destacar que la incertidumbre geopolítica y las guerras arancelarias y energéticas tienen una menor afección en el empleo, a la vista de la mayor estabilidad que otros índices.
- Por último, merece la pena mencionar que estos datos están sin el ajuste estacional. En el empleo, esta cuestión no es menor, por los refuerzos en las campañas de Navidad y verano para el sector servicios en su mayoría. Por ello vemos sucesivos repuntes en el primer trimestre con respecto a su trimestre precedente.
Podemos también comprobar como las personas activas han experimentado una subida en línea de lo esperado. El último dato es de $25443800$ personas activas (ocupadas y demandantes activas de empleo). Viendo lo ocurrido en la última década:
#figure(
    image("apiData/out/activosRaw.png"),
    caption:[Variación de las personas activas en la última década.]
)
En línea con lo observado en el paro, la mayor bajada se produjo coincidiendo con la pandemia de COVID-19, con causa probable los ERTE firmados por el confinamiento extraordinario de la población. En el momento en que fueron levantadas las restricciones las personas activas volvieron a recuperarse.\
Nuevamente, los datos están sin estacionalizar, por lo que es normal ver bajadas o estancamientos después de las campañas de verano e invierno. En cualquier caso la tendencia es alcista.\
En el número de ocupados (personas con trabajo) ocurre cuestión similar:
#figure(
    image("apiData/out/ocupadosRaw.png"),
    caption:[Variación de las personas ocupadas en la última década.]
)
Nuevamente, los datos están sin estacionalizar. Se detecta la merma de ocupación causada en los momentos restrictivos de la pandemia, pero la tendencia es alcista, con los ocupados en máximos históricos. Cierto es, a este respecto, que no es posible comparar con los años previos a la crisis económica del 2008, por existir diferencias sustanciales de conteo (los estudiantes en prácticas se contabilizan hoy como ocupados se devengan cotizaciones por su estancia, exista o no remuneración de los periodos formativos).
=== Causas de las variaciones.
- La reducción de la tasa de paro es, evidentemente, causa de subida de la tasa de ocupación y viceversa. Es comprensible, pues, que la pandemia de COVID-19 y no asi las guerras comerciales o los déficits de suministro tengan impacto sobre el mercado laboral. 
- La población activa incluye también a la población inmigrante española en edad de trabajar. Considerando que la mayoría del flujo migratorio español es legal y apareja demandas de asilo, visados temporales o de trabajo, esta cuestión debe tenerse en cuenta al ver el dato.
= Obtención de los datos y métodos de análisis.
Para analizar los datos se han utilizado guiones _python_ propios que permiten generar los gráficos adjuntos. Son accesibles desde el siguiente #link("https://jmarialearning.github.io/repo/acts/unir/fis/econo/act2/apiData/index.html")[enlace].