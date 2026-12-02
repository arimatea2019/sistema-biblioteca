import sys
from dataclasses import FrozenInstanceError
from datetime import date, timedelta
from decimal import Decimal

from biblioteca import Biblioteca, Livro, Usuario
from biblioteca.comparacao import total_multas_funcional, total_multas_imperativo
from biblioteca.funcional import Estatisticas, RelatorioMultas

LIVROS = (
    Livro(1, "Dom Casmurro", "Machado de Assis", "Romance"),
    Livro(2, "O Cortiço", "Aluísio Azevedo", "Romance"),
    Livro(3, "Código Limpo", "Robert C. Martin", "Programação"),
    Livro(4, "Entendendo Algoritmos", "Aditya Bhargava", "Programação"),
    Livro(5, "Fundação", "Isaac Asimov", "Ficção científica"),
    Livro(6, "Duna", "Frank Herbert", "Ficção científica"),
)

USUARIOS = (
    Usuario(1, "Ana Souza", "2023001"),
    Usuario(2, "Bruno Lima", "2023002"),
    Usuario(3, "Carla Mendes", "2023003"),
)


def formatar_moeda(valor: Decimal) -> str:
    return f"R$ {valor:.2f}".replace(".", ",")


def formatar_data(data: date | None) -> str:
    return data.strftime("%d/%m/%Y") if data else "-"


def ler_data_referencia(argumentos: list[str]) -> date:
    return date.fromisoformat(argumentos[1]) if len(argumentos) > 1 else date.today()


def montar_biblioteca(data_referencia: date) -> Biblioteca:
    biblioteca = Biblioteca()
    for livro in LIVROS:
        biblioteca.cadastrar_livro(livro)
    for usuario in USUARIOS:
        biblioteca.cadastrar_usuario(usuario)
    dias_atras = lambda dias: data_referencia - timedelta(days=dias)
    biblioteca.emprestar(1, 1, dias_atras(20))
    biblioteca.emprestar(3, 1, dias_atras(10))
    fundacao = biblioteca.emprestar(5, 2, dias_atras(12))
    biblioteca.devolver(fundacao.identificador, dias_atras(6))
    biblioteca.emprestar(6, 2, dias_atras(3))
    cortico = biblioteca.emprestar(2, 3, dias_atras(9))
    biblioteca.devolver(cortico.identificador, dias_atras(1))
    biblioteca.emprestar(5, 3, dias_atras(2))
    return biblioteca


def imprimir_titulo(texto: str) -> None:
    print(f"\n=== {texto} ===")


def imprimir_acervo(biblioteca: Biblioteca) -> None:
    imprimir_titulo("Acervo")
    for livro in biblioteca.livros:
        situacao = "disponível" if biblioteca.livro_disponivel(livro.identificador) else "emprestado"
        print(f"[{livro.identificador}] {livro.titulo} — {livro.autor} ({livro.categoria}): {situacao}")


def imprimir_emprestimos(biblioteca: Biblioteca) -> None:
    imprimir_titulo("Empréstimos registrados")
    for emprestimo in biblioteca.emprestimos:
        print(
            f"#{emprestimo.identificador} {emprestimo.livro.titulo} -> {emprestimo.usuario.nome} | "
            f"emprestado {formatar_data(emprestimo.data_emprestimo)} | "
            f"previsto {formatar_data(emprestimo.data_prevista_devolucao)} | "
            f"devolvido {formatar_data(emprestimo.data_devolucao)}"
        )


def demonstrar_regra_de_disponibilidade(biblioteca: Biblioteca, data_referencia: date) -> None:
    imprimir_titulo("Tentativa de emprestar livro já emprestado")
    try:
        biblioteca.emprestar(1, 2, data_referencia)
    except ValueError as erro:
        print(f"Operação recusada: {erro}")


def imprimir_categoria(biblioteca: Biblioteca, categoria: str) -> None:
    imprimir_titulo(f"Livros da categoria {categoria}")
    for livro in biblioteca.livros_da_categoria(categoria):
        print(f"- {livro.titulo}")


def imprimir_relatorio(relatorio: RelatorioMultas, data_referencia: date) -> None:
    imprimir_titulo(f"Relatório de multas em {formatar_data(data_referencia)}")
    for linha in relatorio.linhas:
        print(
            f"{linha.emprestimo.usuario.nome} | {linha.emprestimo.livro.titulo} | "
            f"{linha.dias_atraso} dia(s) de atraso | {formatar_moeda(linha.valor)}"
        )
    print(f"Total: {formatar_moeda(relatorio.total)}")


def imprimir_estatisticas(estatisticas: Estatisticas) -> None:
    imprimir_titulo("Estatísticas")
    for categoria, quantidade in estatisticas.livros_por_categoria.items():
        print(f"Livros em {categoria}: {quantidade}")
    for usuario, quantidade in estatisticas.emprestimos_por_usuario.items():
        print(f"Empréstimos de {usuario.nome}: {quantidade}")
    print(f"Empréstimos ativos: {estatisticas.emprestimos_ativos}")
    print(f"Empréstimos ativos em atraso: {estatisticas.emprestimos_atrasados}")
    print(f"Valor total das multas: {formatar_moeda(estatisticas.total_multas)}")


def imprimir_comparacao(biblioteca: Biblioteca, data_referencia: date) -> None:
    imprimir_titulo("Comparação imperativo x funcional (total de multas)")
    imperativo = total_multas_imperativo(biblioteca.emprestimos, data_referencia)
    funcional = total_multas_funcional(biblioteca.emprestimos, data_referencia)
    print(f"Imperativo: {formatar_moeda(imperativo)}")
    print(f"Funcional:  {formatar_moeda(funcional)}")
    print(f"Resultados equivalentes: {'sim' if imperativo == funcional else 'não'}")


def demonstrar_imutabilidade(biblioteca: Biblioteca) -> None:
    imprimir_titulo("Imutabilidade")
    acervo = biblioteca.livros
    romances = biblioteca.livros_da_categoria("Romance")
    print(f"Acervo após filtrar: {len(acervo)} livros (filtro devolveu {len(romances)}, original intacto)")
    try:
        acervo[0].titulo = "Outro título"
    except FrozenInstanceError:
        print(f"Não é possível alterar '{acervo[0].titulo}': objeto imutável")


def main() -> None:
    data_referencia = ler_data_referencia(sys.argv)
    biblioteca = montar_biblioteca(data_referencia)
    imprimir_acervo(biblioteca)
    imprimir_emprestimos(biblioteca)
    demonstrar_regra_de_disponibilidade(biblioteca, data_referencia)
    imprimir_categoria(biblioteca, "Ficção científica")
    imprimir_relatorio(biblioteca.relatorio_multas(data_referencia), data_referencia)
    imprimir_estatisticas(biblioteca.estatisticas(data_referencia))
    imprimir_comparacao(biblioteca, data_referencia)
    demonstrar_imutabilidade(biblioteca)


if __name__ == "__main__":
    main()
