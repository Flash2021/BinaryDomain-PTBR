"""Gera a tradução das descrições de nanomáquina (formato fixo) de um lote. Uso: nano_tpl.py N"""
import re, sys, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
classe={'Heavy Gunner':'Artilheiro Pesado','Demolitions':'Demolição','Spec Ops':'Operações Especiais','Recon':'Reconhecimento','Juggernaut':'Juggernaut','Soldier':'Soldado','Assault':'Assalto'}
nome={'Giga Strength':'Força Giga','Armor-Clad':'Blindado','Power Boost':'Reforço de Força','Medi-Pouch':'Bolsa Médica','Physical Enhancement':'Aprimoramento Físico','Auto-Repair':'Autorreparo','Bulletproof Coating':'Revestimento à Prova de Balas','Avoidance Booster':'Reforço de Esquiva','Quick Prompt':'Mão Rápida','Vitals Boost':'Reforço Vital','Bulletproof Skin':'Pele à Prova de Balas','Rescue Advantage':'Vantagem no Resgate','Aim Focus':'Foco na Mira','Auto-Healing':'Autocura','Shell-Proof Coating':'Revestimento Antiprojétil','Multi-Layer Plating':'Blindagem Multicamada','Mailed Shroud':'Manto de Malha','Melee Impact':'Impacto Corpo a Corpo','Muscle Regeneration':'Regeneração Muscular','Survival Extension':'Sobrevida Estendida','Shot Protection':'Proteção contra Tiros','Protective Coating':'Revestimento Protetor','Weapon Harness':'Porta-Granadas','Trust Enhancement':'Reforço de Confiança'}
N='\\n'
desc=[
(f'A nanomachine that boosts{N}base health by (\\d+)%.', f'Nanomáquina que aumenta{N}a vida base em \\1%.'),
(f'A nanomachine that boosts{N}defense by (\\d+)%.', f'Nanomáquina que aumenta{N}a defesa em \\1%.'),
(f'A nanomachine that boosts{N}close-range attack power by{N}(\\d+)%.', f'Nanomáquina que aumenta{N}o poder de ataque corpo a corpo{N}em \\1%.'),
(f'A nanomachine that speeds{N}up auto-healing by ([\\d.]+) times{N}the normal rate.', None),
(f'A nanomachine that boosts{N}the ability to dodge attacks{N}while evading.', f'Nanomáquina que melhora{N}a capacidade de desviar de{N}ataques ao se esquivar.'),
(f'A nanomachine that boosts{N}hand speed, accelerating{N}reload time by a factor of 1.5.', f'Nanomáquina que aumenta a{N}agilidade das mãos, acelerando{N}a recarga em 1,5 vez.'),
(f'A unit that alllows more ?{N}first aid kits to be carried.{N}Increases max number of ?{N}?first ?{N}?aid kits by (one|two).', None),
(f'Shortens the recovery time of{N}allies in critical condition.', f'Reduz o tempo para reanimar{N}aliados em estado crítico.'),
(f'A nanomachine that boosts{N}mental focus for a (\\d+)%{N}increase in sniping accuracy.', f'Nanomáquina que aumenta o{N}foco mental, dando \\1% a mais{N}de precisão nos tiros de longe.'),
(f'A nanomachine that enhances {N}defensive ability. Defense {N}increases by 10%', f'Nanomáquina que melhora a {N}capacidade defensiva. A defesa {N}aumenta 10%'),
(f'A nanomachine that extends{N}critical condition duration.{N}Allows Shindo to remain active{N}longer while in critical{N}condition.', f'Nanomáquina que prolonga o{N}estado crítico. Permite que{N}Shindo continue ativo por{N}mais tempo em estado{N}crítico.'),
]
def curto(en):
    m=re.fullmatch(r'(Heavy Gunner|Demolitions|Spec Ops|Recon|Juggernaut|Soldier|Assault): (.+?)( (?:I|II|III|IV|V))?',en)
    if not m or m.group(2) not in nome: return None
    return f"{classe[m.group(1)]}: {nome[m.group(2)]}{m.group(3) or ''}"
def tr(en):
    c=curto(en)
    if c: return c
    m=re.match(r'^(.+?):( ?)\\n(.+?)( *)\\nQuantity: 1((?:\\n)+)(.*)\\n\(For (.+) only\)$',en)
    if not m: return None
    cl,sp,nm,sp2,blanks,d,who=m.groups()
    base=re.sub(r' (I|II|III|IV|V)$','',nm); num=nm[len(base):]
    if d.startswith('A unit that alllows more'):
        q='um' if d.endswith('one.') else 'dois'
        dpt=f'Unidade que permite levar {N}mais kits de primeiros socorros.{N}Aumenta em {q} o número{N}máximo de kits.'
        return f"{classe[cl]}:{sp}{N}{nome[base]}{num}{sp2}{N}Quantidade: 1{blanks}{dpt}{N}(Só para {who})"
    for k,v in desc:
        mm=re.fullmatch(k.replace('\\n','\\\\n').replace('.','\\.').replace('\\\\.','\\.'),d)
        if mm:
            if v is None and 'auto-healing' in k:
                dpt=f'Nanomáquina que acelera{N}a cura automática em {mm.group(1).replace(".",",")} vez{N}o ritmo normal.'
            elif v is None:
                q='um' if mm.group(1)=='one' else 'dois'
                dpt=f'Unidade que permite levar {N}mais kits de primeiros socorros.{N}Aumenta em {q} o número{N}máximo de kits.'
            else: dpt=v.replace("\\1", mm.group(1)) if mm.groups() else v
            return f"{classe[cl]}:{sp}{N}{nome[base]}{num}{sp2}{N}Quantidade: 1{blanks}{dpt}{N}(Só para {who})"
    raise SystemExit('sem modelo: '+d)
if __name__=='__main__':
    n=int(sys.argv[1])
    L=[l.rstrip('\n').split('\t') for l in open(os.path.join(R,f'texto/lotes/lote_{n:03d}.tsv'),encoding='utf-8')][1:]
    out=[f'{r[0]}|{tr(r[2])}' for r in L if tr(r[2])]
    modo='a' if '--anexar' in sys.argv else 'w'
    open(os.path.join(R,f'texto/pt/lote_{n:03d}.txt'),modo,encoding='utf-8').write('\n'.join(out)+'\n')
    print(len(out),'de',len(L)); print(out[0]); print(out[-2])
