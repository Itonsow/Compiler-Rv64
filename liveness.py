"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from backend_api import InstructionLiveness
from ir import uses, defs


def solve_liveness(cfg): #funcao principal da vivacidade por bloco. calcula o use e o def de cada bloco e repete as equacoes ate nada mudar
    #raise NotImplementedError("implemente liveness")
    instrucoes = cfg.function.instructions

    # calcula o USE e o DEF de cada bloco
    use_bloco, def_bloco = calcular_use_def(cfg, instrucoes)

    # todos os conjuntos comecam vazios, inclusive o da entrada (ele pode crescer dps)
    live_in = {}
    live_out = {}
    for id_bloco in cfg.blocks:
        live_in[id_bloco] = set() #cria a entrada do bloco vazia, p o laco poder ler live_in[sucessor] sem dar erro
        live_out[id_bloco] = set() #saida tbm comeca vazia, vai crescendo a cada volta do ponto fixo

    # repete ate uma passada inteira n mudar nada (ponto fixo)
    mudou = True
    while mudou:
        mudou = False
        for id_bloco, bloco in cfg.blocks.items():
            novo_out = set() #LIVEOUT = uniao dos LIVEIN dos sucessores (bloco sem sucessor fica vazio)
            for sucessor in bloco.successors:
                novo_out = novo_out | live_in[sucessor] #o q algum sucessor precisa, esse bloco tem q entregar vivo

            novo_in = use_bloco[id_bloco] | (novo_out - def_bloco[id_bloco]) #LIVEIN = USE U (LIVEOUT - DEF)

            if novo_in != live_in[id_bloco] or novo_out != live_out[id_bloco]: #c mudou, guarda e repete mais uma vez
                live_in[id_bloco] = novo_in
                live_out[id_bloco] = novo_out
                mudou = True

    return Liveness(live_in, live_out)


def calcular_use_def(cfg, instrucoes): #calcula o USE e o DEF de cada bloco, andando de cima p baixo
    use_bloco = {}
    def_bloco = {}

    for id_bloco, bloco in cfg.blocks.items():
        lidos = set() #USE: vregs lidos antes de serem definidos no proprio bloco
        definidos = set() #DEF: todos os vregs definidos no bloco

        for indice in range(bloco.start, bloco.stop):
            instrucao = instrucoes[indice]

            for vreg in uses(instrucao): #primeiro as leituras, pq a instrucao le antes de escrever (ex: add v0, v0, v1)
                if vreg not in definidos: #c ja foi definido no bloco, o valor eh produzido aqui msm, n entra no USE
                    lidos.add(vreg)

            definidos.update(defs(instrucao)) #dps a escrita

        use_bloco[id_bloco] = lidos
        def_bloco[id_bloco] = definidos

    return use_bloco, def_bloco


def solve_instruction_liveness(cfg, liveness):
    """Retorne os conjuntos antes e depois de cada instrução."""
    #raise NotImplementedError("implemente solve_instruction_liveness")
    instrucoes = cfg.function.instructions
    antes = {} #vivos antes de cada instrucao (before)
    depois = {} #vivos dps de cada instrucao (after)

    for id_bloco, bloco in cfg.blocks.items():
        vivos = liveness.live_out[id_bloco].copy() #comeca pelo LIVEOUT do bloco (copia p n mexer no original)

        for indice in reversed(range(bloco.start, bloco.stop)): #anda de tras p frente no bloco (reversed inverte a ordem)
            instrucao = instrucoes[indice]
            depois[indice] = vivos.copy() #o q esta vivo agora eh o after dessa instrucao

            vivos = uses(instrucao) | (vivos - defs(instrucao)) #before = USE(i) U (after - DEF(i))
            antes[indice] = vivos.copy() #e vira o after da instrucao de cima

    return InstructionLiveness(antes, depois)
