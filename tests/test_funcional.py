import unittest
from dataclasses import FrozenInstanceError
from datetime import date
from decimal import Decimal

from biblioteca.funcional import (
    calcular_multa,
    contar_por,
    dias_de_atraso,
    esta_atrasado,
    filtrar_atrasados,
    filtrar_por_categoria,
    gerar_estatisticas,
    gerar_relatorio_multas,
)
from biblioteca.modelos import Emprestimo, Livro, Usuario

REFERENCIA = date(2026, 12, 2)

DOM_CASMURRO = Livro(1, "Dom Casmurro", "Machado de Assis", "Romance")
CODIGO_LIMPO = Livro(2, "Código Limpo", "Robert C. Martin", "Programação")
DUNA = Livro(3, "Duna", "Frank Herbert", "Ficção científica")
ANA = Usuario(1, "Ana", "001")
BRUNO = Usuario(2, "Bruno", "002")

ATRASADO_10_DIAS = Emprestimo(1, DOM_CASMURRO, ANA, date(2026, 11, 15), date(2026, 11, 22))
ATRASADO_3_DIAS = Emprestimo(2, CODIGO_LIMPO, ANA, date(2026, 11, 22), date(2026, 11, 29))
NO_PRAZO = Emprestimo(3, DUNA, BRUNO, date(2026, 11, 30), date(2026, 12, 7))
DEVOLVIDO_COM_ATRASO = Emprestimo(4, DUNA, BRUNO, date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 20))
VENCE_HOJE = Emprestimo(5, CODIGO_LIMPO, BRUNO, date(2026, 11, 25), REFERENCIA)

EMPRESTIMOS = (ATRASADO_10_DIAS, ATRASADO_3_DIAS, NO_PRAZO, DEVOLVIDO_COM_ATRASO)


class CalcularMultaTest(unittest.TestCase):
    def test_multa_de_dois_reais_por_dia(self):
        self.assertEqual(calcular_multa(3), Decimal("6.00"))

    def test_sem_atraso_sem_multa(self):
        self.assertEqual(calcular_multa(0), Decimal("0.00"))
        self.assertEqual(calcular_multa(-5), Decimal("0.00"))

    def test_valor_diario_informado(self):
        self.assertEqual(calcular_multa(4, Decimal("1.50")), Decimal("6.00"))

    def test_mesma_entrada_mesma_saida(self):
        self.assertEqual(calcular_multa(7), calcular_multa(7))


class AtrasoTest(unittest.TestCase):
    def test_dias_de_atraso(self):
        self.assertEqual(dias_de_atraso(ATRASADO_10_DIAS, REFERENCIA), 10)
        self.assertEqual(dias_de_atraso(NO_PRAZO, REFERENCIA), 0)

    def test_vence_hoje_nao_esta_atrasado(self):
        self.assertFalse(esta_atrasado(VENCE_HOJE, REFERENCIA))

    def test_devolvido_nao_esta_atrasado(self):
        self.assertFalse(esta_atrasado(DEVOLVIDO_COM_ATRASO, REFERENCIA))

    def test_filtrar_atrasados_considera_apenas_ativos_vencidos(self):
        self.assertEqual(filtrar_atrasados(EMPRESTIMOS, REFERENCIA), (ATRASADO_10_DIAS, ATRASADO_3_DIAS))


class FiltrarPorCategoriaTest(unittest.TestCase):
    def test_retorna_apenas_a_categoria(self):
        livros = [DOM_CASMURRO, CODIGO_LIMPO, DUNA]
        self.assertEqual(filtrar_por_categoria(livros, "Romance"), (DOM_CASMURRO,))

    def test_nao_altera_a_colecao_original(self):
        livros = [DOM_CASMURRO, CODIGO_LIMPO, DUNA]
        copia = list(livros)
        filtrar_por_categoria(livros, "Programação")
        self.assertEqual(livros, copia)


class RelatorioMultasTest(unittest.TestCase):
    def test_linhas_e_total(self):
        relatorio = gerar_relatorio_multas(EMPRESTIMOS, REFERENCIA)
        self.assertEqual([linha.emprestimo for linha in relatorio.linhas], [ATRASADO_10_DIAS, ATRASADO_3_DIAS])
        self.assertEqual([linha.valor for linha in relatorio.linhas], [Decimal("20.00"), Decimal("6.00")])
        self.assertEqual(relatorio.total, Decimal("26.00"))

    def test_sem_emprestimos_total_zero(self):
        self.assertEqual(gerar_relatorio_multas((), REFERENCIA).total, Decimal("0.00"))

    def test_nao_altera_emprestimos_originais(self):
        emprestimos = list(EMPRESTIMOS)
        gerar_relatorio_multas(emprestimos, REFERENCIA)
        self.assertEqual(tuple(emprestimos), EMPRESTIMOS)


class EstatisticasTest(unittest.TestCase):
    def test_contar_por_cria_novo_dicionario(self):
        self.assertEqual(contar_por(["a", "b", "a"], lambda item: item), {"a": 2, "b": 1})

    def test_estatisticas(self):
        estatisticas = gerar_estatisticas((DOM_CASMURRO, CODIGO_LIMPO, DUNA), EMPRESTIMOS, REFERENCIA)
        self.assertEqual(estatisticas.livros_por_categoria, {"Romance": 1, "Programação": 1, "Ficção científica": 1})
        self.assertEqual(estatisticas.emprestimos_por_usuario, {ANA: 2, BRUNO: 2})
        self.assertEqual(estatisticas.emprestimos_ativos, 3)
        self.assertEqual(estatisticas.emprestimos_atrasados, 2)
        self.assertEqual(estatisticas.total_multas, Decimal("26.00"))


class ImutabilidadeTest(unittest.TestCase):
    def test_entidades_nao_podem_ser_alteradas(self):
        with self.assertRaises(FrozenInstanceError):
            DOM_CASMURRO.titulo = "Outro"
        with self.assertRaises(FrozenInstanceError):
            ATRASADO_10_DIAS.data_devolucao = REFERENCIA

    def test_devolucao_gera_novo_emprestimo(self):
        devolvido = ATRASADO_10_DIAS.com_devolucao(REFERENCIA)
        self.assertIsNone(ATRASADO_10_DIAS.data_devolucao)
        self.assertEqual(devolvido.data_devolucao, REFERENCIA)


if __name__ == "__main__":
    unittest.main()
