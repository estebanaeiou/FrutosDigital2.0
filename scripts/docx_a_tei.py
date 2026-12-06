"""
docx_a_tei.py
Convierte un documento Word (.docx) en un fragmento de edición crítica TEI P5,
siguiendo la arquitectura de segmentación paralela externa de FrutosDigital:

  <body>  -> <seg type="app" xml:id="a_appN" corresp="#appN">lema</seg>
  <back>  -> <app xml:id="appN" corresp="#a_appN" type="...">
               <lem>texto</lem>
               <rdg wit="#A">...</rdg>
               ...
             </app>

CONVENCIÓN DE ESTILOS DE WORD
------------------------------
Este script NO adivina variantes a partir del texto: necesita que, dentro de
Word, hayas marcado cada unidad de variación con ESTILOS DE CARÁCTER (no de
párrafo) cuyo nombre siga el patrón:

    TEI_<rol>_<testigo>[_<tipo>]

    rol      = "lema"  (la lectura que queda en el texto base / cuerpo)
             | "var"   (una lectura alterna de un testigo)
    testigo  = el código tal como aparece en <listWit> (A, B, C, M, ...)
    tipo     = SOLO en el run "lema" de cada unidad; uno de:
               orthographic | morphological | syntactic | semantic
               | typographic | pragmatic

Ejemplos de nombres de estilo de carácter creados en Word:
    TEI_lema_A_orthographic   (texto base; testigo de referencia A; variación ortográfica)
    TEI_var_B                 (lectura alterna del testigo B para esa misma unidad)
    TEI_var_C

Para que dos o más runs se agrupen en UNA sola unidad de variación (un solo
<app>/<seg>), deben quedar CONTIGUOS: sin ningún run de texto plano (ni
siquiera un espacio) entre ellos. Si quieres un separador visual en Word
para facilitar la edición (ej. " / "), aplícale también un estilo TEI_var_*
o TEI_lema_* y bórralo luego a mano en el XML, o simplemente no lo incluyas.

Los estilos de PÁRRAFO controlan la estructura (ver PARA_STYLE_MAP más abajo);
cualquier estilo no listado se trata como <p> normal.

CÓMO EMPEZAR
------------
1) Instala dependencias:
       pip install -r requirements.txt
2) Inspecciona los estilos reales de tu .docx antes de convertir:
       python docx_a_tei.py inspeccionar mi_capitulo.docx
3) Ajusta REGEX_ESTILO / PARA_STYLE_MAP si tus nombres de estilo difieren,
   o renombra los estilos en Word para que coincidan.
4) Convierte a un XML TEI independiente:
       python docx_a_tei.py convertir mi_capitulo.docx --salida mi_capitulo_TEI.xml
   o insértalo directamente en el maestro ya existente (en FrutosDigital_facs_M.xml
   el body usa divs como xml:id="chap_1_sec_1" y el aparato vive en
   xml:id="apparatus", dentro de un <listApp>):
       python docx_a_tei.py convertir mi_capitulo.docx --merge ^
           --master ..\FrutosDigital_facs_M.xml --div-id chap_1_sec_1 --back-id apparatus ^
           --testigos A,B,C,D,E,F,G,H,I ^
           --salida ..\FrutosDigital_facs_M_actualizado.xml
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

try:
    from docx import Document
except ImportError:
    sys.exit("Falta python-docx. Instala con:  pip install -r requirements.txt")

from lxml import etree

TEI_URI = "http://www.tei-c.org/ns/1.0"
XML_URI = "http://www.w3.org/XML/1998/namespace"
XML_ID = f"{{{XML_URI}}}id"
NS = {"tei": TEI_URI, "xml": XML_URI}

TIPOS_VALIDOS = {
    "orthographic", "morphological", "syntactic",
    "semantic", "typographic", "pragmatic",
}

REGEX_ESTILO = re.compile(
    r"^TEI_(lema|var)_([A-Za-z0-9]+)(?:_(" + "|".join(TIPOS_VALIDOS) + r"))?$"
)

# Estilos de PÁRRAFO -> estructura TEI. Cualquier otro estilo se trata como <p>.
PARA_STYLE_MAP = {
    "Titulo1": "div_head",
    "Heading 1": "div_head",
}


def tei(nombre):
    return f"{{{TEI_URI}}}{nombre}"


class UnidadVariacion:
    def __init__(self, numero):
        self.numero = numero
        self._lema = []
        self.tipo = None
        self.lecturas = {}  # testigo -> texto acumulado

    def agregar(self, rol, testigo, tipo, texto):
        if rol == "lema":
            self._lema.append(texto)
            if tipo:
                self.tipo = tipo
        else:
            self.lecturas[testigo] = self.lecturas.get(testigo, "") + texto

    @property
    def texto_lema(self):
        return "".join(self._lema)

    @property
    def app_id(self):
        return f"app{self.numero}"

    @property
    def seg_id(self):
        return f"a_app{self.numero}"


# ---------------------------------------------------------------------------
# Modo: inspeccionar
# ---------------------------------------------------------------------------

def inspeccionar(ruta):
    doc = Document(ruta)
    estilos_parrafo = Counter()
    estilos_caracter = Counter()
    for p in doc.paragraphs:
        estilos_parrafo[p.style.name if p.style else "(sin estilo)"] += 1
        for r in p.runs:
            if r.style and r.style.name:
                estilos_caracter[r.style.name] += 1

    print(f"Documento: {ruta}\n")
    print(f"Estilos de PÁRRAFO ({sum(estilos_parrafo.values())} párrafos):")
    for nombre, n in estilos_parrafo.most_common():
        destino = PARA_STYLE_MAP.get(nombre, "<p> (por defecto)")
        print(f"  {n:5d}  {nombre!r:30s} -> {destino}")

    print(f"\nEstilos de CARÁCTER ({sum(estilos_caracter.values())} runs con estilo):")
    if not estilos_caracter:
        print("  (ninguno: todo el texto está sin estilo de carácter)")
    for nombre, n in estilos_caracter.most_common():
        m = REGEX_ESTILO.match(nombre)
        marca = f"  -> rol={m.group(1)} testigo={m.group(2)} tipo={m.group(3)}" if m else "  (NO coincide con la convención TEI_<rol>_<testigo>[_<tipo>])"
        print(f"  {n:5d}  {nombre!r:30s}{marca}")

    print(
        "\nSi tus estilos de carácter no aparecen con la marca de coincidencia,"
        "\najusta REGEX_ESTILO en este script o renombra los estilos en Word"
        "\nantes de ejecutar 'convertir'."
    )


# ---------------------------------------------------------------------------
# Modo: convertir
# ---------------------------------------------------------------------------

def agrupar_runs_parrafo(paragraph, contador):
    """
    Recorre los runs de un párrafo y devuelve una lista de piezas:
      ("texto", str)              -> texto plano, va directo al <p>
      ("unidad", UnidadVariacion) -> unidad de variación ya completa
    `contador` es una lista de un elemento (contador mutable de IDs global).
    """
    piezas = []
    grupo_actual = None
    for run in paragraph.runs:
        nombre_estilo = run.style.name if run.style else None
        m = REGEX_ESTILO.match(nombre_estilo) if nombre_estilo else None
        if m:
            rol, testigo, tipo = m.groups()
            if grupo_actual is None:
                contador[0] += 1
                grupo_actual = UnidadVariacion(contador[0])
                piezas.append(("unidad", grupo_actual))
            grupo_actual.agregar(rol, testigo, tipo, run.text)
        else:
            grupo_actual = None  # cualquier run sin estilo TEI_* cierra el grupo
            if run.text:
                piezas.append(("texto", run.text))
    return piezas


def construir_parrafo(paragraph, contador, unidades_recolectadas, testigos_vistos):
    p = etree.Element(tei("p"))
    nodo_actual = None  # último sub-elemento añadido, para acumular .tail

    def anexar_texto(txt):
        nonlocal nodo_actual
        if nodo_actual is None:
            p.text = (p.text or "") + txt
        else:
            nodo_actual.tail = (nodo_actual.tail or "") + txt

    for tipo_pieza, valor in agrupar_runs_parrafo(paragraph, contador):
        if tipo_pieza == "texto":
            anexar_texto(valor)
        else:
            unidad = valor
            unidades_recolectadas.append(unidad)
            testigos_vistos.update(unidad.lecturas.keys())
            seg = etree.SubElement(p, tei("seg"))
            seg.set("type", "app")
            seg.set(XML_ID, unidad.seg_id)
            seg.set("corresp", f"#{unidad.app_id}")
            seg.text = unidad.texto_lema
            nodo_actual = seg
    return p


def construir_app(unidad, testigos_completos=None):
    app = etree.Element(tei("app"))
    app.set(XML_ID, unidad.app_id)
    app.set("corresp", f"#{unidad.seg_id}")
    app.set("type", unidad.tipo or "SINTIPO")

    lem = etree.SubElement(app, tei("lem"))
    lem.text = unidad.texto_lema or None

    testigos = set(unidad.lecturas.keys())
    if testigos_completos:
        testigos |= set(testigos_completos)

    for testigo in sorted(testigos):
        rdg = etree.SubElement(app, tei("rdg"))
        rdg.set("wit", f"#{testigo}")
        texto_rdg = unidad.lecturas.get(testigo)
        if texto_rdg:
            rdg.text = texto_rdg
    return app


def convertir(ruta_docx, testigos_completos=None):
    doc = Document(ruta_docx)
    contador = [0]
    unidades = []
    testigos_vistos = set()

    contenedor = etree.Element(tei("div"))
    contenedor.set("type", "chap")
    p_actual_destino = contenedor

    for paragraph in doc.paragraphs:
        texto_parrafo = paragraph.text
        nombre_estilo = paragraph.style.name if paragraph.style else None
        destino = PARA_STYLE_MAP.get(nombre_estilo)

        if destino == "div_head":
            head = etree.SubElement(contenedor, tei("head"))
            head.text = texto_parrafo
            continue

        if not texto_parrafo.strip() and not paragraph.runs:
            continue

        p = construir_parrafo(paragraph, contador, unidades, testigos_vistos)
        contenedor.append(p)

    apps = [construir_app(u, testigos_completos) for u in unidades]

    sin_tipo = [u.app_id for u in unidades if not u.tipo]
    sin_lema = [u.app_id for u in unidades if not u.texto_lema]
    print(f"Párrafos procesados: {len(doc.paragraphs)}")
    print(f"Unidades de variación creadas: {len(unidades)}")
    print(f"Testigos encontrados en el .docx: {sorted(testigos_vistos)}")
    if sin_tipo:
        print(f"AVISO: unidades sin @tipo (quedaron como 'SINTIPO'): {sin_tipo}")
    if sin_lema:
        print(f"AVISO: unidades sin texto de lema: {sin_lema}")

    return contenedor, apps


def envolver_documento_independiente(contenedor, apps):
    tei_root = etree.Element(tei("TEI"), nsmap={None: TEI_URI})

    header = etree.SubElement(tei_root, tei("teiHeader"))
    file_desc = etree.SubElement(header, tei("fileDesc"))
    title_stmt = etree.SubElement(file_desc, tei("titleStmt"))
    etree.SubElement(title_stmt, tei("title")).text = "Fragmento generado desde Word"
    publication_stmt = etree.SubElement(file_desc, tei("publicationStmt"))
    etree.SubElement(publication_stmt, tei("p")).text = "Fragmento sin publicar; generado por docx_a_tei.py"
    source_desc = etree.SubElement(file_desc, tei("sourceDesc"))
    etree.SubElement(source_desc, tei("p")).text = "Convertido automáticamente desde un documento .docx"

    text_el = etree.SubElement(tei_root, tei("text"))
    body = etree.SubElement(text_el, tei("body"))
    body.append(contenedor)

    back = etree.SubElement(text_el, tei("back"))
    back_div = etree.SubElement(back, tei("div"))
    back_div.set("type", "apparatus")
    for app in apps:
        back_div.append(app)

    return tei_root


def fusionar_en_maestro(ruta_maestro, contenedor, apps, div_id, back_id):
    arbol = etree.parse(str(ruta_maestro))
    raiz = arbol.getroot()

    destino_body = raiz.xpath(f"//tei:div[@xml:id='{div_id}']", namespaces=NS)
    if not destino_body:
        sys.exit(f"No se encontró en el maestro ningún <div xml:id=\"{div_id}\"> para el cuerpo.")
    destino_back = raiz.xpath(f"//tei:div[@xml:id='{back_id}']", namespaces=NS)
    if not destino_back:
        sys.exit(f"No se encontró en el maestro ningún <div xml:id=\"{back_id}\"> para el aparato.")

    # Si el div del aparato envuelve un <listApp>, los <app> van ahí dentro
    # (estructura real de FrutosDigital: <div xml:id="apparatus"><listApp><app.../>...).
    list_app = destino_back[0].find("tei:listApp", namespaces=NS)
    contenedor_apps = list_app if list_app is not None else destino_back[0]

    for p in list(contenedor):
        if p.tag == tei("head"):
            continue
        destino_body[0].append(p)
    for app in apps:
        contenedor_apps.append(app)

    return arbol


def siguiente_id_libre(ruta_maestro):
    arbol = etree.parse(str(ruta_maestro))
    ids = arbol.getroot().xpath("//tei:app/@xml:id", namespaces=NS)
    numeros = []
    for i in ids:
        m = re.match(r"^app(\d+)", i)
        if m:
            numeros.append(int(m.group(1)))
    return max(numeros, default=0)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="modo", required=True)

    ap_insp = sub.add_parser("inspeccionar", help="Lista los estilos de párrafo/carácter usados en el .docx")
    ap_insp.add_argument("docx")

    ap_conv = sub.add_parser("convertir", help="Convierte el .docx a TEI")
    ap_conv.add_argument("docx")
    ap_conv.add_argument("--salida", help="Ruta del XML de salida")
    ap_conv.add_argument("--testigos", help="Lista de testigos separados por coma (ej. A,B,C) para generar <rdg> vacío en los que falten")
    ap_conv.add_argument("--merge", action="store_true", help="Insertar el resultado dentro de un maestro TEI existente")
    ap_conv.add_argument("--master", help="Ruta del XML maestro (requerido con --merge)")
    ap_conv.add_argument("--div-id", help="xml:id del <div> del body donde insertar los <p> (requerido con --merge)")
    ap_conv.add_argument("--back-id", help="xml:id del <div> del back donde insertar los <app> (requerido con --merge)")
    ap_conv.add_argument("--desde-id", type=int, help="Número inicial para los nuevos appN (si no se da, se detecta automáticamente a partir de --master)")

    args = ap.parse_args()

    if args.modo == "inspeccionar":
        inspeccionar(args.docx)
        return

    testigos_completos = None
    if args.testigos:
        testigos_completos = [t.strip() for t in args.testigos.split(",") if t.strip()]

    if args.merge:
        if not (args.master and args.div_id and args.back_id):
            sys.exit("--merge requiere --master, --div-id y --back-id")
        inicio = args.desde_id if args.desde_id is not None else siguiente_id_libre(args.master)
    else:
        inicio = args.desde_id or 0

    contenedor, apps = convertir(args.docx, testigos_completos)
    # Renumerar a partir de `inicio` para no chocar con IDs ya existentes en el maestro.
    if inicio:
        for p in contenedor.iter(tei("seg")):
            n = int(re.match(r"a_app(\d+)", p.get(XML_ID)).group(1)) + inicio
            p.set(XML_ID, f"a_app{n}")
            p.set("corresp", f"#app{n}")
        for app in apps:
            n = int(re.match(r"app(\d+)", app.get(XML_ID)).group(1)) + inicio
            app.set(XML_ID, f"app{n}")
            app.set("corresp", f"#a_app{n}")

    if args.merge:
        arbol = fusionar_en_maestro(args.master, contenedor, apps, args.div_id, args.back_id)
        salida = args.salida or str(Path(args.master).with_name(Path(args.master).stem + "_actualizado.xml"))
    else:
        tei_root = envolver_documento_independiente(contenedor, apps)
        arbol = etree.ElementTree(tei_root)
        salida = args.salida or str(Path(args.docx).with_suffix(".xml"))

    # Sin pretty_print: el body mezcla texto corrido con <seg> en línea y la
    # indentación automática de lxml inserta saltos de línea/espacios DENTRO
    # de ese texto, corrompiéndolo.
    arbol.write(salida, xml_declaration=True, encoding="UTF-8")
    print(f"\nEscrito: {salida}")


if __name__ == "__main__":
    main()
