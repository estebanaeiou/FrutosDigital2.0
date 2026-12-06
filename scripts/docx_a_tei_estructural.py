"""
docx_a_tei_estructural.py
Convierte un Word (.docx) GENÉRICO (sin aparato crítico de variantes, p. ej.
un documento de política institucional) en un TEI P5 estructural:

    Heading 1 / Título 1  -> <div n="1"><head>...</head>
    Heading 2 / Título 2  -> <div n="1.2"> anidado dentro del anterior
    párrafo normal        -> <p>, con <hi rend="bold|italic"> donde haya énfasis
    lista (viñetas/numerada) -> <list><item>...</item></list>
    tabla                 -> <table><row><cell>...</cell></row></table>

No usa la arquitectura seg/app de FrutosDigital (eso lo cubre
docx_a_tei.py, para ediciones críticas con testigos y variantes).

Detecta encabezados de dos maneras (se intenta primero por estilo; si no
coincide, se intenta por el texto del párrafo):

  1) Por el nombre de estilo de párrafo: "Heading N" en inglés o
     "Título N"/"Titulo N" en español, con o sin tilde.
  2) Por el texto inicial del párrafo, para documentos normativos que no
     usan estilos de título sino negrita manual (muy común en resoluciones,
     acuerdos, reglamentos): por defecto reconoce
         "CAPÍTULO ..."   -> nivel 1
         "ARTÍCULO ..."   -> nivel 2
     (ver PATRONES_TITULO_POR_TEXTO abajo; agrega ahí otros patrones como
     "PARÁGRAFO" si tu documento los usa).

Cuando el encabezado se detecta por texto y el párrafo mezcla negrita con
texto corrido (p. ej. "ARTÍCULO 1. Objeto. Establecer los lineamientos..."),
los runs en negrita del inicio del párrafo se vuelven el <head> y el resto
del párrafo se separa como un <p> dentro del mismo <div> recién creado.

Si tus títulos no se reconocen con ninguno de los dos métodos, ajusta
REGEX_TITULO o PATRONES_TITULO_POR_TEXTO abajo.

Uso:
    python docx_a_tei_estructural.py inspeccionar "mi_documento.docx"
    python docx_a_tei_estructural.py convertir "mi_documento.docx" --salida mi_documento_TEI.xml
"""

import argparse
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

try:
    from docx import Document
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph
except ImportError:
    sys.exit("Falta python-docx. Instala con:  pip install -r requirements.txt")

from lxml import etree

TEI_URI = "http://www.tei-c.org/ns/1.0"
XML_URI = "http://www.w3.org/XML/1998/namespace"
XML_ID = f"{{{XML_URI}}}id"


def tei(nombre):
    return f"{{{TEI_URI}}}{nombre}"


def sin_tildes(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


REGEX_TITULO = re.compile(r"^(heading|titulo)\s*(\d+)$", re.IGNORECASE)
REGEX_TITULO_DOC = re.compile(r"^(title|titulo)$", re.IGNORECASE)

# Patrones por TEXTO del párrafo (para documentos normativos sin estilos de
# título: capítulo/artículo marcados solo con negrita manual).
PATRONES_TITULO_POR_TEXTO = [
    (re.compile(r"^CAP[IÍ]TULO\b", re.IGNORECASE), 1),
    (re.compile(r"^ART[IÍ]CULO\b", re.IGNORECASE), 2),
]


def normalizar_espacios(txt):
    return (txt or "").replace("\xa0", " ").strip()


def nivel_de_titulo(nombre_estilo):
    if not nombre_estilo:
        return None
    m = REGEX_TITULO.match(sin_tildes(nombre_estilo).strip())
    return int(m.group(2)) if m else None


def nivel_de_titulo_por_texto(texto_parrafo):
    t = normalizar_espacios(texto_parrafo)
    for patron, nivel in PATRONES_TITULO_POR_TEXTO:
        if patron.match(t):
            return nivel
    return None


def es_titulo_de_documento(nombre_estilo):
    if not nombre_estilo:
        return False
    return bool(REGEX_TITULO_DOC.match(sin_tildes(nombre_estilo).strip()))


def es_item_de_lista(paragraph):
    pPr = paragraph._p.pPr
    return pPr is not None and pPr.numPr is not None


def tipo_de_lista(nombre_estilo):
    n = sin_tildes(nombre_estilo or "").lower()
    if "number" in n or "numerad" in n:
        return "ordered"
    return "unordered"  # valor por defecto si no se puede determinar con certeza


def iter_bloques(document):
    """Recorre párrafos y tablas en el orden real del documento."""
    cuerpo = document.element.body
    for hijo in cuerpo.iterchildren():
        if hijo.tag == qn("w:p"):
            yield Paragraph(hijo, document)
        elif hijo.tag == qn("w:tbl"):
            yield Table(hijo, document)


def runs_a_elemento(runs, nombre_tag):
    el = etree.Element(tei(nombre_tag))
    nodo_actual = None

    def anexar_texto(txt):
        nonlocal nodo_actual
        if not txt:
            return
        if nodo_actual is None:
            el.text = (el.text or "") + txt
        else:
            nodo_actual.tail = (nodo_actual.tail or "") + txt

    for run in runs:
        texto = run.text
        if not texto:
            continue
        rend = []
        if run.bold:
            rend.append("bold")
        if run.italic:
            rend.append("italic")
        if rend:
            hi = etree.SubElement(el, tei("hi"))
            hi.set("rend", " ".join(rend))
            hi.text = texto
            nodo_actual = hi
        else:
            anexar_texto(texto)
    return el


def construir_contenido_mixto(paragraph, nombre_tag):
    return runs_a_elemento(paragraph.runs, nombre_tag)


def separar_cabecera_y_cuerpo(paragraph):
    """
    Para un párrafo detectado como título por TEXTO (p. ej. "ARTÍCULO 1.
    Objeto. Establecer los lineamientos..."): separa los runs iniciales en
    negrita (la cabecera real) del resto del párrafo (el cuerpo del
    artículo, que sigue en la misma línea de Word). Si todo el párrafo está
    en negrita, o si ninguno lo está, se trata como cabecera completa.
    """
    runs = paragraph.runs
    corte = 0
    while corte < len(runs) and runs[corte].bold:
        corte += 1
    if corte == 0 or corte == len(runs):
        return runs, []
    return runs[:corte], runs[corte:]


def construir_tabla(table):
    el = etree.Element(tei("table"))
    for fila in table.rows:
        row = etree.SubElement(el, tei("row"))
        for celda in fila.cells:
            cell = etree.SubElement(row, tei("cell"))
            cell.text = "\n".join(p.text for p in celda.paragraphs if p.text.strip()) or None
    return el


# ---------------------------------------------------------------------------
# Modo: inspeccionar
# ---------------------------------------------------------------------------

def inspeccionar(ruta):
    doc = Document(ruta)
    estilos = Counter()
    n_parrafos = 0
    n_tablas = 0
    n_items_lista = 0
    titulos_por_texto = []  # (nivel, texto)
    for bloque in iter_bloques(doc):
        if isinstance(bloque, Paragraph):
            n_parrafos += 1
            estilos[bloque.style.name if bloque.style else "(sin estilo)"] += 1
            if es_item_de_lista(bloque):
                n_items_lista += 1
            nivel_txt = nivel_de_titulo_por_texto(bloque.text)
            if nivel_txt is not None:
                titulos_por_texto.append((nivel_txt, bloque.text.strip()[:80]))
        else:
            n_tablas += 1

    print(f"Documento: {ruta}")
    print(f"Párrafos: {n_parrafos}   Tablas: {n_tablas}   Ítems de lista detectados: {n_items_lista}\n")
    print("Estilos de párrafo encontrados:")
    for nombre, n in estilos.most_common():
        nivel = nivel_de_titulo(nombre)
        marca = f"  -> título de nivel {nivel}" if nivel else ""
        if es_titulo_de_documento(nombre):
            marca = "  -> título del documento"
        print(f"  {n:5d}  {nombre!r:30s}{marca}")

    print(f"\nTítulos detectados por TEXTO (CAPÍTULO/ARTÍCULO u otros patrones en PATRONES_TITULO_POR_TEXTO): {len(titulos_por_texto)}")
    for nivel, texto in titulos_por_texto[:40]:
        print(f"  nivel {nivel}  {texto}")
    if len(titulos_por_texto) > 40:
        print(f"  ... {len(titulos_por_texto) - 40} más")

    print(
        "\nSi tus títulos de sección no se reconocen arriba (ninguna marca "
        "'-> título de nivel N'), ajusta REGEX_TITULO en este script o "
        "aplica estilos 'Heading N' / 'Título N' en Word."
    )


# ---------------------------------------------------------------------------
# Modo: convertir
# ---------------------------------------------------------------------------

def convertir(ruta_docx):
    doc = Document(ruta_docx)

    titulo_doc = None
    raiz_body = etree.Element(tei("TEMP"))  # contenedor temporal de nivel superior
    pila = [(0, raiz_body)]  # (nivel, elemento <div> o raíz)

    n_divs = 0
    n_parrafos = 0
    n_listas = 0
    n_tablas = 0

    lista_actual = None
    tipo_lista_actual = None

    for bloque in iter_bloques(doc):
        if isinstance(bloque, Table):
            lista_actual = None
            pila[-1][1].append(construir_tabla(bloque))
            n_tablas += 1
            continue

        parrafo = bloque
        nombre_estilo = parrafo.style.name if parrafo.style else None
        texto_parrafo = parrafo.text

        if es_titulo_de_documento(nombre_estilo) and titulo_doc is None:
            titulo_doc = texto_parrafo.strip()
            continue

        nivel = nivel_de_titulo(nombre_estilo)
        detectado_por_texto = False
        if nivel is None:
            nivel = nivel_de_titulo_por_texto(texto_parrafo)
            detectado_por_texto = nivel is not None

        if nivel is not None:
            lista_actual = None
            while pila and pila[-1][0] >= nivel:
                pila.pop()
            padre = pila[-1][1]
            div = etree.SubElement(padre, tei("div"))
            n_divs += 1
            div.set("n", str(n_divs))

            if detectado_por_texto:
                runs_cabecera, runs_cuerpo = separar_cabecera_y_cuerpo(parrafo)
                div.append(runs_a_elemento(runs_cabecera, "head"))
                if any((r.text or "").strip() for r in runs_cuerpo):
                    div.append(runs_a_elemento(runs_cuerpo, "p"))
                    n_parrafos += 1
            else:
                div.append(construir_contenido_mixto(parrafo, "head"))

            pila.append((nivel, div))
            continue

        if not texto_parrafo.strip() and not parrafo.runs:
            continue

        if es_item_de_lista(parrafo):
            if lista_actual is None:
                tipo_lista_actual = tipo_de_lista(nombre_estilo)
                lista_actual = etree.SubElement(pila[-1][1], tei("list"))
                lista_actual.set("rend", tipo_lista_actual)
                n_listas += 1
            item = construir_contenido_mixto(parrafo, "item")
            lista_actual.append(item)
            continue

        lista_actual = None
        p = construir_contenido_mixto(parrafo, "p")
        pila[-1][1].append(p)
        n_parrafos += 1

    print(f"Párrafos de contenido: {n_parrafos}")
    print(f"Secciones (<div>) creadas: {n_divs}")
    print(f"Listas: {n_listas}   Tablas: {n_tablas}")
    if titulo_doc:
        print(f"Título del documento detectado: {titulo_doc!r}")
    else:
        print("AVISO: no se detectó un párrafo con estilo 'Title'/'Título'; se usará el nombre del archivo.")

    return titulo_doc or Path(ruta_docx).stem, list(raiz_body)


def envolver_documento(titulo, divs_raiz):
    tei_root = etree.Element(tei("TEI"), nsmap={None: TEI_URI})

    header = etree.SubElement(tei_root, tei("teiHeader"))
    file_desc = etree.SubElement(header, tei("fileDesc"))
    title_stmt = etree.SubElement(file_desc, tei("titleStmt"))
    etree.SubElement(title_stmt, tei("title")).text = titulo
    publication_stmt = etree.SubElement(file_desc, tei("publicationStmt"))
    etree.SubElement(publication_stmt, tei("p")).text = "Generado automáticamente por docx_a_tei_estructural.py"
    source_desc = etree.SubElement(file_desc, tei("sourceDesc"))
    etree.SubElement(source_desc, tei("p")).text = "Convertido desde un documento .docx"

    text_el = etree.SubElement(tei_root, tei("text"))
    body = etree.SubElement(text_el, tei("body"))
    for div in divs_raiz:
        body.append(div)

    return tei_root


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="modo", required=True)

    ap_insp = sub.add_parser("inspeccionar", help="Lista los estilos de párrafo usados en el .docx")
    ap_insp.add_argument("docx")

    ap_conv = sub.add_parser("convertir", help="Convierte el .docx a TEI estructural")
    ap_conv.add_argument("docx")
    ap_conv.add_argument("--salida", help="Ruta del XML de salida")

    args = ap.parse_args()

    if args.modo == "inspeccionar":
        inspeccionar(args.docx)
        return

    titulo, divs_raiz = convertir(args.docx)
    tei_root = envolver_documento(titulo, divs_raiz)
    arbol = etree.ElementTree(tei_root)

    salida = args.salida or str(Path(args.docx).with_suffix(".xml"))
    # Sin pretty_print: el body mezcla texto corrido con elementos en línea
    # (<hi>, <seg>...) y la indentación automática de lxml inserta saltos de
    # línea/espacios DENTRO de ese texto, corrompiéndolo.
    arbol.write(salida, xml_declaration=True, encoding="UTF-8")
    print(f"\nEscrito: {salida}")


if __name__ == "__main__":
    main()
