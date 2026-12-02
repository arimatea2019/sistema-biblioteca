from collections.abc import Callable, Hashable, Iterable
from datetime import date
from decimal import Decimal
from functools import reduce
from typing import NamedTuple

from .modelos import Emprestimo, Livro, Usuario

MULTA_DIARIA = Decimal("2.00")
ZERO_REAIS = Decimal("0.00")


class LinhaMulta(NamedTuple):
    emprestimo: Emprestimo
    dias_atraso: int
    valor: Decimal


class RelatorioMultas(NamedTuple):
    linhas: tuple[LinhaMulta, ...]
    total: Decimal


class Estatisticas(NamedTuple):
    livros_por_categoria: dict[str, int]
    emprestimos_por_usuario: dict[Usuario, int]
    emprestimos_ativos: int
    emprestimos_atrasados: int
    total_multas: Decimal


def calcular_multa(dias_atraso: int, valor_diario: Decimal = MULTA_DIARIA) -> Decimal:
    return valor_diario * max(dias_atraso, 0)


def dias_de_atraso(emprestimo: Emprestimo, data_referencia: date) -> int:
    return max((data_referencia - emprestimo.data_prevista_devolucao).days, 0)


def esta_atrasado(emprestimo: Emprestimo, data_referencia: date) -> bool:
    return emprestimo.ativo and data_referencia > emprestimo.data_prevista_devolucao


def filtrar_por_categoria(livros: Iterable[Livro], categoria: str) -> tuple[Livro, ...]:
    return tuple(filter(lambda livro: livro.categoria == categoria, livros))


def filtrar_ativos(emprestimos: Iterable[Emprestimo]) -> tuple[Emprestimo, ...]:
    return tuple(filter(lambda emprestimo: emprestimo.ativo, emprestimos))


def filtrar_atrasados(emprestimos: Iterable[Emprestimo], data_referencia: date) -> tuple[Emprestimo, ...]:
    return tuple(filter(lambda emprestimo: esta_atrasado(emprestimo, data_referencia), emprestimos))


def gerar_linha_multa(emprestimo: Emprestimo, data_referencia: date) -> LinhaMulta:
    dias = dias_de_atraso(emprestimo, data_referencia)
    return LinhaMulta(emprestimo, dias, calcular_multa(dias))


def gerar_relatorio_multas(emprestimos: Iterable[Emprestimo], data_referencia: date) -> RelatorioMultas:
    atrasados = filter(lambda emprestimo: esta_atrasado(emprestimo, data_referencia), emprestimos)
    linhas = tuple(map(lambda emprestimo: gerar_linha_multa(emprestimo, data_referencia), atrasados))
    total = reduce(lambda acumulado, linha: acumulado + linha.valor, linhas, ZERO_REAIS)
    return RelatorioMultas(linhas, total)


def contar_por(itens: Iterable, chave: Callable[[object], Hashable]) -> dict:
    return reduce(lambda contagem, item: {**contagem, chave(item): contagem.get(chave(item), 0) + 1}, itens, {})


def gerar_estatisticas(livros: tuple[Livro, ...], emprestimos: tuple[Emprestimo, ...], data_referencia: date) -> Estatisticas:
    return Estatisticas(
        livros_por_categoria=contar_por(livros, lambda livro: livro.categoria),
        emprestimos_por_usuario=contar_por(emprestimos, lambda emprestimo: emprestimo.usuario),
        emprestimos_ativos=len(filtrar_ativos(emprestimos)),
        emprestimos_atrasados=len(filtrar_atrasados(emprestimos, data_referencia)),
        total_multas=gerar_relatorio_multas(emprestimos, data_referencia).total,
    )
