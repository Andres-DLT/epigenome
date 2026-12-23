"""Marcado léxico v10.1. Solo títulos cuando se llama a etiquetas. Sin red ni dependencias."""
import re
AREAS={'C':'Cáncer','A':'Envejecimiento','N':'Neurociencias','M':'Metabolismo','E':'Ambiente'}
TOKENS={
 'C':r'cancers?|cancerous|carcinomas?|carcinogenesis|adenocarcinomas?|neoplas\w+|tumou?rs?|tumou?ral|malignan\w+|oncolog\w+|glioma\w*|glioblastoma\w*|lymphoma\w*|leuk[ae]+mia\w*|melanoma\w*|metasta\w+|sarcoma\w*|myeloma\w*|nsclc|hcc|pdac',
 'A':r'ageing|aging|aged|senescen\w+|longevity|lifespan|older adults?|epigenetic clocks?|(?:biological|epigenetic|methylation|dnam|chronological) age|age[- ](?:related|dependent|associated|acceleration|ing)|grimage|phenoage|dunedinpace|horvath clock',
 'N':r'alzheimer\w*|parkinson\w*|neurodegener\w+|cognit\w+|dementia\w*|neuronal|neuroinflamm\w*|brain|hippocamp\w+',
 'M':r'diabet\w+|insulin|metaboli\w+|obes\w+|glucose|adiposity|t2d[m]?|glyc[ae]+mi\w+',
 'E':r'environmental|air pollution|pollut\w*|airborne|smok\w*|tobacco|arsenic|phthalate\w*|pfas|particulate matter|pesticide\w*|pollution|pm2\.5'
}
PAT={k:re.compile(r'\b(?:'+v+r')\b',re.I|re.ASCII) for k,v in TOKENS.items()}
def marcas(text):
 return {k:m.group(0) for k,rx in PAT.items() if (m:=rx.search(text))}
def etiquetas(title):
 return sorted(marcas(title))

