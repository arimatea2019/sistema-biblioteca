from collections.abc import Iterable
from datetime import date
from decimal import Decimal
from functools import reduce
from operator import add

from .funcional import MULTA_DIARIA, ZERO_REAIS, calcular_multa, dias_de_atraso, esta_atrasado
from .modelos import Emprestimo


def total_multas_imperativo(emprestimos: Iterable[Emprestimo], data_referencia: date) -> Decimal:
    total = ZERO_REAIS
    for emprestimo in emprestimos:
        if emprestimo.data_devolucao is None and data_referencia > emprestimo.data_prevista_devolucao:
            dias = (data_referencia - emprestimo.data_prevista_devolucao).days
            total = total + dias * MULTA_DIARIA
    return total


def total_multas_funcional(emprestimos: Iterable[Emprestimo], data_referencia: date) -> Decimal:
    atrasados = filter(lambda emprestimo: esta_atrasado(emprestimo, data_referencia), emprestimos)
    multas = map(lambda emprestimo: calcular_multa(dias_de_atraso(emprestimo, data_referencia)), atrasados)
    return reduce(add, multas, ZERO_REAIS)
