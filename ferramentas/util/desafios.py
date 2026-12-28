"""Tradução por regras dos desafios do modo VS (formato fixo). Uso: desafios.py N [--anexar]"""
import re, sys, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
arma = {'frag grenades':'granadas de fragmentação','stun grenades':'granadas de atordoamento','sticky bombs':'bombas adesivas',
 'remote bombs':'bombas remotas','directional mines':'minas direcionais','smoke grenades':'granadas de fumaça',
 'the bulletproof shield':'o escudo à prova de balas','assault rifle':'fuzil de assalto','submachinegun':'submetralhadora',
 'sniper rifle':'fuzil de precisão','light machine gun':'metralhadora leve','shotgun':'espingarda','handgun':'pistola',
 'missiles':'mísseis','SMG':'submetralhadora','rocket launcher':'lança-foguetes','Gatling gun':'metralhadora Gatling',
 'shield':'escudo','explosives':'explosivos'}
def a(x):
    if x in arma: return arma[x]
    return x.replace('the ','o ',1) if x.startswith('the ') else x
modos={'Free For All':'Todos contra Todos','Team Deathmatch':'Mata-Mata em Equipe','Team Survival':'Sobrevivência em Equipe','Operation':'Operação','Demolition':'Demolição','Data Capture':'Captura de Dados','Domain Control':'Controle de Domínio'}
regras=[
 (r'Get (\d+) kills with (.+) in VS modes\.', lambda m: f'Faça {m[1]} abates com {a(m[2])} nos modos VS.'),
 (r'Purchase (.+) in a VS mode\.', lambda m: f'Compre {a(m[1])} num modo VS.'),
 (r'Throw (\d+) (.+) in VS modes\.', lambda m: f'Lance {m[1]} {a(m[2])} nos modos VS.'),
 (r'Destroy (\d+) enemy directional mines in VS modes\.', lambda m: f'Destrua {m[1]} minas direcionais inimigas nos modos VS.'),
 (r'Destroy (\d+) objects with (.+) in VS modes\.', lambda m: f'Destrua {m[1]} objetos com {a(m[2])} nos modos VS.'),
 (r'Take damage (\d+) times with the shield in VS modes\.', lambda m: f'Receba dano {m[1]} vezes com o escudo nos modos VS.'),
 (r'Win (.+) (\d+) times\.', lambda m: f'Vença {modos[m[1]]} {m[2]} vezes.'),
 (r'Blow up (\d+) enemy supply points\.', lambda m: f'Exploda {m[1]} pontos de suprimentos inimigos.'),
 (r'Defuse (\d+) bombs\.', lambda m: f'Desarme {m[1]} bombas.'),
 (r'Obtain enemy data (\d+) times\.', lambda m: f'Pegue os dados inimigos {m[1]} vezes.'),
 (r'Recover data (\d+) times\.', lambda m: f'Recupere dados {m[1]} vezes.'),
 (r'Take control of a point (\d+) times\.', lambda m: f'Tome o controle de um ponto {m[1]} vezes.'),
 (r'Most kills (\d+) times in VS modes\.', lambda m: f'Mais abates {m[1]} vezes nos modos VS.'),
 (r'Most assists (\d+) times in VS modes\.', lambda m: f'Mais assistências {m[1]} vezes nos modos VS.'),
 (r'Most headshots (\d+) times in VS modes\.', lambda m: f'Mais tiros na cabeça {m[1]} vezes nos modos VS.'),
 (r'Most teammates saved (\d+) times in VS modes\.', lambda m: f'Mais companheiros salvos {m[1]} vezes nos modos VS.'),
 (r'Best kill/death ratio (\d+) times in VS modes\.', lambda m: f'Melhor proporção abates/mortes {m[1]} vezes nos modos VS.'),
 (r'Become the MVP (\d+) times in VS modes\.', lambda m: f'Seja o MVP {m[1]} vezes nos modos VS.'),
 (r'(\d+) one-shot kills in VS modes\.', lambda m: f'{m[1]} abates com um tiro nos modos VS.'),
 (r'(\d+) double kills in VS modes\.', lambda m: f'{m[1]} abates duplos nos modos VS.'),
 (r'(\d+) triple kills in VS modes\.', lambda m: f'{m[1]} abates triplos nos modos VS.'),
 (r'1 multi-kills in VS modes\.', lambda m: '1 multiabate nos modos VS.'),
 (r'(\d+) multi-kills in VS modes\.', lambda m: f'{m[1]} multiabates nos modos VS.'),
 (r'(\d+) assists in VS modes\.', lambda m: f'{m[1]} assistências nos modos VS.'),
 (r'(\d+) (.+) headshots in VS modes\.', lambda m: f'{m[1]} tiros na cabeça com {a(m[2])} nos modos VS.'),
 (r'(\d+) first-aid kits used on yourself in VS modes\.', lambda m: f'{m[1]} kits de primeiros socorros usados em si mesmo nos modos VS.'),
 (r'(\d+) first-aid kits used on others in VS modes\.', lambda m: f'{m[1]} kits de primeiros socorros usados em outros nos modos VS.'),
 (r'(\d+) melee kills in VS modes\.', lambda m: f'{m[1]} abates corpo a corpo nos modos VS.'),
 (r'(\d+) revenges in VS modes\.', lambda m: f'{m[1]} vinganças nos modos VS.'),
 (r'(\d+) critical condition kills in VS modes\.', lambda m: f'{m[1]} abates em estado crítico nos modos VS.'),
 (r'Objects destroyed with missiles: (\d+)', lambda m: f'Objetos destruídos com mísseis: {m[1]}'),
 (r'Consecutive kills: (\d+)', lambda m: f'Abates seguidos: {m[1]}'),
 (r'Kills with (.+): (\d+)', lambda m: f'Abates com {a(m[1])}: {m[2]}'),
]
def tr(en):
    for p,f in regras:
        m=re.fullmatch(p,en)
        if m: return f(m)
if __name__=='__main__':
    n=int(sys.argv[1])
    L=[l.rstrip('\n').split('\t') for l in open(os.path.join(R,f'texto/lotes/lote_{n:03d}.tsv'),encoding='utf-8')][1:]
    out=[f'{r[0]}|{tr(r[2])}' for r in L if tr(r[2])]
    open(os.path.join(R,f'texto/pt/lote_{n:03d}.txt'),'a' if '--anexar' in sys.argv else 'w',encoding='utf-8').write('\n'.join(out)+'\n')
    print(len(out),'de',len(L))
    for r in L:
        if not tr(r[2]): print('  manual:',r[0],r[2])
