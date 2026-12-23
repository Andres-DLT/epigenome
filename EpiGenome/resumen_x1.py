"""Ficha descriptiva reproducible sobre los agregados de v0.1."""
from decimal import Decimal
from pathlib import Path
from hashlib import sha256
import json

def es(n):
    return f"{n:.1f}".replace(".", ",")

def resumen(raw):
    datos=json.loads(raw, parse_float=Decimal)
    h,a=datos["hegi"], datos["horvath"]
    if sum(g["n"] for g in h["grupos"])!=h["evaluables"]:
        raise ValueError("La suma de los grupos no coincide con la muestra evaluable")
    lines=[
        "### Glioblastoma · datos agregados",
        f"{h['evaluables']} de {h['total']} participantes con resultado evaluable ({es(Decimal(100)*h['evaluables']/h['total'])} %). La selección de muestras limita la generalización.",
        "",
        "| MGMT | n RT | n RT + TMZ | Mediana RT (meses) | Mediana RT + TMZ (meses) | Diferencia (meses) |",
        "|---|---:|---:|---:|---:|---:|"
    ]
    for g in h["grupos"]:
        if g["n_rt"]+g["n_combinado"] != g["n"]:
            raise ValueError("Los tamaños por tratamiento no coinciden")
        lines.append(f"| {g['estado']} | {g['n_rt']} | {g['n_combinado']} | {es(g['rt'])} | {es(g['combinado'])} | {es(g['combinado']-g['rt'])} |")
    lines.extend([
        "", "RT indica radioterapia y TMZ, temozolomida. La diferencia resta RT de RT + TMZ. Es descriptiva y no demuestra interacción, causalidad ni beneficio individual.",
        f"[Hegi et al., 2005](https://doi.org/{h['doi']}) · [Stupp et al., 2005]({h['fuentes_complementarias'][0]})",
        "", "### Edad cronológica · datos de prueba",
        f"Figura 2A, resultado global publicado. Error absoluto mediano {es(a['global']['error'])} años. Correlación de Pearson {str(a['global']['r']).replace('.',',')}.",
        f"Se revisaron {len(a['tejidos'])} paneles de tejidos y muestras además del global. El valor global procede de la figura y no se calculó promediando paneles. No permite concluir rejuvenecimiento.",
        f"[Horvath, 2013]({a['url']}) · [Corrección]({a['errata']})",
        "", "Control interno de transcripción. Queda pendiente una extracción independiente. Uso educativo sin recomendaciones clínicas.",
        "", "SHA-256 de EpiGenome/datos/resumen.json", sha256(raw).hexdigest()
    ])
    return "\n".join(lines)

if __name__=="__main__":
    print(resumen((Path(__file__).parent/"datos/resumen.json").read_bytes()))
