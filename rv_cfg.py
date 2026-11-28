"""Parte a implementar pelo grupo. Consulte ENUNCIADO.pdf."""
from backend_api import REGISTERS, CFG, BasicBlock, Liveness
from ir import Beq, Bne, Blt, Bge, Beqz, Bnez, Jump, Return, LabelInstr

#os desvios condicionais sao consultados nessa tabela. pulam p o destino c a condicao valer, senao seguem p a prox instrucao
DESVIOS = (Beq, Bne, Blt, Bge, Beqz, Bnez)


def build_cfg(function): #funcao principal do cfg. ela chama as funcoes q dividem as instrucoes em blocos e ligam os blocos
    #raise NotImplementedError("implemente rv_cfg")
    instrucoes = function.instructions

    # funcao sem instrucoes tem cfg vazio e sem entrada
    if not instrucoes:
        return CFG(function, {}, None)

    # descobre em quais indices comeca um bloco
    inicios = achar_inicios(instrucoes)

    # cria os blocos a partir desses inicios
    blocos = criar_blocos(inicios, len(instrucoes))

    # guarda em qual indice esta cada label, p saber p onde os desvios pulam
    indices_labels = achar_indices_labels(instrucoes)

    # liga cada bloco aos seus sucessores e predecessores
    ligar_blocos(blocos, instrucoes, indices_labels)

    return CFG(function, blocos, inicios[0]) #a entrada eh o primeiro bloco


def achar_inicios(instrucoes): #ve em quais indices comeca um bloco novo
    inicios = {0} #a primeira instrucao sempre comeca um bloco

    for indice, instrucao in enumerate(instrucoes):
        if isinstance(instrucao, LabelInstr): #todo label comeca um bloco
            inicios.add(indice)

        if isinstance(instrucao, DESVIOS) or isinstance(instrucao, (Jump, Return)): #dps de um desvio, jump ou return comeca outro bloco
            if indice + 1 < len(instrucoes): #so c ainda tiver instrucao dps dele
                inicios.add(indice + 1)

    return sorted(inicios) #em ordem, p saber onde cada bloco termina


def criar_blocos(inicios, quantidade): #cria um BasicBlock p cada inicio
    blocos = {}

    for posicao, inicio in enumerate(inicios):
        if posicao + 1 < len(inicios):
            fim = inicios[posicao + 1] #o bloco termina onde o prox comeca
        else:
            fim = quantidade #o ultimo bloco vai ate o fim da lista

        blocos[inicio] = BasicBlock(inicio, fim) #o id do bloco eh o seu start, e o stop n entra no bloco

    return blocos


def achar_indices_labels(instrucoes): #ve em qual indice esta cada label (o id do label eh diferente do indice da instrucao)
    indices_labels = {}

    for indice, instrucao in enumerate(instrucoes): #enumerate e n instrucoes.index(), pq instrucoes iguais seriam confundidas
        if isinstance(instrucao, LabelInstr):
            indices_labels[instrucao.label] = indice #como todo label comeca um bloco, esse indice eh o id do bloco

    return indices_labels


def ligar_blocos(blocos, instrucoes, indices_labels): #olha a ultima instrucao de cada bloco e decide p onde ele vai
    for inicio, bloco in blocos.items():
        ultima = instrucoes[bloco.stop - 1]

        if bloco.stop < len(instrucoes): #prox bloco no texto, c existir
            proximo = bloco.stop
        else:
            proximo = None

        #caso 1 desvio: vai p o destino ou continua no prox bloco
        if isinstance(ultima, DESVIOS):
            sucessores = {indices_labels[ultima.target]}
            if proximo is not None:
                sucessores.add(proximo)

        #caso 2 jump: vai so p o destino
        elif isinstance(ultima, Jump):
            sucessores = {indices_labels[ultima.target]}

        #caso 3 return: acaba a funcao, n tem sucessor
        elif isinstance(ultima, Return):
            sucessores = set()

        #caso 4 outra instrucao: continua no prox bloco
        else:
            if proximo is not None:
                sucessores = {proximo}
            else:
                sucessores = set()

        for sucessor in sucessores: #registra a seta nas duas pontas
            bloco.successors.add(sucessor)
            blocos[sucessor].predecessors.add(inicio) #o predecessor eh a msm seta, ao contrario
