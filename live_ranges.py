"""Construa os LRs globais da função. Consulte ENUNCIADO.pdf."""
from ir import VReg, defs

# um ponto eh (indice da instrucao, "before" ou "after", vreg)
# um LR junta os pontos q precisam ficar no msm lugar (msm registrador ou msm posicao na memoria)
def build_live_ranges(cfg, points): #funcao principal dos LRs. acha os pontos, liga os q sao o msm valor e da um LR p cada grupo
    #raise NotImplementedError("implemente build_live_ranges")
    instrucoes = cfg.function.instructions

    # descobre todos os pontos da funcao
    pontos = achar_pontos(instrucoes, points)

    # no comeco nenhum ponto tem vizinho
    vizinhos = {}
    for ponto in pontos:
        vizinhos[ponto] = set() #cria um conjunto vazio de vizinhos p cada ponto (um set novo p cada um, p n compartilharem o msm)

    # liga os pontos q guardam o msm valor
    ligar_dentro_das_instrucoes(instrucoes, points, vizinhos)
    ligar_entre_instrucoes(cfg, points, vizinhos)
    ligar_arestas_do_cfg(cfg, points, vizinhos)

    # da um LR novo p cada grupo de pontos ligados
    return criar_lrs(cfg, pontos, vizinhos)


def achar_pontos(instrucoes, points): #lista todos os pontos: os vivos antes e dps de cada instrucao + as definicoes mortas
    pontos = []

    for indice in range(len(instrucoes)):
        for vreg in points.before[indice]: #vivos antes da instrucao
            pontos.append((indice, "before", vreg))

        for vreg in points.after[indice]: #vivos dps da instrucao
            pontos.append((indice, "after", vreg))

        for vreg in defs(instrucoes[indice]): #definicao morta: escreve no vreg mas ninguem le dps
            if vreg not in points.after[indice]:
                pontos.append((indice, "after", vreg))

    return pontos


def ligar(vizinhos, ponto_a, ponto_b): #anota q os dois pontos sao o msm valor (a ligacao vale p os dois lados)
    vizinhos[ponto_a].add(ponto_b)
    vizinhos[ponto_b].add(ponto_a)


def ligar_dentro_das_instrucoes(instrucoes, points, vizinhos): #liga o antes e o dps da msm instrucao
    for indice in range(len(instrucoes)):
        definidos = defs(instrucoes[indice])

        for vreg in points.before[indice]:
            if vreg in points.after[indice] and vreg not in definidos: #vivo dos dois lados e a instrucao n reescreve ele, ent eh o msm valor
                ligar(vizinhos, (indice, "before", vreg), (indice, "after", vreg))


def ligar_entre_instrucoes(cfg, points, vizinhos): #liga o dps de uma instrucao com o antes da prox, dentro do msm bloco
    for bloco in cfg.blocks.values():
        for indice in range(bloco.start, bloco.stop - 1): #ate a penultima, pq a ultima n tem prox dentro do bloco
            for vreg in points.after[indice]:
                if vreg in points.before[indice + 1]: #vivo nos dois pontos
                    ligar(vizinhos, (indice, "after", vreg), (indice + 1, "before", vreg))


def ligar_arestas_do_cfg(cfg, points, vizinhos): #liga o fim de um bloco com o comeco de cada sucessor (inclusive as voltas dos lacos)
    for bloco in cfg.blocks.values():
        ultima = bloco.stop - 1 #ultima instrucao do bloco

        for sucessor in bloco.successors:
            primeira = sucessor #o id do bloco eh o indice da sua primeira instrucao

            for vreg in points.after[ultima]:
                if vreg in points.before[primeira]: #o valor sai deste bloco e chega vivo no sucessor
                    ligar(vizinhos, (ultima, "after", vreg), (primeira, "before", vreg))


def criar_lrs(cfg, pontos, vizinhos): #cada grupo de pontos ligados vira um LR (busca com pilha, igual ao alcance do lab 5)
    funcao = cfg.function.function #simbolo da funcao, eh o dono dos LRs
    resultado = {}
    proximo_id = 0 #cada LR ganha um id diferente: 0, 1, 2, ...

    for ponto in pontos:
        if ponto in resultado: #ja ganhou LR por estar no grupo de outro ponto
            continue

        lr = VReg(funcao, proximo_id) #grupo novo, cria um LR
        proximo_id = proximo_id + 1

        pendentes = [ponto] #pilha de pontos p visitar
        while pendentes:
            atual = pendentes.pop()
            if atual in resultado: #ja visitado, pula (impede de ficar rodando em circulos)
                continue
            resultado[atual] = lr #marca o ponto com o LR do grupo
            pendentes.extend(vizinhos[atual]) #coloca os vizinhos na pilha

    return resultado
