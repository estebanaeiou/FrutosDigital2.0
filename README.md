# FrutosDigital 2.0

**Edición crítico-genética digital de *Frutos de mi tierra* (1896), de Tomás Carrasquilla**

[Leer la edición en línea](https://estebanaeiou.github.io/FrutosDigital2.0/) ·
[Colación de los nueve testimonios](https://estebanaeiou.github.io/FrutosDigital2.0/colacion.html) ·
[Fuente XML-TEI](FrutosDigital_facs_M.xml) ·
[Comunidad en Zenodo](https://zenodo.org/communities/frutos-digital)

FrutosDigital 2.0 es la versión estática, sin servidor, de la edición digital producida en la tesis doctoral de Juan Esteban Hincapié Atehortúa. Se lee en cualquier navegador, se instala como aplicación (PWA) y funciona sin conexión. La primera versión, publicada durante la redacción de la tesis, sigue disponible en [frutosdigital.wordpress.com](https://frutosdigital.wordpress.com/). La tesis anticipa esta segunda versión: una web estática en GitHub «con miras a mejorar la sostenibilidad y la preservación del proyecto a largo plazo».

## La tesis

> Hincapié Atehortúa, J. E. (2025). *Edición crítico-genética digital de* Frutos de mi tierra *(1896) —FrutosDigital—, y la ciudad finisecular latinoamericana de Tomás Carrasquilla* [Tesis doctoral]. Universidad de Antioquia, Medellín, Colombia.

| | |
|---|---|
| **Programa** | Doctorado en Literatura (Cohorte VII), Facultad de Comunicaciones y Filología, Universidad de Antioquia |
| **Dirección** | Edwin Carvajal Córdoba (Doctor en Literatura) y Ana María Agudelo Ochoa (Doctora en Filología) |
| **Grupos** | Estudios Literarios (GEL) y Colombia: Tradiciones de la Palabra (CTP) |
| **Palabras clave** | Tomás Carrasquilla, *Frutos de mi tierra*, humanidades digitales, edición crítico-genética, crítica textual, XML-TEI, ciudad finisecular, literatura colombiana |

### Problema y respuesta

La tesis parte de una brecha que documenta en una pesquisa bibliométrica (capítulo 1). Las ediciones académicas digitales internacionales prescinden de la tríada ecdótica *recensio – constitutio textus – dispositio textus*. Las ediciones críticas colombianas, a su vez, no incorporan la captura, la remediación y la codificación del paradigma digital.

Como respuesta, la tesis diseña un **flujo de trabajo híbrido** que articula la propuesta de Carvajal Córdoba (2017), junto con Blecua (1983) y Pérez Priego (2011), con el paradigma ecdótico digital de Allés-Torrent (2020). Las operaciones digitales se insertan dentro de las tres fases clásicas, no las reemplazan:

1. ***Recensio.*** Síntesis de las historias de transmisión, descripción bibliográfica de los testimonios, establecimiento del texto base, captura (con un escáner de libros construido para el proyecto) y remediación.
2. ***Constitutio textus.*** Estructuración y modelado en XML-TEI, colación asistida por máquina con LERA y CollateX, clasificación automática de variantes y valoración genética.
3. ***Dispositio textus.*** Composición del aparato crítico, criterios editoriales y publicación web (XSLT, CSS, HTML).

### Objeto de estudio

Según la tesis, la obra reúne tres condiciones:

- **Documental.** El manuscrito autógrafo de 1895, conservado en la Casa Museo de Santo Domingo, no había sido incorporado a ninguna edición anterior.
- **De transmisión.** Hay veinte ediciones verificadas entre 1891 y 2023, con publicaciones fragmentarias en prensa previas al libro.
- **Formativa.** La investigación se hizo dentro del GEL, con experiencia previa en edición crítica impresa (edición crítica de la narrativa breve de Carrasquilla, 2024).

### Cifras de la tesis

La colación se hizo con nueve testimonios: A (1896), B (1952), C (1958), D (1972), E (1983), F (1987), G (1996), H (1997) e I (2008). La clasificación automática de las **43 500 variantes** registradas dio:

| Nivel | Variantes | Proporción |
|---|---:|---:|
| Ortográfico | 32 697 | 75,2 % |
| Morfológico | 1 442 | 3,3 % |
| Semántico | 9 358 | 21,5 % |

La tesis declara que el análisis es descriptivo y censal. No se hizo validación por muestreo, y el clasificador opera sobre la secuencia gráfica, sin lematización. La fiabilidad es alta para la variación ortográfica y restringida para la morfológica y la semántica.

### Análisis literario

El capítulo 4 estudia la ciudad finisecular en la voz del narrador, con la historiografía urbana de José Luis Romero, la narratología de Gérard Genette y la teoría dialógica de Mijaíl Bajtín.

### Enfoque

El proyecto se inscribe en el *Minimal Computing* y en el conocimiento situado: se hizo sin laboratorio de humanidades digitales y con herramientas abiertas o construibles con pocos recursos. El flujo es replicable, pero exige formación filológica previa, porque automatiza operaciones sin sustituir el juicio ecdótico.

## Qué contiene la edición

Los siguientes conteos se verificaron comparando el HTML con el XML fuente (ver `LEEME.txt`):

- 30 capítulos, 51 secciones y 2409 párrafos.
- 803 notas explicativas, 339 entradas de glosario y 71 referencias bibliográficas.
- 861 entradas del aparato crítico (aparato externo con enlaces bidireccionales entre texto y aparato).
- 430 facsímiles locales, entre ellos los del impreso de 1896.
- Colación de los nueve testimonios, en HTML aparte (`colacion.html`).

**Novedades de la 2.0 respecto de la 1.0:**

- **Manuscrito.** Integra las 15 hojas conservadas del manuscrito autógrafo de 1895 (capítulo II, «Historia antigua»), enlazadas página a página con el impreso de 1896 en un visor sinóptico. El manuscrito es una capa facsimilar todavía sin transcribir ni colacionar.
- **Interfaz.** Es responsiva y tiene fichas emergentes que funcionan al tacto, búsqueda sin tildes (Ctrl+K), tres apariencias (papel, claro, noche), tipografía EB Garamond autoalojada y el aparato crítico por testimonio.
- **Esquema.** Documenta el esquema TEI en un ODD propio, con reglas de integridad.
- **Instalación.** Se instala como PWA, funciona sin conexión y trae una carcasa de Android.

## Metodología de codificación

La fuente maestra es [`FrutosDigital_facs_M.xml`](FrutosDigital_facs_M.xml), en TEI P5. Las variantes se codifican con un **método híbrido**: aparato externo en `<back>/<listApp>` y marcas `<seg type="app" xml:id>` en el cuerpo del texto, con enlaces bidireccionales mediante `@corresp`. Los criterios editoriales siguen la *Ortografía de la lengua española* (RAE, 2010). El texto se fija con acentuación y puntuación actuales y conserva el *usus scribendi* (por ejemplo, los laísmos del texto base). El esquema está documentado en [`ODD/FrutosDigital_ODD.xml`](ODD/FrutosDigital_ODD.xml).

## Estructura del repositorio

| Ruta | Contenido |
|---|---|
| `index.html` | La edición (generada a partir del XML y la XSL) |
| `colacion.html` | Colación de los nueve testimonios (salida de LERA/CollateX) |
| `v1/` | FrutosDigital 1.0, conservada sin modificar (trazabilidad) |
| `FrutosDigital_facs_M.xml` | Fuente maestra TEI P5 |
| `frutos.xsl` | Transformación XSLT 1.0 a HTML |
| `frutos.css`, `frutos.js` | Apariencia y consultas/navegación |
| `Regenerar.ps1` | Regenera `index.html` en Windows |
| `Actualizar-SW.ps1` | Actualiza la huella de caché del service worker y sincroniza Android |
| `ODD/` | Esquema TEI documentado |
| `facsimiles/` | Imágenes: `1896/` (impreso) y `manuscrito/` |
| `fonts/`, `icono/` | EB Garamond autoalojada, logo e iconos |
| `sw.js`, `manifest.webmanifest` | Service worker y manifiesto (PWA) |
| `android/` | Proyecto Android (carcasa WebView); ver `android/COMO_COMPILAR.md` |
| `scripts/` | Scripts de análisis y conversión TEI de otro proyecto de investigación |
| `LEEME.txt` | Guía de uso y comprobaciones |

## Usar y mantener

**Leer sin instalar nada.** Descarga el repositorio, déjalo completo y abre `index.html`. Para instalarlo como aplicación hay que servirlo por http/https, como en GitHub Pages: Chrome o Edge muestran el icono de instalar y el celular ofrece «Agregar a pantalla de inicio».

**Regenerar tras editar el XML o la XSL (Windows):**

```powershell
powershell -ExecutionPolicy Bypass -File .\Regenerar.ps1
```

Cambiar solo CSS o JS no requiere regenerar `index.html`, pero sí actualizar la huella de caché del service worker. Si no, quien instaló la PWA sigue viendo la copia anterior:

```powershell
powershell -ExecutionPolicy Bypass -File .\Actualizar-SW.ps1 -Android
```

El script recalcula `CACHE_NAME` en `sw.js` (los primeros 12 caracteres hexadecimales del SHA-256 de `frutos.css`, `frutos.js` e `index.html`) y, con `-Android`, copia los archivos web a `android/app/src/main/assets/frutos/`.

**Vista previa local:**

```powershell
python -m http.server 8000
```

## Publicaciones y difusión

Según la tesis y la edición:

- Capítulo de libro en Peter Lang (2024): «*Recensio* para una edición crítico-genética digital de *Frutos de mi tierra*».
- Capítulo en Iberoamericana/Vervuert (2026): «De la filología del texto impreso a las humanidades digitales: FrutosDigital, edición crítico-genética digital de *Frutos de mi tierra* de Tomás Carrasquilla».
- Presentación en la TEI Conference and Members' Meeting 2024 y en el Certamen de seminarios Duques de Soria 2024–2025.
- Datos derivados (XML-TEI, ODD, scripts y documentación) en la [comunidad de Zenodo Frutos-Digital](https://zenodo.org/communities/frutos-digital), cada uno con DOI propio.

La investigación se enmarcó en el proyecto CODI n.º 2020-34066, «Estudio previo y edición crítica de las novelas mayores de Tomás Carrasquilla» (grupo GEL), y en «Digitalización y análisis de transferencias culturales en revistas literarias colombianas (1892–1950)» (UdeA, DFG, Colombia: Tradiciones de la Palabra). Hubo cooperación académica con la Universidad de Tubinga.

## Declaración de uso de IA

La edición crítica (establecimiento del texto, colación, criterios ecdóticos, valoración de variantes) y la codificación XML-TEI son trabajo del editor y están documentadas en la tesis. Para la versión 2.0 se usó el asistente de IA Claude (Anthropic) como apoyo de programación. El historial de commits se consolidó en un único commit el 6 de diciembre de 2026.

## Autoría y licencia

- **Autor de la obra:** Tomás Carrasquilla.
- **Edición crítica y tesis:** Juan Esteban Hincapié Atehortúa, Universidad de Antioquia.
- **Perfiles:** [ORCID](https://orcid.org/0000-0002-1733-5865) · [Google Scholar](https://scholar.google.com/citations?hl=es&view_op=list_works&authuser=1&user=Mog-3swAAAAJ) · [CvLAC](https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0001625335&lang=es)
- **Licencia de la edición:** [Creative Commons Atribución 4.0 Internacional](https://creativecommons.org/licenses/by/4.0/).
- **Repositorio de la primera versión:** [estebanaeiou/FrutosDigital](https://github.com/estebanaeiou/FrutosDigital).
