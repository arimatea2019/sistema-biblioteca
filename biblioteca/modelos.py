from dataclasses import dataclass, replace
from datetime import date


@dataclass(frozen=True)
class Livro:
    identificador: int
    titulo: str
    autor: str
    categoria: str


@dataclass(frozen=True)
class Usuario:
    identificador: int
    nome: str
    matricula: str


@dataclass(frozen=True)
class Emprestimo:
    identificador: int
    livro: Livro
    usuario: Usuario
    data_emprestimo: date
    data_prevista_devolucao: date
    data_devolucao: date | None = None

    @property
    def ativo(self) -> bool:
        return self.data_devolucao is None

    def com_devolucao(self, data_devolucao: date) -> "Emprestimo":
        return replace(self, data_devolucao=data_devolucao)
