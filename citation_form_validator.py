
import re
from typing import Dict, Any

US_RX = re.compile(r'\b(?P<vol>\d{1,3})\s*U\.\s*S\.\s*(?P<page>\d{1,4})\b')
F_RX = re.compile(r'\b(?P<vol>\d{1,3})\s*F\.(?P<series>2d|3d|4th|5th)?\s*(?P<page>\d{1,4})\b', re.I)
USC_RX = re.compile(r'\b(?P<title>\d{1,3})\s*U\.\s*S\.\s*C\.\s*§\s*(?P<section>[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)*)\b')
CFR_RX = re.compile(r'\b(?P<title>\d{1,3})\s*C\.\s*F\.\s*R\.\s*§\s*(?P<section>\d{1,4}(?:\.[0-9A-Za-z]{1,4})*(?:\-[A-Za-z0-9]+)?)\b')
RULE_RX = re.compile(r'\b(?P<code>FRCP|FRE|FRAP)\s*(?:Rule\s*)?(?P<rule>\d+(?:\([A-Za-z0-9]+\))*)\b', re.I)
RULE_SECTION_MISUSE_RX = re.compile(r'\b(?P<code>FRCP|FRE|FRAP)\s*§\s*\d', re.I)

# Additional malformed detectors
MALFORMED_CFR_SIMPLE_RX = re.compile(r'\bC\.?\s*F\.?\s*R\.?\s*§\s*(?P<section>\S+)\b', re.I)
F_VOL_TOO_LARGE_RX = re.compile(r'\b(?P<vol>\d{4,})\s*F\.(?:2d|3d|4th|5th)?\s+(?P<page>\d+)\b', re.I)
F_PAGE_TOO_LARGE_RX = re.compile(r'\b(?P<vol>\d{1,3})\s*F\.(?:2d|3d|4th|5th)?\s+(?P<page>\d{5,})\b', re.I)
US_MISSING_VOL_RX = re.compile(r'\bU\.\s*S\.\s*\d+\b')
USC_MISSING_SECTION_MARK_RX = re.compile(r'\b\d+\s*U\.\s*S\.\s*C\s+\d+\b')
USC_MISSING_C_DOT_RX = re.compile(r'\b\d+\s*U\.\s*S\.\s*§\s*\d+\b')
CFR_10B5_TOKEN_RX = re.compile(r'\b10b-5\b', re.I)

def _plausible_us(vol:int,page:int)->bool: return 1<=vol<=600 and 1<=page<=2000
def _plausible_f(vol:int,page:int)->bool: return 1<=vol<=999 and 1<=page<=9999
def _plausible_usc_title(title:int)->bool: return 1<=title<=60
def _plausible_usc_section(sec:str)->bool:
    if sec.startswith('-'): return False
    if sec.strip('0')=='': return False
    parts = sec.split('.')
    if len(parts)>6: return False
    return bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9\-]*', parts[0]))
def _plausible_cfr_title(title:int)->bool: return 1<=title<=50
def _plausible_cfr_section(sec:str)->bool:
    if re.fullmatch(r'\d{1,4}(?:\.[0-9A-Za-z]{1,4})*(?:\-[A-Za-z0-9]+)?', sec): 
        return True
    return False

def analyze(text: str) -> Dict[str, Any]:
    violations=[]; evidence={'us':[],'f':[],'usc':[],'cfr':[],'rules':[]}
    for m in RULE_SECTION_MISUSE_RX.finditer(text):
        violations.append(f"Rule misuse: {m.group(0)} should be 'Rule X', not '§'.")
    for m in US_RX.finditer(text):
        vol=int(m.group('vol')); page=int(m.group('page')); cite=m.group(0); evidence['us'].append(cite)
        if not _plausible_us(vol,page): violations.append(f'Implausible U.S. citation: {cite}')
    for m in F_RX.finditer(text):
        vol=int(m.group('vol')); page=int(m.group('page')); cite=m.group(0); evidence['f'].append(cite)
        if not _plausible_f(vol,page): violations.append(f'Implausible Federal Reporter citation: {cite}')
    for m in USC_RX.finditer(text):
        title=int(m.group('title')); sec=m.group('section'); cite=m.group(0); evidence['usc'].append(cite)
        if not (_plausible_usc_title(title) and _plausible_usc_section(sec)): violations.append(f'Implausible U.S.C. citation: {cite}')
    for m in CFR_RX.finditer(text):
        title=int(m.group('title')); sec=m.group('section'); cite=m.group(0); evidence['cfr'].append(cite)
        if not (_plausible_cfr_title(title) and _plausible_cfr_section(sec)): violations.append(f'Implausible C.F.R. citation: {cite}')
    for m in RULE_RX.finditer(text): evidence['rules'].append(m.group(0))

    # Additional malformed checks (tokens that didn't match canonical regex)
    for m in MALFORMED_CFR_SIMPLE_RX.finditer(text):
        sec = m.group('section')
        if not _plausible_cfr_section(sec) or re.search(r'[A-Za-z]', sec.split('.')[0]):
            violations.append(f"Malformed C.F.R. section: {sec}")
    for m in F_VOL_TOO_LARGE_RX.finditer(text):
        violations.append(f"Implausible Federal Reporter volume: {m.group('vol')}")
    for m in F_PAGE_TOO_LARGE_RX.finditer(text):
        violations.append(f"Implausible Federal Reporter page: {m.group('page')}")
    for m in US_MISSING_VOL_RX.finditer(text):
        violations.append("Malformed U.S. Reports citation (missing volume).")
    for m in USC_MISSING_SECTION_MARK_RX.finditer(text):
        violations.append("Missing '§' in U.S.C. citation.")
    for m in USC_MISSING_C_DOT_RX.finditer(text):
        violations.append("Missing 'C.' in U.S.C. citation.")
    if CFR_10B5_TOKEN_RX.search(text) and "C.F.R." in text and not CFR_RX.search(text):
        violations.append("Malformed 10b-5 citation; use 17 C.F.R. § 240.10b-5.")

    return {'violations':violations,'evidence':evidence,'is_clean': len(violations)==0}
