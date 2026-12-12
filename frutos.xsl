<?xml version='1.0' encoding='UTF-8'?>
<xsl:stylesheet xmlns:xsl="http://www.w3.org/1999/XSL/Transform" xmlns:tei="http://www.tei-c.org/ns/1.0" version="1.0" exclude-result-prefixes="tei">
    <xsl:output method="html" indent="yes" encoding="UTF-8"/>
    <xsl:key name="noterefs" match="tei:body//tei:ref" use="@target"/><xsl:key name="apprefs" match="tei:seg[@type='app']" use="@corresp"/><xsl:key name="glossary" match="tei:item" use="tei:term/@xml:id"/><xsl:key name="glossaryLower" match="tei:item" use="translate(tei:term/@xml:id,'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz')"/>
    <xsl:key name="notes" match="tei:note" use="@xml:id"/>
    <xsl:key name="apparatus" match="tei:app" use="@xml:id"/>
    <xsl:key name="facsimile" match="tei:graphic" use="@xml:id"/>
    <xsl:template match="/">
<html lang="es"><head><meta charset="UTF-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<meta name="description" content="Frutos de mi tierra, de Tomás Carrasquilla. Edición crítico-genética digital de Juan Esteban Hincapié Atehortúa: texto, notas, variantes y facsímiles."/>
<meta name="color-scheme" content="light dark"/><title>Frutos de mi tierra · Edición crítico-genética digital</title>
<link rel="manifest" href="manifest.webmanifest"/><link rel="apple-touch-icon" href="icono/apple-180.png"/><meta name="theme-color" content="#674133"/>
<link rel="stylesheet" href="frutos.css"/><script src="frutos.js" defer="defer"/></head>
<body>
<a class="skip-link" href="#reading">Saltar al texto</a>
<header class="masthead"><button id="menuToggle" class="icon-button menu-toggle" aria-label="Abrir índice" aria-controls="sidebar" aria-expanded="false">☰</button>
<a class="book-brand" href="#chap_1"><span>Frutos de mi tierra</span><small>TOMÁS CARRASQUILLA</small></a>
<div class="edition-label">EDICIÓN CRÍTICO-GENÉTICA DIGITAL<span>Juan Esteban Hincapié Atehortúa</span></div>
<button id="searchOpen" class="search-launch" aria-label="Buscar en la edición"><span aria-hidden="true">⌕</span> Buscar <kbd>Ctrl K</kbd></button>
<img class="brand-logo" src="icono/logo.png" alt="FrutosDigital" width="64" height="64"/>
</header>
<div id="navShade" class="nav-shade" hidden="hidden"/>
<aside id="sidebar" aria-label="Índice de la edición">
<div class="sidebar-top"><span class="eyebrow">LA OBRA</span><h2>Índice de lectura</h2><label class="filter-label" for="chapterFilter">Encontrar capítulo</label><input id="chapterFilter" type="search" placeholder="Número o título…" autocomplete="off"/></div>
<nav class="chapter-nav" aria-label="Capítulos"><ol id="chapterList">
<xsl:for-each select="//tei:body/tei:div[@type='chap']"><li><a href="#{@xml:id}"><span class="chapter-number"><xsl:value-of select="format-number(@n,'00')"/></span><span><xsl:value-of select="normalize-space(substring-after(tei:head/text()[1], ':'))"/></span></a></li></xsl:for-each>
</ol><p id="chapterEmpty" hidden="hidden">No hay capítulos con ese nombre.</p></nav>
<nav class="resource-nav" aria-label="Materiales de edición"><span class="eyebrow">EXPLORAR LA EDICIÓN</span>
<a href="#facsimile">Facsímiles <span>↗</span></a><a href="#notes">Notas explicativas <span><xsl:value-of select="count(//tei:back//tei:note)"/></span></a>
<a href="#apparatus">Aparato crítico <span><xsl:value-of select="count(//tei:back//tei:app)"/></span></a><a href="#glossary">Glosario <span><xsl:value-of select="count(//tei:back//tei:item)"/></span></a><a href="colacion.html">Colación <span>↗</span></a>
<a href="#bibliography">Bibliografía <span>↗</span></a><a href="#about">Sobre esta edición <span>↗</span></a><a href="#profile">Perfil académico <span>↗</span></a><a href="#frutosdigital2">FrutosDigital 2.0 <span>↗</span></a><a href="#v1">FrutosDigital 1.0 <span>↗</span></a></nav>
<div class="sidebar-bottom">UNIVERSIDAD DE ANTIOQUIA<span>Medellín · 2025</span></div>
</aside>
<div class="workspace">
<div class="reading-toolbar"><div class="view-options" role="group" aria-label="Vista de lectura"><button id="viewReading" aria-pressed="false">Lectura</button><button id="viewCompare" aria-pressed="true">Texto + facsímil</button><button id="viewXml" aria-pressed="false" data-tip="Leer el XML-TEI del capítulo">XML</button></div>
<div class="reading-options"><button id="toggleNotes" aria-pressed="true" data-tip="Mostrar u ocultar llamadas de notas">Notas</button><button id="toggleVariants" aria-pressed="true" data-tip="Resaltar variantes del aparato crítico">Variantes</button><details class="settings"><summary aria-label="Preferencias de lectura">Aa</summary><div class="settings-panel"><span class="eyebrow">LECTURA A TU MEDIDA</span><label for="fontSize">Tamaño del texto</label><input id="fontSize" type="range" min="17" max="28" value="20"/><label for="theme">Apariencia</label><select id="theme"><option value="paper">Papel</option><option value="light">Claro</option><option value="dark">Noche</option></select><button id="printPage">Imprimir capítulo</button></div></details></div></div>
<div class="progress-track" aria-hidden="true"><div id="readingProgress"/></div>
<div class="edition-layout">
<main id="reading" tabindex="-1">
<xsl:apply-templates select="//tei:text/tei:body/tei:div"/>
<section id="facsimile" class="resource-section"><p class="eyebrow">ARCHIVO VISUAL</p><h2>Facsímiles</h2>
<p>Consulta el impreso de 1896 y las hojas conservadas del manuscrito autógrafo. Selecciona una página para leer el texto junto a su imagen.</p>
<p class="offline-bar"><button type="button" id="saveOffline" hidden="hidden">Guardar la edición completa para leer sin conexión</button><span id="saveOfflineStatus" role="status"></span></p>
<h3>Edición de 1896 <span class="witness-tag">A</span></h3><p>Bogotá, Imprenta Oficial. Ejemplar digitalizado por Internet Archive (University of Toronto, 2010).</p>
<nav class="facs-indice" aria-label="Páginas del impreso"><xsl:for-each select="//tei:facsimile[@xml:id='facs_A']/tei:graphic"><a href="#pb_{@n}" aria-label="Página {@n}"><xsl:value-of select="@n"/></a></xsl:for-each></nav>
<h3>Manuscrito autógrafo <span class="witness-tag">M</span></h3><p>Quince hojas del capítulo II, «Historia antigua», enlazadas al texto por el párrafo donde comienza cada hoja. El manuscrito se ofrece como capa facsimilar; su transcripción y colación están pendientes y no se incorpora todavía al aparato crítico.</p>
<nav class="facs-indice" aria-label="Hojas del capítulo II"><xsl:for-each select="//tei:facsimile[@xml:id='facs_M']/tei:graphic[starts-with(@n,'f')]"><a href="#pb_M_{@n}"><xsl:value-of select="@n"/></a></xsl:for-each></nav>
</section>
<xsl:apply-templates select="//tei:text/tei:back/tei:div"/>
<section id="about" class="resource-section"><p class="eyebrow">LA EDICIÓN</p><h2>Sobre esta edición</h2><p class="about-title"><i>Frutos de mi tierra</i><br/>Tomás Carrasquilla</p><p>Edición crítico-genética digital de <strong>Juan Esteban Hincapié Atehortúa</strong>. Universidad de Antioquia, Medellín, 2025.</p>
<h3>Criterios y metodología</h3><xsl:apply-templates select="//tei:encodingDesc/tei:projectDesc/tei:p"/><details class="editorial-criteria"><summary>Criterios editoriales de la fuente</summary><xsl:apply-templates select="//tei:encodingDesc/tei:editorialDecl/node()"/></details>
<h3>Testimonios</h3><xsl:for-each select="//tei:sourceDesc/tei:listWit/tei:witness"><p><strong class="witness-tag"><xsl:value-of select="@xml:id"/></strong><xsl:text> </xsl:text><xsl:apply-templates select="tei:bibl"/></p></xsl:for-each>
<h3>Contexto doctoral y publicaciones</h3><p>Esta edición es parte de la tesis doctoral de <strong>Juan Esteban Hincapié Atehortúa</strong> (Doctorado en Literatura, Facultad de Comunicaciones y Filología, Universidad de Antioquia), dirigida por el <strong>Dr. Edwin Carvajal Córdoba</strong> y la <strong>Dra. Ana María Agudelo Ochoa</strong>, dentro de dos proyectos de investigación: el n.º 2020-34066, «Estudio previo y edición crítica de las novelas mayores de Tomás Carrasquilla», financiado por el Comité para el Desarrollo de la Investigación (CODI) de la Universidad de Antioquia y respaldado por el programa de Estrategia de Sostenibilidad 2020–2021 del grupo de investigación Estudios Literarios (GEL); y <i>Digitalización y análisis de transferencias culturales en revistas literarias colombianas</i> (1892–1950), financiado por la Universidad de Antioquia (UdeA), la Deutsche Forschungsgemeinschaft (DFG) y Colombia: Tradiciones de la Palabra (CTP).</p>
<p>El método articula la crítica textual hispánica de tradición clásica (<i>recensio</i>, <i>constitutio textus</i>, <i>dispositio textus</i>: Blecua 1983, Pérez Priego 2011, Carvajal 2017) con el paradigma ecdótico digital (captura, remediación y codificación TEI-XML: Allés-Torrent 2020). La herramienta digital se subordina al principio disciplinar ecdótico: documenta una decisión filológica, no la sustituye.</p>
<p>El archivo maestro TEI-XML, la hoja XSLT, el ODD y el esquema RelaxNG de la edición completa se conservan con DOI propio en el repositorio <a href="https://zenodo.org/communities/frutos-digital" target="_blank" rel="noopener noreferrer">Zenodo · frutos-digital ↗</a>. La investigación se ha presentado como capítulo de libro en Peter Lang (2024, «<i>Recensio</i> para una edición crítico-genética digital de <i>Frutos de mi tierra</i>») y en Iberoamericana/Vervuert (2026, «De la filología del texto impreso a las humanidades digitales: FrutosDigital, edición crítico-genética digital de <i>Frutos de mi tierra</i> de Tomás Carrasquilla»).</p>
<h3>Fuente de la edición</h3><p><a href="colacion.html">Ver colación de los nueve testimonios</a> · <a href="FrutosDigital_facs_M.xml" download="download">Descargar XML TEI</a> · <a href="https://github.com/estebanaeiou/FrutosDigital" target="_blank" rel="noopener noreferrer">Proyecto en GitHub ↗</a></p><p><xsl:value-of select="//tei:availability/tei:licence"/></p><p><a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener noreferrer">Creative Commons Atribución 4.0 Internacional</a></p></section>
<section id="profile" class="resource-section"><p class="eyebrow">EL EDITOR</p><h2>Perfil académico</h2>
<p class="about-title">Juan Esteban Hincapié Atehortúa</p>
<p>Doctor en Literatura por la Universidad de Antioquia (Facultad de Comunicaciones y Filología), donde investiga en el cruce entre la crítica textual hispánica y las humanidades digitales. Autor de FrutosDigital, la primera edición crítico-genética digital de una novela colombiana, resultado de su tesis doctoral sobre <i>Frutos de mi tierra</i> de Tomás Carrasquilla. Ha enseñado edición crítica en la Universidad de Antioquia (2021-2024) y edición digital en la Universidad EAFIT (2024-actualidad), y ha presentado este trabajo en encuentros como la <i>TEI Conference and Members' Meeting</i> (2024) y el Certamen de seminarios duques de Soria de hispanismo internacional (2024-2025), entre otros. Su investigación se apoya en el Grupo de Estudios Literarios (GEL) de la Universidad de Antioquia y en la cooperación académica con la Universidad de Tubinga.</p>
<p>Capítulos de libro: «<i>Recensio</i> para una edición crítico-genética digital de <i>Frutos de mi tierra</i>» (Peter Lang, 2024) y «De la filología del texto impreso a las humanidades digitales: FrutosDigital, edición crítico-genética digital de <i>Frutos de mi tierra</i> de Tomás Carrasquilla» (Iberoamericana/Vervuert, 2026).</p>
<h3>Comunidad en Zenodo</h3>
<p>La comunidad <i>FrutosDigital</i> reúne en Zenodo los materiales de investigación que sustentan la edición: el archivo maestro XML-TEI, el ODD y el esquema Relax NG derivado, la hoja de transformación XSLT 1.0, la colación de los nueve testimonios (A–I, 1896–2008) hecha con LERA, un flujo reproducible en Python para convertir &lt;lg&gt; y &lt;l&gt; en &lt;p&gt; y la matriz de la pesquisa bibliográfica. A mayo de 2026 son siete depósitos de Juan Esteban Hincapié Atehortúa, asociados a la Universidad de Antioquia y descritos en inglés. <a href="https://zenodo.org/communities/frutos-digital/" target="_blank" rel="noopener noreferrer">Ver la comunidad ↗</a></p>
<h3>Declaración de uso de IA</h3>
<p>La edición crítica (establecimiento del texto, colación, criterios ecdóticos, valoración de variantes) y la codificación XML-TEI son trabajo del editor y están documentadas en la tesis. Para la versión 2.0 se usó el asistente de IA Claude (Anthropic) como apoyo de programación. El historial de commits se consolidó en un único commit el 6 de diciembre de 2026.</p>
<h3>Perfiles</h3>
<p><a href="https://scholar.google.com/citations?hl=es&amp;view_op=list_works&amp;authuser=1&amp;user=Mog-3swAAAAJ" target="_blank" rel="noopener noreferrer">Google Scholar ↗</a></p>
<p><a href="https://scienti.minciencias.gov.co/cvlac/visualizador/generarCurriculoCv.do?cod_rh=0001625335&amp;lang=es" target="_blank" rel="noopener noreferrer">CvLAC ↗</a></p>
<p><a href="https://orcid.org/0000-0002-1733-5865" target="_blank" rel="noopener noreferrer">ORCID ↗</a></p>
<p><a href="https://zenodo.org/communities/frutos-digital/" target="_blank" rel="noopener noreferrer">Comunidad FrutosDigital en Zenodo ↗</a></p>
</section>
<section id="frutosdigital2" class="resource-section"><p class="eyebrow">CONTINUIDAD</p><h2>FrutosDigital 2.0</h2>
<p class="about-title">De la tesis a 2.0: una línea de proyección ya declarada</p>
<p>Las conclusiones de la tesis doctoral no dejan el futuro del proyecto abierto en abstracto: nombran dos líneas de proyección concretas. La primera —la integración de facsímiles digitales— es la que esta edición, 2.0, ya ejecuta: las quince hojas conservadas del manuscrito autógrafo de 1895 (capítulo II, «Historia antigua»), enlazadas al texto página por página junto al impreso de 1896, en un visor sinóptico que permite alternar entre ambos testimonios sin salir de la lectura. Se ofrecen, como precisa la tesis, como capa facsimilar todavía no colacionada: el manuscrito se ve, pero su transcripción y cotejo con el aparato crítico siguen pendientes.</p>
<h3>Lo que cambia en la capa de publicación</h3>
<p><strong>Tooltips.</strong> La tesis documenta un sistema de avisos por hover (clases <i>tooltip</i>/<i>tooltiptext</i> en el CSS). Para esta revisión, esa clase seguía en el CSS pero ningún elemento del HTML publicado la usaba: código muerto de una implementación anterior de ese mismo mecanismo. 2.0 lo sustituye por un componente propio, visible con mouse o trackpad; en pantallas táctiles, el toque sigue abriendo directamente la consulta completa.</p>
<p><strong>Glosario.</strong> Veintisiete llamadas a veinticinco términos apuntaban a una entrada inexistente en el glosario de la fuente —una incidencia ya documentada del original—. 2.0 deja de presentarlas como enlace: queda la palabra, sin marca ni consulta. El TEI no se modifica.</p>
<p><strong>Aparato crítico.</strong> El principio de codificación no cambia (lema y lecturas por testimonio, identificadas con @wit); lo que cambia es la presentación: de un párrafo corrido separado por barras a una fila por testimonio.</p>
<p><strong>Un ODD propio.</strong> Las conclusiones señalan como limitación que el ODD original documentaba el esquema «a partir de especificaciones genéricas, sin desarrollar declaraciones propias [...] ni reglas de control de calidad». 2.0 aporta su propio ODD, en ese mismo espíritu: <i>elementSpec</i> propios y reglas Schematron de integridad, verificadas contra la fuente real, que además documentan la capa facsimilar (facsimile, graphic, pb).</p>
<h3>Acceso sin barreras</h3>
<p>La tesis plantea el acceso abierto como condición de circulación, no como cortesía. 2.0 extiende ese principio a la conectividad: la edición se puede instalar como aplicación web (PWA) y usarse íntegramente sin conexión —texto, notas, aparato, glosario y los facsímiles— una vez descargada, y compila también como app de Android sin permiso de Internet en el manifiesto.</p>
<p class="about-title">La edición, entendida como proceso antes que como producto, no se cierra con la tesis: se abre con ella. FrutosDigital 2.0 es una instancia de esa apertura.</p>
</section>
<section id="v1" class="resource-section"><p class="eyebrow">TRAZABILIDAD</p><h2>FrutosDigital 1.0</h2>
<p class="about-title">La primera publicación, conservada tal como se hizo</p>
<p>FrutosDigital nació como una edición publicada en WordPress durante la redacción de la tesis doctoral. Esa versión se conserva aquí sin modificar, para que pueda verse el recorrido del proyecto: lo que fue la 1.0 y lo que la 2.0 conserva, corrige o agrega. El HTML procede del repositorio del proyecto (<a href="https://github.com/estebanaeiou/FrutosDigital" target="_blank" rel="noopener noreferrer">estebanaeiou/FrutosDigital</a>, archivo <i>FrutosDigital.HTML</i>) y se muestra a continuación en su propia hoja de estilos. Tipografías y logotipo los carga de Internet, como en su publicación original.</p>
<p class="v1-actions"><a class="v1-button" href="v1/index.html" target="_blank" rel="noopener noreferrer">Abrir la 1.0 en una pestaña nueva ↗</a><a class="v1-button" href="https://frutosdigital.wordpress.com/" target="_blank" rel="noopener noreferrer">Sitio original en WordPress ↗</a></p>
<iframe class="v1-frame" src="v1/index.html" title="FrutosDigital 1.0, tal como se publicó" loading="lazy"/>
<h3>De la 1.0 a la 2.0</h3>
<p><strong>Plataforma.</strong> De un sitio en WordPress con el HTML de la fijación y la colación alojados aparte, a una edición estática, instalable y que funciona sin conexión.</p>
<p><strong>Manuscrito.</strong> La 2.0 incorpora las quince hojas conservadas del manuscrito autógrafo de 1895 como capa facsimilar enlazada página a página con el impreso de 1896.</p>
<p><strong>Aparato crítico.</strong> El método de codificación no cambia; la presentación pasa de un párrafo corrido a una fila por testimonio. La propuesta del <i>&lt;back&gt;</i> puede inspeccionarse en el XML desde el aparato crítico.</p>
<p><strong>Colación.</strong> El HTML de la colación se integra en la 2.0 con la paleta y la tipografía de la edición: <a href="colacion.html">ver colación</a>.</p>
</section>
<div id="xmlReader" class="xml-reader"><div class="xml-reader-head"><div><span class="eyebrow">XML-TEI · LECTURA DEL CÓDIGO</span><h2 id="xmlReaderTitle">XML del capítulo</h2></div><div class="xml-reader-actions"><button type="button" class="xml-open" data-xml="back">Ver la propuesta del &lt;back&gt;</button><a href="FrutosDigital_facs_M.xml" download="download">Descargar el XML completo</a></div></div><p class="xml-intro">Así está codificado este capítulo en la fuente. Cada &lt;seg type="app"&gt; lleva en @corresp el identificador de su entrada en &lt;back&gt;; las llamadas a nota (&lt;ref&gt;) apuntan con @target. Pulsa un identificador subrayado, como #app2 o #note1, para ver la entrada enlazada.</p><pre id="xmlReaderCode"><code/></pre></div>
<nav class="chapter-pagination" aria-label="Continuar lectura"><a id="previousChapter" href="#chap_1">← Anterior</a><span id="chapterPosition"/><a id="nextChapter" href="#chap_2">Siguiente →</a></nav>
<footer class="edition-footer">Frutos de mi tierra <span>Edición crítico-genética digital · 2025</span></footer>
</main>
<aside id="facsimileViewer" aria-label="Visor de facsímiles"><div class="viewer-sticky"><div class="viewer-heading"><span class="eyebrow">EL DOCUMENTO</span><span id="pageIndicator"/></div><h2 id="viewerTitle">Edición de 1896</h2><div id="witnessTabs" class="witness-tabs" role="group" aria-label="Imagen de esta página"/><button id="zoomOpen" class="document-image" aria-label="Ampliar facsímil"><img id="currentFacsimile" alt=""/><span>↗ Ampliar imagen</span></button><p id="imageError" hidden="hidden">No se pudo cargar esta imagen. Las demás páginas siguen disponibles.</p><div class="viewer-caption"><span id="facsimileCaption"/><a id="imageOriginal" href="#" target="_blank" rel="noopener noreferrer" aria-label="Abrir imagen original">↗</a></div><p class="viewer-help">La imagen acompaña tu lugar de lectura.</p><div class="viewer-page-nav"><button id="previousPage" aria-label="Página anterior">←</button><label for="pageJump">Página</label><input id="pageJump" type="number" min="1" max="414" value="1"/><button id="goPage">Ir</button><button id="nextPage" aria-label="Página siguiente">→</button></div></div></aside>
</div></div>
<dialog id="annotationDialog" class="annotation-dialog"><div class="dialog-heading"><span id="annotationType" class="eyebrow">NOTA EXPLICATIVA</span><button class="icon-button" data-close="annotationDialog" aria-label="Cerrar consulta">×</button></div><div id="annotationContent"/><div class="annotation-actions"><button id="annotationBack" hidden="hidden">← Consulta anterior</button><button id="annotationXml" type="button" hidden="hidden">Ver XML</button><a id="annotationSource" href="#notes">Ver en la edición →</a></div></dialog>
<dialog id="xmlDialog" class="annotation-dialog xml-dialog"><div class="dialog-heading"><span id="xmlEyebrow" class="eyebrow">XML-TEI · FUENTE</span><button class="icon-button" data-close="xmlDialog" aria-label="Cerrar XML">×</button></div><div id="xmlContent"/><div class="annotation-actions"><button id="xmlCopy" type="button">Copiar XML</button><a id="xmlDownload" href="FrutosDigital_facs_M.xml" download="download">Descargar el XML completo</a></div></dialog>
<dialog id="searchDialog" class="search-dialog"><div class="dialog-heading"><h2>Buscar en la edición</h2><button class="icon-button" data-close="searchDialog" aria-label="Cerrar búsqueda">×</button></div><label for="editionSearch">Palabra o expresión</label><input id="editionSearch" type="search" placeholder="Por ejemplo: Mónica, cacao, Medellín…" autocomplete="off"/><p id="searchStatus" role="status">Busca en el texto, las notas, las variantes y el glosario.</p><div id="searchResults"/></dialog>
<dialog id="imageDialog" class="image-dialog"><div class="dialog-heading"><p id="zoomCaption">Facsímil</p><div class="zoom-controls"><button id="zoomOut" aria-label="Reducir imagen">−</button><output id="zoomLevel">100%</output><button id="zoomIn" aria-label="Aumentar imagen">+</button><button id="zoomReset">Ajustar</button><button class="icon-button" data-close="imageDialog" aria-label="Cerrar imagen">×</button></div></div><div id="zoomStage"><img id="zoomImage" alt=""/></div></dialog>
<div id="liveStatus" class="sr-only" role="status" aria-live="polite"/>
<noscript><p class="no-script">Activa JavaScript para usar el buscador y el visor sincronizado. Puedes recorrer el texto completo y sus notas con el índice.</p></noscript>
<script>if('serviceWorker' in navigator){try{navigator.serviceWorker.register('sw.js')}catch(e){}}</script>
</body></html></xsl:template><xsl:template match="tei:div[@type = 'chap']">
        <section id="{@xml:id}" class="chapter" data-number="{@n}">
            <p class="eyebrow chapter-kicker">LA NOVELA · CAPÍTULO <xsl:value-of select="@n"/></p><h2>
                <xsl:value-of select="substring-after(tei:head[@type = 'level2']/text()[1], ':')"/>
            <xsl:apply-templates select="tei:head[@type = 'level2']/node()[position() &gt; 1]"/></h2>
            <xsl:apply-templates select="tei:pb|tei:p" mode="sinoptic"/>
            <xsl:for-each select="tei:div[@type = 'sec']">
                <div class="section" id="{@xml:id}">
                    <xsl:if test="normalize-space(translate(tei:head[@type = 'level3'], '&#160;', ' '))">
                        <h3>
                            <xsl:value-of select="tei:head[@type = 'level3']"/>
                        </h3>
                    </xsl:if>
                    <xsl:apply-templates select="tei:pb|tei:p" mode="sinoptic"/>
                </div>
            </xsl:for-each>
        </section>
    </xsl:template>
    <xsl:template match="tei:div[@xml:id = 'notes' and @place = 'foot']">
        <section id="{@xml:id}" class="resource-section">
            <h2>Notas explicativas</h2>
            <xsl:apply-templates/>
        </section>
    </xsl:template>
    <xsl:template match="tei:note">
        <p id="{@xml:id}">
            <a>
                <xsl:if test="key('noterefs', concat('#', @xml:id))[1]/@xml:id"><xsl:attribute name="href">#<xsl:value-of select="key('noterefs', concat('#', @xml:id))[1]/@xml:id"/></xsl:attribute></xsl:if><b><xsl:value-of select="@n"/>.</b>
            </a>
            <xsl:text> </xsl:text>
            <xsl:apply-templates/>
        </p>
    </xsl:template>
    <xsl:template match="tei:hi">
        <xsl:choose>
            <xsl:when test="@rend='italic' or contains(concat(' ', normalize-space(@rend), ' '), ' italic ')">
                <i><xsl:apply-templates/></i>
            </xsl:when>
            <xsl:when test="@rend='bold' or contains(concat(' ', normalize-space(@rend), ' '), ' bold ')">
                <b><xsl:apply-templates/></b>
            </xsl:when>
            <xsl:otherwise>
                <span class="hi"><xsl:apply-templates/></span>
            </xsl:otherwise>
        </xsl:choose>
    </xsl:template>
    <xsl:template match="tei:ref"><xsl:choose><xsl:when test="starts-with(@target,'#note')"><a href="{@target}" class="note annotation-link" id="{@xml:id}" aria-label="Nota {@n}"><sup><xsl:apply-templates/></sup></a></xsl:when><xsl:otherwise><a href="{@target}"><xsl:choose><xsl:when test="normalize-space(.)"><xsl:apply-templates/></xsl:when><xsl:otherwise><span class="external-source-label">Consultar fuente ↗</span></xsl:otherwise></xsl:choose></a></xsl:otherwise></xsl:choose></xsl:template><xsl:template match="tei:div[@xml:id = 'apparatus']">
        <section id="apparatus" class="resource-section">
            <h2>
                <xsl:value-of select="tei:head"/>
            </h2>
            <p class="xml-bar"><button type="button" class="xml-open" data-xml="back">Ver la propuesta del &lt;back&gt; en XML</button><span>Cómo se codifica el aparato: entradas externas en &lt;back&gt;, enlazadas con el texto.</span></p>
            <xsl:apply-templates select="tei:listApp/tei:app"/>
        </section>
    </xsl:template>
    <xsl:template match="tei:app">
        <p id="{@xml:id}" class="app-entry">
            <a class="app-lemma">
                <xsl:if test="key('apprefs', concat('#', @xml:id))[1]/@xml:id"><xsl:attribute name="href">#<xsl:value-of select="key('apprefs', concat('#', @xml:id))[1]/@xml:id"/></xsl:attribute></xsl:if>
                <b><xsl:value-of select="tei:lem"/></b>
                <xsl:if test="normalize-space(tei:lem/@wit)"><span class="witness-tag"><xsl:value-of select="tei:lem/@wit"/></span></xsl:if>
            </a>
            <span class="app-readings">
                <xsl:for-each select="tei:rdg">
                    <span class="app-reading"><b class="app-wit"><xsl:value-of select="translate(@wit, '#', '')"/></b><xsl:text> </xsl:text><xsl:value-of select="."/></span>
                </xsl:for-each>
            </span>
        </p>
    </xsl:template>
    <xsl:template match="tei:seg[@type = 'app']"><span data-target="{@corresp}" class="crit-app annotation-link" id="{@xml:id}" tabindex="0" role="button" aria-label="Consultar variante textual" data-tip="Consultar variante textual"><xsl:apply-templates/></span></xsl:template><xsl:template match="tei:div[@type = 'glossary']">
        <section id="glossary" class="resource-section">
            <h2>Glosario</h2>
            <xsl:apply-templates/>
        </section>
    </xsl:template>
    <xsl:template match="tei:item">
        <p id="{tei:term/@xml:id}">
            <b><xsl:value-of select="tei:term"/></b>: <xsl:value-of select="tei:gloss"/>
        </p>
    </xsl:template>
    <xsl:template match="tei:term"><xsl:choose><xsl:when test="@corresp and .//tei:seg[@type = 'app'] and key('glossaryLower', translate(substring-after(@corresp, '#'),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))"><span class="gloss-host"><xsl:apply-templates/></span><a href="{@corresp}" class="gloss gloss-mark annotation-link" aria-label="Consultar glosario" data-tip="Consultar glosario">ᵍ</a></xsl:when><xsl:when test="@corresp and key('glossaryLower', translate(substring-after(@corresp, '#'),'ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'))"><a href="{@corresp}" class="gloss annotation-link" data-tip="Consultar glosario"><xsl:apply-templates/></a></xsl:when><xsl:otherwise><span><xsl:apply-templates/></span></xsl:otherwise></xsl:choose></xsl:template><xsl:template match="tei:div[@type = 'bibliography']">
        <section id="bibliography" class="resource-section">
            <h2>Bibliografía</h2>
            <xsl:apply-templates/>
        </section>
    </xsl:template>
    <xsl:template match="tei:listBibl/tei:bibl">
        <p id="{@xml:id}">
            <xsl:apply-templates/>
        </p>
    </xsl:template>
    <xsl:template match="tei:p"><p><xsl:if test="@xml:id"><xsl:attribute name="id"><xsl:value-of select="@xml:id"/></xsl:attribute></xsl:if><xsl:apply-templates/></p></xsl:template><xsl:template match="tei:title">
        <i>
            <xsl:apply-templates/>
        </i>
    </xsl:template>
    <xsl:template match="tei:lb">
        <br/>
    </xsl:template>
    <!-- MODO SINÓPTICO: cada pb del impreso abre una fila; las hojas del
         manuscrito que caen dentro de esa página se muestran a su izquierda -->
    <xsl:template match="tei:pb[@ed = 'M']" mode="sinoptic"/>

    <xsl:template match="tei:pb" mode="sinoptic">
        <xsl:variable name="img" select="key('facsimile', substring-after(@facs, '#'))"/>
        <xsl:variable name="ms" select="following-sibling::tei:pb[@ed = 'M'][                 generate-id(preceding-sibling::tei:pb[@ed = 'A'][1]) = generate-id(current())             ]"/>
        <div id="pb_{@n}">
            <xsl:attribute name="class">
                <xsl:text>sinoptic-row</xsl:text>
                <xsl:if test="$ms"><xsl:text> con-manuscrito</xsl:text></xsl:if>
            </xsl:attribute>
            <div class="sinoptic-facs">
                <xsl:for-each select="$ms">
                    <xsl:variable name="h" select="key('facsimile', substring-after(@facs, '#'))"/>
                    <figure class="facs-figure facs-ms" id="pb_M_{@n}">
                        <a href="{$h/@url}" target="_blank" rel="noopener noreferrer">
                            <img src="{$h/@url}" alt="Hoja {@n} del manuscrito autógrafo" class="facs-img" loading="lazy" decoding="async" width="{$h/@width}" height="{$h/@height}"/>
                        </a>
                        <figcaption class="facs-caption">Hoja <xsl:value-of select="@n"/>
                            <xsl:text> — manuscrito (M)</xsl:text>
                        </figcaption>
                    </figure>
                </xsl:for-each>
                <figure class="facs-figure">
                    <a href="{$img/@url}" target="_blank" rel="noopener noreferrer">
                        <img src="{$img/@url}" alt="Facsímil de la página {@n} de la edición de 1896" class="facs-img" loading="lazy" decoding="async" width="{$img/@width}" height="{$img/@height}"/>
                    </a>
                    <figcaption class="facs-caption">Pág. <xsl:value-of select="@n"/> — <xsl:value-of select="//tei:witness[@xml:id = current()/@ed]/tei:bibl/tei:date"/>
                        <xsl:text> (</xsl:text>
                        <xsl:value-of select="@ed"/>
                        <xsl:text>)</xsl:text>
                    </figcaption>
                </figure>
            </div>
            <div class="sinoptic-text">
                <span class="pb-marca" data-tip="Página {@n} de la edición de 1896">
                    <xsl:text>[</xsl:text>
                    <xsl:value-of select="@n"/>
                    <xsl:text>]</xsl:text>
                </span>
                <xsl:apply-templates select="following-sibling::tei:p[                         generate-id(preceding-sibling::tei:pb[@ed = 'A'][1]) = generate-id(current())                     ]"/>
            </div>
        </div>
    </xsl:template>

    <!-- Párrafos sin pb previo van normales -->
    <xsl:template match="tei:p" mode="sinoptic">
        <xsl:if test="not(preceding-sibling::tei:pb[@ed = 'A'])">
            <xsl:apply-templates select="."/>
        </xsl:if>
    </xsl:template>

<xsl:template match="tei:witness/tei:bibl"><xsl:for-each select="*"><xsl:choose><xsl:when test="self::tei:note"><xsl:apply-templates select="node()"/></xsl:when><xsl:otherwise><xsl:apply-templates select="."/></xsl:otherwise></xsl:choose><xsl:if test="position()!=last()"><xsl:text>. </xsl:text></xsl:if></xsl:for-each></xsl:template></xsl:stylesheet>
