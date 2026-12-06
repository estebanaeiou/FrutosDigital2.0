"""
analizar_tei.py
Análisis local de una edición crítica TEI (arquitectura FrutosDigital:
seg/app con segmentación paralela externa) usando lxml y XPath, pensado
para justificar con cifras y ejemplos reproducibles un análisis filológico
que ya se hizo "a ojo".

Ejemplos de uso (desde VS Code, terminal integrada):

    python analizar_tei.py FrutosDigital_facs_M.xml --resumen-tipos
    python analizar_tei.py FrutosDigital_facs_M.xml --resumen-tipos --csv tipos.csv

    python analizar_tei.py FrutosDigital_facs_M.xml --lexico --min-frecuencia 3
    python analizar_tei.py FrutosDigital_facs_M.xml --lexico --tipo orthographic --csv lexico.csv

    python analizar_tei.py FrutosDigital_facs_M.xml --testigo H
    python analizar_tei.py FrutosDigital_facs_M.xml --testigo H --tipo semantic

    python analizar_tei.py FrutosDigital_facs_M.xml --contexto app37

    python analizar_tei.py FrutosDigital_facs_M.xml --xpath "//tei:app[@type='semantic']"
    python analizar_tei.py FrutosDigital_facs_M.xml --xpath "count(//tei:app)"

    python analizar_tei.py FrutosDigital_facs_M.xml --diagnostico

Los reportes se pueden combinar con --csv para exportar la tabla activa y
citar las cifras exactas (con sus xml:id de respaldo) en el análisis escrito.
"""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from lxml import etree

TEI_URI = "http://www.tei-c.org/ns/1.0"
XML_URI = "http://www.w3.org/XML/1998/namespace"
XML_ID = f"{{{XML_URI}}}id"
NS = {"tei": TEI_URI, "xml": XML_URI}


def cargar(ruta):
    try:
        return etree.parse(str(ruta))
    except OSError as e:
        sys.exit(f"No se pudo abrir {ruta}: {e}")
    except etree.XMLSyntaxError as e:
        sys.exit(f"El XML no es válido: {e}")


def texto_de(nodo):
    if nodo is None:
        return ""
    return "".join(nodo.itertext())


def lecturas_de_app(app):
    """Devuelve (texto_lema, [(lista_testigos, texto_rdg), ...])."""
    lem = app.find("tei:lem", namespaces=NS)
    lem_txt = texto_de(lem)
    lecturas = []
    for r in app.findall("tei:rdg", namespaces=NS):
        testigos = [w.lstrip("#") for w in (r.get("wit") or "").split()]
        lecturas.append((testigos, texto_de(r)))
    return lem_txt, lecturas


def escribir_csv(ruta, encabezados, filas):
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(encabezados)
        w.writerows(filas)
    print(f"\n[Guardado CSV: {ruta}]")


# ---------------------------------------------------------------------------
# Reportes
# ---------------------------------------------------------------------------

def resumen_tipos(arbol, csv_salida=None):
    apps = arbol.xpath("//tei:app", namespaces=NS)
    conteo = Counter(a.get("type") or "SIN TYPE" for a in apps)
    total = sum(conteo.values())

    print(f"Total de unidades de variación (<app>): {total}\n")
    filas = []
    for tipo, n in conteo.most_common():
        pct = 100 * n / total if total else 0
        print(f"  {tipo:15s} {n:5d}  ({pct:5.1f} %)")
        filas.append((tipo, n, f"{pct:.1f}"))

    if csv_salida:
        escribir_csv(csv_salida, ["tipo", "n", "porcentaje"], filas)
    return conteo


def patrones_lexicos(arbol, min_frecuencia=2, tipo=None, csv_salida=None):
    xp = "//tei:app"
    if tipo:
        xp += f"[@type='{tipo}']"
    apps = arbol.xpath(xp, namespaces=NS)

    patrones = defaultdict(list)  # (lema_norm, variante_norm) -> [(app_id, "A/B/..")]
    for a in apps:
        app_id = a.get(XML_ID)
        lem_txt, lecturas = lecturas_de_app(a)
        lem_norm = lem_txt.strip().lower()
        vistos_en_este_app = set()
        for testigos, rdg_txt in lecturas:
            rdg_norm = rdg_txt.strip().lower()
            if not rdg_norm or rdg_norm == lem_norm:
                continue
            clave = (lem_norm, rdg_norm)
            if clave in vistos_en_este_app:
                continue
            vistos_en_este_app.add(clave)
            patrones[clave].append((app_id, "/".join(testigos)))

    resultado = sorted(patrones.items(), key=lambda kv: -len(kv[1]))
    titulo = f"Patrones léxicos/ortográficos (lema -> variante)"
    if tipo:
        titulo += f", tipo={tipo}"
    titulo += f", frecuencia >= {min_frecuencia}:\n"
    print(titulo)

    filas = []
    for (lem_norm, rdg_norm), ocurrencias in resultado:
        if len(ocurrencias) < min_frecuencia:
            continue
        print(f"  '{lem_norm}' -> '{rdg_norm}'   n={len(ocurrencias)}")
        for app_id, testigos in ocurrencias[:5]:
            print(f"      {app_id}  (testigos: {testigos})")
        if len(ocurrencias) > 5:
            print(f"      ... {len(ocurrencias) - 5} más")
        filas.append((
            lem_norm, rdg_norm, len(ocurrencias),
            ";".join(f"{a}:{w}" for a, w in ocurrencias),
        ))

    if csv_salida:
        escribir_csv(csv_salida, ["lema", "variante", "frecuencia", "ocurrencias"], filas)


def por_testigo(arbol, testigo, tipo=None, csv_salida=None):
    xp = "//tei:app"
    if tipo:
        xp += f"[@type='{tipo}']"
    xp += f"[tei:rdg[contains(concat(' ', @wit, ' '), ' #{testigo} ')]]"
    apps = arbol.xpath(xp, namespaces=NS)

    titulo = f"Unidades de variación con lectura del testigo {testigo}"
    if tipo:
        titulo += f" y tipo {tipo}"
    print(f"{titulo}: {len(apps)}\n")

    filas = []
    for a in apps:
        app_id = a.get(XML_ID)
        lem_txt, lecturas = lecturas_de_app(a)
        lectura_testigo = next((t for w, t in lecturas if testigo in w), "")
        print(f"  {app_id:10s} [{a.get('type')}]  lema='{lem_txt}'  {testigo}='{lectura_testigo}'")
        filas.append((app_id, a.get("type"), lem_txt, lectura_testigo))

    if csv_salida:
        escribir_csv(csv_salida, ["app_id", "tipo", "lema", f"testigo_{testigo}"], filas)
    return apps


def contexto(arbol, app_id):
    apps = arbol.xpath(f"//tei:app[@xml:id='{app_id}']", namespaces=NS)
    if not apps:
        print(f"No se encontró <app xml:id=\"{app_id}\">")
        return
    app = apps[0]
    lem_txt, lecturas = lecturas_de_app(app)

    print(f"app {app_id}  [tipo={app.get('type')}]")
    print(f"  lema: {lem_txt!r}")
    for testigos, rdg_txt in lecturas:
        print(f"  {'/'.join(testigos):10s}: {rdg_txt!r}")

    corresp = (app.get("corresp") or "").lstrip("#")
    segs = arbol.xpath(f"//tei:seg[@xml:id='{corresp}']", namespaces=NS)
    if segs:
        parrafo = segs[0].getparent()
        print("\n  contexto (párrafo donde aparece en el cuerpo):")
        print("  " + "".join(parrafo.itertext()).strip())
    else:
        print(f"\n  AVISO: no se encontró <seg xml:id=\"{corresp}\"> correspondiente.")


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


def diagnostico(arbol):
    ve = arbol.xpath("//tei:variantEncoding", namespaces=NS)
    if ve:
        print(f"variantEncoding: method={ve[0].get('method')} location={ve[0].get('location')}")
    else:
        print("AVISO: no se encontró <variantEncoding> en el teiHeader.")

    apps = arbol.xpath("//tei:app", namespaces=NS)
    segs = arbol.xpath("//tei:seg[@type='app']", namespaces=NS)
    app_ids = {a.get(XML_ID) for a in apps}
    seg_ids = {s.get(XML_ID) for s in segs}

    seg_sin_app = [s.get(XML_ID) for s in segs if (s.get("corresp") or "").lstrip("#") not in app_ids]
    app_sin_seg = [a.get(XML_ID) for a in apps if (a.get("corresp") or "").lstrip("#") not in seg_ids]
    print(f"\n<seg type=\"app\"> sin <app> correspondiente: {len(seg_sin_app)}")
    for s in seg_sin_app[:20]:
        print(f"    {s}")
    print(f"<app> sin <seg> correspondiente: {len(app_sin_seg)}")
    for a in app_sin_seg[:20]:
        print(f"    {a}")

    testigos_declarados = {w.get(XML_ID) for w in arbol.xpath("//tei:witness", namespaces=NS)}
    testigos_usados = set()
    for r in arbol.xpath("//tei:rdg[@wit]", namespaces=NS):
        for w in r.get("wit").split():
            testigos_usados.add(w.lstrip("#"))
    sin_uso = testigos_declarados - testigos_usados
    print(f"\nTestigos declarados en listWit sin ninguna lectura en <rdg>: {sorted(sin_uso)}")

    sin_type = [a.get(XML_ID) for a in apps if not a.get("type")]
    print(f"\n<app> sin @type: {len(sin_type)}")
    for a in sin_type[:20]:
        print(f"    {a}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("archivo", help="Ruta al XML-TEI (ej. FrutosDigital_facs_M.xml)")
    ap.add_argument("--resumen-tipos", action="store_true", help="Distribución de @type entre todos los <app>")
    ap.add_argument("--lexico", action="store_true", help="Patrones recurrentes lema->variante")
    ap.add_argument("--min-frecuencia", type=int, default=2, help="Frecuencia mínima para --lexico (default: 2)")
    ap.add_argument("--testigo", help="Código de testigo a filtrar, ej. B")
    ap.add_argument("--tipo", help="Tipo de variación a filtrar (orthographic, semantic, ...)")
    ap.add_argument("--contexto", metavar="APP_ID", help="Muestra lema/lecturas/contexto de un app concreto, ej. app37")
    ap.add_argument("--xpath", metavar="EXPR", help="Ejecuta una expresión XPath arbitraria (namespace tei: ya ligado)")
    ap.add_argument("--diagnostico", action="store_true", help="Chequeos de integridad seg/app, testigos sin uso, etc.")
    ap.add_argument("--csv", metavar="RUTA", help="Exporta a CSV la tabla del reporte tabular activo")
    args = ap.parse_args()

    arbol = cargar(args.archivo)
    algo_ejecutado = False

    if args.resumen_tipos:
        resumen_tipos(arbol, csv_salida=args.csv)
        algo_ejecutado = True
    if args.lexico:
        patrones_lexicos(arbol, min_frecuencia=args.min_frecuencia, tipo=args.tipo, csv_salida=args.csv)
        algo_ejecutado = True
    if args.testigo:
        por_testigo(arbol, args.testigo, tipo=args.tipo, csv_salida=args.csv)
        algo_ejecutado = True
    if args.contexto:
        contexto(arbol, args.contexto)
        algo_ejecutado = True
    if args.xpath:
        xpath_libre(arbol, args.xpath)
        algo_ejecutado = True
    if args.diagnostico:
        diagnostico(arbol)
        algo_ejecutado = True

    if not algo_ejecutado:
        ap.print_help()


if __name__ == "__main__":
    main()
