"""
analizar_tei_estructural.py
Análisis local con lxml y XPath de un TEI estructural (el que produce
docx_a_tei_estructural.py: <div> anidados por título, <p>, <list>, <table>,
sin aparato crítico). Pensado para justificar con cifras y ejemplos
reproducibles un análisis que ya hiciste sobre el documento (p. ej. un
documento de política institucional).

Ejemplos de uso:

    python analizar_tei_estructural.py doc_TEI.xml --resumen

    python analizar_tei_estructural.py doc_TEI.xml --estructura
    python analizar_tei_estructural.py doc_TEI.xml --estructura --csv estructura.csv

    python analizar_tei_estructural.py doc_TEI.xml --terminos "sesgo,riesgo,datos personales"
    python analizar_tei_estructural.py doc_TEI.xml --terminos "sesgo,riesgo" --csv terminos.csv

    python analizar_tei_estructural.py doc_TEI.xml --xpath "//tei:div[tei:head[contains(., 'Objetivo')]]"
    python analizar_tei_estructural.py doc_TEI.xml --xpath "count(//tei:p)"

    # Ejemplo de consulta con regex EXSLT directamente en XPath (útil para citar
    # en el análisis que la cifra viene de una consulta XPath, no de un conteo manual):
    python analizar_tei_estructural.py doc_TEI.xml --xpath "//tei:p[re:test(., 'riesgo', 'i')]"
"""

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

from lxml import etree

TEI_URI = "http://www.tei-c.org/ns/1.0"
XML_URI = "http://www.w3.org/XML/1998/namespace"
EXSLT_RE_URI = "http://exslt.org/regular-expressions"
XML_ID = f"{{{XML_URI}}}id"
NS = {"tei": TEI_URI, "xml": XML_URI, "re": EXSLT_RE_URI}


def cargar(ruta):
    try:
        return etree.parse(str(ruta))
    except OSError as e:
        sys.exit(f"No se pudo abrir {ruta}: {e}")
    except etree.XMLSyntaxError as e:
        sys.exit(f"El XML no es válido: {e}")


def normalizar_espacios(txt):
    return re.sub(r"\s+", " ", txt or "").strip()


def etiqueta_div(div):
    head = div.find("tei:head", namespaces=NS)
    texto = normalizar_espacios("".join(head.itertext())) if head is not None else "(sin título)"
    n = div.get("n")
    return f"[{n}] {texto}" if n else texto


def escribir_csv(ruta, encabezados, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(encabezados)
        w.writerows(filas)
    print(f"\n[Guardado CSV: {ruta}]")


# ---------------------------------------------------------------------------
# Reportes
# ---------------------------------------------------------------------------

def resumen(arbol):
    titulo = arbol.xpath("string(//tei:titleStmt/tei:title)", namespaces=NS)
    n_divs = arbol.xpath("count(//tei:div)", namespaces=NS)
    n_parrafos = arbol.xpath("count(//tei:p)", namespaces=NS)
    n_listas = arbol.xpath("count(//tei:list)", namespaces=NS)
    n_items = arbol.xpath("count(//tei:item)", namespaces=NS)
    n_tablas = arbol.xpath("count(//tei:table)", namespaces=NS)
    n_caracteres = arbol.xpath("string-length(normalize-space(string(//tei:body)))", namespaces=NS)

    print(f"Título: {titulo}")
    print(f"Secciones (<div>): {int(n_divs)}")
    print(f"Párrafos: {int(n_parrafos)}")
    print(f"Listas: {int(n_listas)}  (ítems: {int(n_items)})")
    print(f"Tablas: {int(n_tablas)}")
    print(f"Caracteres de texto corrido (aprox.): {int(n_caracteres)}")


def mapa_estructura(arbol, csv_salida=None):
    filas = []

    def recorrer(div, nivel):
        etiqueta = etiqueta_div(div)
        propios = int(div.xpath("count(tei:p) + count(tei:list) + count(tei:table)", namespaces=NS))
        subsecciones = int(div.xpath("count(tei:div)", namespaces=NS))
        caracteres_totales = int(div.xpath("string-length(normalize-space(string(.)))", namespaces=NS))
        print(
            f"{'    ' * nivel}{etiqueta}  "
            f"(bloques propios: {propios}, subsecciones: {subsecciones}, caracteres totales: {caracteres_totales})"
        )
        filas.append((nivel, etiqueta, propios, subsecciones, caracteres_totales))
        for sub in div.xpath("tei:div", namespaces=NS):
            recorrer(sub, nivel + 1)

    raices = arbol.xpath("/tei:TEI/tei:text/tei:body/tei:div", namespaces=NS)
    if not raices:
        print("No se encontraron <div> en el body (¿el documento no tiene secciones con título?).")
        return
    for r in raices:
        recorrer(r, 0)

    if csv_salida:
        escribir_csv(csv_salida, ["nivel", "seccion", "bloques_propios", "subsecciones", "caracteres_totales"], filas)


def frecuencia_terminos(arbol, terminos, csv_salida=None):
    bloques = arbol.xpath("//tei:p | //tei:head | //tei:item | //tei:cell", namespaces=NS)
    filas = []

    for termino in terminos:
        termino = termino.strip()
        if not termino:
            continue
        regex = re.compile(re.escape(termino), re.IGNORECASE)
        total = 0
        por_seccion = Counter()
        ejemplos = []

        for nodo in bloques:
            txt = "".join(nodo.itertext())
            n = len(regex.findall(txt))
            if not n:
                continue
            total += n
            divs_ancestros = nodo.xpath("ancestor::tei:div", namespaces=NS)
            etiqueta = " > ".join(etiqueta_div(d) for d in divs_ancestros) if divs_ancestros else "(fuera de secciones)"
            por_seccion[etiqueta] += n
            if len(ejemplos) < 5:
                fragmento = normalizar_espacios(txt)
                if len(fragmento) > 160:
                    fragmento = fragmento[:160] + "..."
                ejemplos.append((etiqueta, fragmento))

        print(f"\n'{termino}': {total} ocurrencia(s) en {len(por_seccion)} sección(es)")
        for etiqueta, n in por_seccion.most_common():
            print(f"    {n:4d}  {etiqueta}")
        for etiqueta, frag in ejemplos:
            print(f"      ejemplo [{etiqueta}]: {frag}")

        for etiqueta, n in por_seccion.items():
            filas.append((termino, etiqueta, n))

    if csv_salida:
        escribir_csv(csv_salida, ["termino", "seccion", "frecuencia"], filas)


def xpath_libre(arbol, expresion):
    resultado = arbol.xpath(expresion, namespaces=NS)
    if isinstance(resultado, list):
        print(f"{len(resultado)} resultado(s):\n")
        for r in resultado:
            if isinstance(r, etree._Element):
                print(etree.tostring(r, encoding="unicode").strip())
            else:
                print(r)
    else:
        print(resultado)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo", help="Ruta al XML-TEI estructural")
    ap.add_argument("--resumen", action="store_true", help="Conteos generales del documento")
    ap.add_argument("--estructura", action="store_true", help="Árbol de secciones con tamaño relativo de cada una")
    ap.add_argument("--terminos", metavar="T1,T2,...", help="Lista de términos a buscar, separados por coma")
    ap.add_argument("--xpath", metavar="EXPR", help="Ejecuta una expresión XPath arbitraria (tei: y re: ya ligados)")
    ap.add_argument("--csv", metavar="RUTA", help="Exporta a CSV la tabla del reporte tabular activo")
    args = ap.parse_args()

    arbol = cargar(args.archivo)
    algo_ejecutado = False

    if args.resumen:
        resumen(arbol)
        algo_ejecutado = True
    if args.estructura:
        mapa_estructura(arbol, csv_salida=args.csv)
        algo_ejecutado = True
    if args.terminos:
        frecuencia_terminos(arbol, args.terminos.split(","), csv_salida=args.csv)
        algo_ejecutado = True
    if args.xpath:
        xpath_libre(arbol, args.xpath)
        algo_ejecutado = True

    if not algo_ejecutado:
        ap.print_help()


if __name__ == "__main__":
    main()
