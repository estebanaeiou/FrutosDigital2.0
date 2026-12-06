"""
Verificación exhaustiva, vía XPath/lxml, de las afirmaciones comparativas
del diagnóstico (Tabla 1 y Tabla 2) contra el texto real de las dos fuentes:
  - scripts/plan_trabajo_TEI.xml   (Plan de trabajo, DOC-001)
  - scripts/politica_ia_TEI.xml    (Proyecto de resolución rectoral)

No reescribe nada; solo imprime evidencia encontrada o su ausencia. Sirve
como registro reproducible de que las afirmaciones del diagnóstico
(scripts/diagnostico_comparativo_TEI.xml) son trazables al texto de las
dos fuentes que compara, mediante búsquedas programáticas y no mediante
lectura manual.

Requiere los tres XML ya generados con docx_a_tei_estructural.py:
    python docx_a_tei_estructural.py convertir "...Política de IA...docx" --salida scripts\\politica_ia_TEI.xml
    python docx_a_tei_estructural.py convertir "...Propuesta-de-plan-de-trabajo...docx" --salida scripts\\plan_trabajo_TEI.xml
    python docx_a_tei_estructural.py convertir "...Diagnostico_comparativo...docx" --salida scripts\\diagnostico_comparativo_TEI.xml

Uso (desde la raíz del proyecto, con el entorno virtual activado):
    python scripts\\verificar_diagnostico.py
"""
import re
from lxml import etree

NS = {"tei": "http://www.tei-c.org/ns/1.0", "xml": "http://www.w3.org/XML/1998/namespace"}

plan = etree.parse("scripts/plan_trabajo_TEI.xml")
reso = etree.parse("scripts/politica_ia_TEI.xml")


def texto_completo(arbol):
    return "".join(arbol.getroot().itertext())


def buscar(arbol, patrones, contexto=70):
    txt = texto_completo(arbol)
    for p in patrones:
        m = re.search(p, txt, re.IGNORECASE)
        if m:
            i, j = m.span()
            frag = re.sub(r"\s+", " ", txt[max(0, i - contexto): j + contexto]).strip()
            print(f"    OK  /{p}/  ...{frag}...")
        else:
            print(f"    NO  /{p}/  (no aparece literalmente)")


DIMENSIONES = [
    ("Naturaleza", plan, [r"delib", r"temporal y propositivo", r"diagn[oó]stico institucional"]),
    ("Naturaleza", reso, [r"RESOLUCI[OÓ]N RECTORAL", r"RESUELVE", r"exigible"]),
    ("Fundamento", plan, [r"diagn[oó]stico participativo", r"usos,? las capacidades"]),
    ("Fundamento", reso, [r"Acuerdo Superior 484", r"pol[ií]tica integral"]),
    ("Enfoque", plan, [r"cr[ií]tic", r"equitativ", r"interdisciplinari", r"territorial"]),
    ("Enfoque", reso, [r"[eé]tico", r"preventiv", r"responsabilidad individual"]),
    ("Participación", plan, [r"profesores,? estudiantes,? administrativos", r"sedes y seccionales"]),
    ("Participación", reso, [r"por estamento"]),
    ("Docencia", plan, [r"transformaci[oó]n(es)? pedag[oó]gica", r"autonom[ií]a intelectual"]),
    ("Docencia", reso, [r"ARTICULO 10|ART[IÍ]CULO 10"]),
    ("Investigación", plan, [r"innovaci[oó]n", r"propiedad intelectual", r"verificaci[oó]n"]),
    ("Investigación", reso, [r"autor[ií]a", r"transparencia", r"reproducibilidad", r"protecci[oó]n de datos"]),
    ("Extensión", plan, [r"comunidades", r"territorios", r"impacto"]),
    ("Extensión", reso, [r"ART[IÍ]CULO.{0,30}Extensi[oó]n"]),  # se espera NO (sin artículo propio)
    ("Inclusión", plan, [r"accesibilidad", r"diversidad"]),
    ("Inclusión", reso, [r"inclusi[oó]n digital", r"accesibilidad"]),  # se espera débil/ausente
    ("Gobernanza", plan, [r"equipo temporal", r"consultiv"]),
    ("Gobernanza", reso, [r"Rector[ií]a", r"vicerrector[ií]a"]),
    ("Formación", plan, [r"identificaci[oó]n de necesidades", r"acompañamiento"]),
    ("Formación", reso, [r"formaci[oó]n continua"]),
    ("Seguimiento", plan, [r"actualizaci[oó]n peri[oó]dica", r"evaluaci[oó]n"]),
    ("Seguimiento", reso, [r"indicadores", r"periodicidad"]),  # se espera NO (ausentes)
]

nombre_fuente = {id(plan): "PLAN", id(reso): "RESOLUCIÓN"}
for dim, arbol, patrones in DIMENSIONES:
    print(f"[{dim} / {nombre_fuente[id(arbol)]}]")
    buscar(arbol, patrones)
    print()

print("=" * 70)
print("Tabla 2: correspondencia objetivos del plan <-> artículos de la resolución")
print("=" * 70)

TITULOS_ARTICULOS = {}
for div in reso.xpath("//tei:div[tei:head[starts-with(normalize-space(string(.)), 'ARTÍCULO')]]", namespaces=NS):
    head = "".join(div.find("tei:head", namespaces=NS).itertext())
    m = re.match(r"ART[IÍ]CULO\s+(\d+)", head.strip())
    if m:
        TITULOS_ARTICULOS[int(m.group(1))] = re.sub(r"\s+", " ", head).strip()

CORRESPONDENCIA = [
    ("1. Diagnóstico institucional", [1, 2, 9, 14, 17]),
    ("2. Prácticas e innovaciones", [10, 11, 12, 13]),
    ("3. Principios orientadores", [4, 5, 6, 7, 8, 9]),
    ("4. Recomendaciones", list(range(1, 16))),
    ("5. Hoja de ruta", [14, 15, 16, 17]),
]

for objetivo, articulos in CORRESPONDENCIA:
    print(f"\n{objetivo}  -> artículos {articulos[0]}-{articulos[-1]} ({len(articulos)} artículos)")
    faltantes = [n for n in articulos if n not in TITULOS_ARTICULOS]
    if faltantes:
        print(f"  AVISO: no existen en la resolución los artículos {faltantes}")
    for n in articulos:
        if n in TITULOS_ARTICULOS:
            print(f"    {TITULOS_ARTICULOS[n]}")
