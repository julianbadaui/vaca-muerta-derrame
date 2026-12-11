# ¿Vaca Muerta derrama?

**El petróleo de Neuquén se multiplicó casi por siete en una década. ¿El boom creó empleo más allá de los pozos o le quitó trabajadores al resto de la economía local?**

*Por Julián Badaui*

---

En 2013, Neuquén producía unos 500.000 metros cúbicos de petróleo por mes. Hoy produce más de 3,5 millones, casi todo de shale.

Pero un boom de recursos naturales no siempre es una buena noticia para el resto de la economía. Los economistas tienen un nombre para el lado oscuro: "enfermedad holandesa", por lo que le pasó a Holanda tras descubrir gas en los años sesenta. El sector en auge paga salarios altos y atrae trabajadores; los demás, sobre todo la industria, pierden competitividad y se achican.

La alternativa es el "derrame": los sueldos petroleros se gastan en el almacén, el restaurante y el colegio, y eso crea empleo local. ¿Cuál de las dos cosas pasó en Neuquén?

## Lo que muestran los datos

Entre fines de 2013 y comienzos de 2026, el empleo registrado del sector privado creció 55% en Neuquén y apenas 2% en el resto del país. Y no creció solo en el petróleo: la construcción, el transporte, el comercio, los hoteles y hasta la industria crecieron mucho más rápido que en otras provincias.

![Gráfico 1](figures/fig1_motivacion_neuquen.png)

Pero Neuquén quizás iba a crecer más de todos modos. Para saber cuánto empleo generó Vaca Muerta, hay que estimar qué habría pasado en Neuquén *sin* el boom.

## Un "gemelo" de Neuquén

Para eso uso el control sintético: un "gemelo" de Neuquén armado con provincias sin booms petroleros ni mineros, cuyo empleo evolucionó igual que el de Neuquén antes del boom (2005–2013). Lo que pase después entre los dos estima el efecto de Vaca Muerta.

Para los sectores de consumo local, el gemelo resulta ser 64% Tucumán, 34% Corrientes y 3% San Luis. Funciona bien: antes de 2014 sigue a Neuquén con un error promedio de alrededor de 1,5%. Después, los caminos se separan.

![Gráfico 2](figures/fig_substack_resultado.png)

El gráfico de la izquierda muestra el empleo en los sectores que viven del consumo de la gente: comercio, hoteles y restaurantes, enseñanza, salud y servicios personales. Es la mejor medida del derrame, porque es difícil que ahí haya empleo petrolero "disfrazado". A comienzos de 2026, ese empleo es **35% mayor** en Neuquén que en su gemelo. En el comercio minorista, la diferencia es de 48%.

¿Puede ser casualidad? Para comprobarlo repetí el ejercicio haciendo de cuenta que cada una de las otras 13 provincias había tenido el boom. Ninguna muestra una diferencia tan grande como Neuquén. Si simulo que el boom empezó en 2009, antes de que existiera, la diferencia es prácticamente nula (−1%). Y si saco del gemelo, de a una, cada provincia que lo forma, la brecha queda entre 27% y 35%.

| Neuquén frente a su gemelo (comienzos de 2026) | Diferencia | Puesto entre 14 provincias |
|---|---|---|
| Empleo en consumo local | +35% | 1° |
| Empleo en comercio minorista | +48% | 1° |
| Empleo total sin petróleo | +53% | 1° |
| Empleo en industria no vinculada al petróleo | +38% | 11° |
| Salario promedio, 2022–2026 | +10% | 9° (de 13) |

Un primer puesto significa que ninguna otra provincia se separa tanto de su propio gemelo; un puesto 9 u 11, que la diferencia no se distingue del ruido.

## ¿Y la enfermedad holandesa?

El gráfico de la derecha mira la industria que no le vende al petróleo: alimentos, textiles, papel, muebles. Si hubiera enfermedad holandesa, debería haberse achicado frente al gemelo. No pasó. Hubo una caída entre 2016 y 2020, concentrada en alimentos, pero desde 2021 se recuperó y hoy está 38% por encima del gemelo. Siendo prudentes, ese número queda en el puesto 11 de 14, así que no alcanza para afirmar que el boom *ayudó* a esta industria; lo que sí se puede decir es que no la perjudicó.

¿Por qué no hubo enfermedad holandesa? La pista está en los salarios. Fuera del petróleo, los salarios de Neuquén no subieron más que los del gemelo: la diferencia promedio de 2022–2026 es de 10%, en el puesto 9 de 13. Sin suba de salarios no hay presión de costos sobre la industria. Lo más probable es que hayan llegado trabajadores de otras provincias y cubierto la demanda sin encarecer el trabajo.

## Lo que todavía no sabemos

Estos resultados son preliminares y tienen límites. Los datos cubren solo el empleo registrado: si el boom generó empleo informal, no lo estamos viendo. Más empleo tampoco significa necesariamente que estén mejor los neuquinos de siempre, porque parte del crecimiento es gente que llegó de afuera. Y, sobre todo, este ejercicio mide el efecto *local* del boom. Si Vaca Muerta fortalece el peso y eso le complica la vida a la industria de todo el país, la comparación entre provincias no lo capta, porque afecta también al gemelo.

Con esas salvedades, la respuesta tentativa es clara: en Neuquén, Vaca Muerta derramó. Generó empleo bastante más allá de los pozos, en los sectores que viven del consumo local, sin achicar a la industria de la provincia. Con el RIGI y los proyectos de cobre y litio en la cordillera, es una evidencia útil: no todos los booms de recursos son una maldición.

---

*Cómo se calcula.* El empleo del gemelo en cada trimestre es un promedio ponderado del empleo de las provincias donantes: Gemelo(t) = Σ wⱼ · Empleoⱼ(t), con pesos wⱼ ≥ 0 que suman 1, elegidos para que el gemelo replique lo mejor posible a Neuquén entre 2005 y 2013. El efecto estimado es la diferencia Neuquén(t) − Gemelo(t) desde 2014. Las series están en logaritmos, suavizadas con un promedio de cuatro trimestres y normalizadas a 2013 (Abadie, Diamond y Hainmueller, 2010).

*Fuentes: Secretaría de Energía (producción de petróleo y gas por provincia), Ministerio de Capital Humano – SIPA/OEDE (empleo y salarios registrados por provincia y rama). Paper en preparación; el código y los datos se publicarán en GitHub junto con la versión final.*
