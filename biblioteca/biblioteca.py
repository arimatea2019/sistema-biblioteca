from datetime import date, timedelta
from itertools import count
from threading import Lock

from . import funcional
from .modelos import Emprestimo, Livro, Usuario

PRAZO_DIAS = 7


class Biblioteca:
    def __init__(self):
        self._livros: dict[int, Livro] = {}
        self._usuarios: dict[int, Usuario] = {}
        self._emprestimos: dict[int, Emprestimo] = {}
        self._livros_emprestados: set[int] = set()
        self._sequencia_emprestimos = count(1)
        self._trava = Lock()

    @property
    def livros(self) -> tuple[Livro, ...]:
        return tuple(self._livros.values())

    @property
    def emprestimos(self) -> tuple[Emprestimo, ...]:
        return tuple(self._emprestimos.values())

    def cadastrar_livro(self, livro: Livro) -> None:
        if livro.identificador in self._livros:
            raise ValueError(f"Já existe livro com identificador {livro.identificador}")
        self._livros[livro.identificador] = livro

    def cadastrar_usuario(self, usuario: Usuario) -> None:
        if usuario.identificador in self._usuarios:
            raise ValueError(f"Já existe usuário com identificador {usuario.identificador}")
        self._usuarios[usuario.identificador] = usuario

    def buscar_livro(self, livro_id: int) -> Livro:
        return self._livros[livro_id]

    def buscar_usuario(self, usuario_id: int) -> Usuario:
        return self._usuarios[usuario_id]

    def livro_disponivel(self, livro_id: int) -> bool:
        self.buscar_livro(livro_id)
        return livro_id not in self._livros_emprestados

    def livros_da_categoria(self, categoria: str) -> tuple[Livro, ...]:
        return funcional.filtrar_por_categoria(self.livros, categoria)

    def emprestar(self, livro_id: int, usuario_id: int, data_emprestimo: date) -> Emprestimo:
        with self._trava:
            livro = self.buscar_livro(livro_id)
            usuario = self.buscar_usuario(usuario_id)
            if livro_id in self._livros_emprestados:
                raise ValueError(f"O livro '{livro.titulo}' já está emprestado")
            emprestimo = Emprestimo(
                identificador=next(self._sequencia_emprestimos),
                livro=livro,
                usuario=usuario,
                data_emprestimo=data_emprestimo,
                data_prevista_devolucao=data_emprestimo + timedelta(days=PRAZO_DIAS),
            )
            self._emprestimos[emprestimo.identificador] = emprestimo
            self._livros_emprestados.add(livro_id)
            return emprestimo

    def devolver(self, emprestimo_id: int, data_devolucao: date) -> Emprestimo:
        with self._trava:
            emprestimo = self._emprestimos[emprestimo_id]
            if not emprestimo.ativo:
                raise ValueError(f"O empréstimo {emprestimo_id} já foi devolvido")
            if data_devolucao < emprestimo.data_emprestimo:
                raise ValueError("A data de devolução não pode ser anterior à data do empréstimo")
            devolvido = emprestimo.com_devolucao(data_devolucao)
            self._emprestimos[emprestimo_id] = devolvido
            self._livros_emprestados.remove(emprestimo.livro.identificador)
            return devolvido

    def relatorio_multas(self, data_referencia: date) -> funcional.RelatorioMultas:
        return funcional.gerar_relatorio_multas(self.emprestimos, data_referencia)

    def estatisticas(self, data_referencia: date) -> funcional.Estatisticas:
        return funcional.gerar_estatisticas(self.livros, self.emprestimos, data_referencia)
