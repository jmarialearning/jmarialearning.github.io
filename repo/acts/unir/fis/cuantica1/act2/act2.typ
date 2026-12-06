#import "@preview/unify:0.8.1" : qty
#import "@preview/invaria:0.2.0"
#import invaria.codata2022.all : *
#set document(
  title:[Actividad 2 Cuántica I],
  author: "Jesús María Mora Mur",
  date: datetime.today(offset: auto),
)
#set page(
  paper: "a4",
  margin: 3cm,
)
#set par(justify: true)
#set list(
  indent: 1.5em,
)
#set enum(
  indent: 1.5em,
)
#set text(
  font: "Liberation Sans", fallback: true,
  size: 11pt,
  hyphenate: auto,
  lang: "es"
)
#align(top+center,[
  #image("../../../img/logounir.png", width:70%)
])
#align(horizon+center,text(19pt, hyphenate: false)[*Actividad 2: Operadores en física cuántica*])
#align(bottom+right, text(15pt)[
  Jesús María Mora Mur\
  Curso 2026-2027\
  Universidad Internacional de La Rioja\
  Física Cuántica I\
  Grado en Física
])
#pagebreak()
#set page(numbering: "1")
#set par(leading: 1em)
#counter(page).update(1)
#set par(leading: 1.5em)
= Ejercicio 1
Se aplica un factor de conversión desde las unidades del Sistema Internacional:
$ frac(h, 2 pi) dot c_0 = frac(6.626 dot 10^(-34), 2 pi) cancel("J") dot cancel("s") dot 299792458 frac(cancel("m"), cancel("s")) dot frac(1 cancel("eV"), 1.602 dot 10^(-19) cancel("J")) dot frac(1 "MeV", 10^6 cancel("eV")) dot frac(1 "fm", 10^(-15) cancel("m")) = 197.32 "MeV" dot "fm" $
= Ejercicio 2
El radio del átomo de Hidrógeno en estado fundamental es el _Radio de Bohr_. Si valor es de $qty(0.529, "angstrom")$. Por ello, el valor del tamaño corresponde al diámetro, esto es:
$ d = 2 dot r_b = 2 dot qty(0.529, "angstrom") = 1.058 dot 10^(-10) "m" $
Sabemos que:
$ v = frac(Z e^2, 4 pi epsilon_0 n #reduced-planck-constant.symbol) $
Por otro lado, sabemos también que:
$ alpha c = frac(e^2, 4 pi epsilon_0 #reduced-planck-constant.symbol) $
por lo que la velocidad es:
$ v = frac(Z alpha c, n) $
siendo $n$ el número cuántico principal, en este caso $1$.\
Los efectos relativistas pueden desestimarse cuando $v<<c_0$. Para ello $Z$ debe ser pequeño. Si $Z$ está en los primeros estados (como el fundamental), podemos desestimar los efectos relativistas.
= Ejercicio 3
Calculamos en primer lugar la _masa reducida_ del sistema ligado:
$ mu_e = frac(m_e dot m_p, m_e + m_p) = frac(m_e,2) $
Calculamos los radios permitidos:
$ r_n = frac(n^2 #reduced-planck-constant.symbol^2,mu k e^2) $
El radio en estado fundamental será:
$ r_1 = 2 dot a_0 approx qty(1.06e-10, "meter") $
Sabemos también que la energía se calcula como:
$ E_n = -frac(mu k^2 e^4, 2 #reduced-planck-constant.symbol^2 n^2) $
Así, viendo que $mu = frac(m_e ,2 ,style: "horizontal")$, es obvio que la energía será siempre el doble para los mismos estados de excitación.
= Ejercicio 4
Sabemos que el momento se calcula como:
$ p = frac(h,lambda) = frac(qty(6.626e-34, "J s"), qty(2e-10, "meter")) = qty(3.31e-24, "kg m /s") $
Es igual para las dos partículas. Sin embargo, en términos energéticos, el fotón es relativista:
$ E_gamma = p c approx qty(9.93e-16, "Joule") approx qty(620, "electronvolt") $
El electrón viaja a una velocidad reducida:
$ v_e = frac(p,m) approx 0.012 dot c_0 $
Por ello, se utiliza la aproximación clásica de la energía cinética:
$ K_e = frac(p^2, 2m_e) approx qty(6.02e-18, "Joule") approx qty(37.6, "electronvolt") $
Como vemos el fotón tiene unas $16.5$ veces más energía que el electrón.
= Ejercicio 9
Sabemos que:
$ Delta x dot Delta p >= frac(#reduced-planck-constant.symbol,2) $