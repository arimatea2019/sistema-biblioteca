import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from decimal import Decimal
from threading import Barrier

from biblioteca import Biblioteca, Livro, Usuario

HOJE = date(2026, 12, 2)


def biblioteca_com_dados() -> Biblioteca:
    biblioteca = Biblioteca()
    biblioteca.cadastrar_livro(Livro(1, "Dom Casmurro", "Machado de Assis", "Romance"))
    biblioteca.cadastrar_livro(Livro(2, "Duna", "Frank Herbert", "Ficção científica"))
    biblioteca.cadastrar_usuario(Usuario(1, "Ana", "001"))
    biblioteca.cadastrar_usuario(Usuario(2, "Bruno", "002"))
    return biblioteca


class CadastroTest(unittest.TestCase):
    def test_cadastro_e_consulta(self):
        biblioteca = biblioteca_com_dados()
        self.assertEqual(biblioteca.buscar_livro(1).titulo, "Dom Casmurro")
        self.assertEqual(biblioteca.buscar_usuario(2).nome, "Bruno")
        self.assertEqual(len(biblioteca.livros), 2)

    def test_identificador_duplicado(self):
        biblioteca = biblioteca_com_dados()
        with self.assertRaises(ValueError):
            biblioteca.cadastrar_livro(Livro(1, "Outro", "Autor", "Romance"))
        with self.assertRaises(ValueError):
            biblioteca.cadastrar_usuario(Usuario(1, "Outra", "003"))

    def test_consulta_inexistente(self):
        biblioteca = biblioteca_com_dados()
        with self.assertRaises(LookupError):
            biblioteca.buscar_livro(99)
        with self.assertRaises(LookupError):
            biblioteca.emprestar(1, 99, HOJE)

    def test_colecoes_expostas_nao_alteram_o_estado(self):
        biblioteca = biblioteca_com_dados()
        self.assertIsInstance(biblioteca.livros, tuple)
        with self.assertRaises(AttributeError):
            biblioteca.livros.append(Livro(3, "X", "Y", "Z"))


class EmprestimoTest(unittest.TestCase):
    def test_emprestimo_calcula_data_prevista_e_indisponibiliza(self):
        biblioteca = biblioteca_com_dados()
        emprestimo = biblioteca.emprestar(1, 1, HOJE)
        self.assertEqual(emprestimo.data_prevista_devolucao, HOJE + timedelta(days=7))
        self.assertTrue(emprestimo.ativo)
        self.assertFalse(biblioteca.livro_disponivel(1))

    def test_livro_nao_pode_ser_emprestado_duas_vezes(self):
        biblioteca = biblioteca_com_dados()
        biblioteca.emprestar(1, 1, HOJE)
        with self.assertRaises(ValueError):
            biblioteca.emprestar(1, 2, HOJE)

    def test_usuario_pode_ter_varios_emprestimos(self):
        biblioteca = biblioteca_com_dados()
        biblioteca.emprestar(1, 1, HOJE)
        biblioteca.emprestar(2, 1, HOJE)
        self.assertEqual(biblioteca.estatisticas(HOJE).emprestimos_por_usuario, {biblioteca.buscar_usuario(1): 2})

    def test_emprestimo_simultaneo_do_mesmo_livro(self):
        biblioteca = biblioteca_com_dados()
        largada = Barrier(2)

        def tentar(usuario_id):
            largada.wait()
            try:
                biblioteca.emprestar(1, usuario_id, HOJE)
                return True
            except ValueError:
                return False

        with ThreadPoolExecutor(max_workers=2) as executor:
            resultados = list(executor.map(tentar, [1, 2]))
        self.assertEqual(sorted(resultados), [False, True])
        self.assertEqual(len(biblioteca.emprestimos), 1)


class DevolucaoTest(unittest.TestCase):
    def test_devolucao_registra_data_e_libera_livro(self):
        biblioteca = biblioteca_com_dados()
        emprestimo = biblioteca.emprestar(1, 1, HOJE)
        devolvido = biblioteca.devolver(emprestimo.identificador, HOJE + timedelta(days=3))
        self.assertEqual(devolvido.data_devolucao, HOJE + timedelta(days=3))
        self.assertTrue(biblioteca.livro_disponivel(1))
        self.assertIsNone(emprestimo.data_devolucao)

    def test_nao_devolve_duas_vezes(self):
        biblioteca = biblioteca_com_dados()
        emprestimo = biblioteca.emprestar(1, 1, HOJE)
        biblioteca.devolver(emprestimo.identificador, HOJE)
        with self.assertRaises(ValueError):
            biblioteca.devolver(emprestimo.identificador, HOJE)

    def test_devolucao_antes_do_emprestimo(self):
        biblioteca = biblioteca_com_dados()
        emprestimo = biblioteca.emprestar(1, 1, HOJE)
        with self.assertRaises(ValueError):
            biblioteca.devolver(emprestimo.identificador, HOJE - timedelta(days=1))


class RelatoriosTest(unittest.TestCase):
    def test_relatorio_ignora_devolvidos_e_no_prazo(self):
        biblioteca = biblioteca_com_dados()
        atrasado = biblioteca.emprestar(1, 1, HOJE - timedelta(days=12))
        devolvido = biblioteca.emprestar(2, 2, HOJE - timedelta(days=20))
        biblioteca.devolver(devolvido.identificador, HOJE - timedelta(days=2))
        relatorio = biblioteca.relatorio_multas(HOJE)
        self.assertEqual([linha.emprestimo.identificador for linha in relatorio.linhas], [atrasado.identificador])
        self.assertEqual(relatorio.total, Decimal("10.00"))

    def test_estatisticas_da_biblioteca(self):
        biblioteca = biblioteca_com_dados()
        biblioteca.emprestar(1, 1, HOJE - timedelta(days=10))
        biblioteca.emprestar(2, 1, HOJE)
        estatisticas = biblioteca.estatisticas(HOJE)
        self.assertEqual(estatisticas.emprestimos_ativos, 2)
        self.assertEqual(estatisticas.emprestimos_atrasados, 1)
        self.assertEqual(estatisticas.total_multas, Decimal("6.00"))

    def test_filtro_por_categoria(self):
        biblioteca = biblioteca_com_dados()
        self.assertEqual([livro.titulo for livro in biblioteca.livros_da_categoria("Romance")], ["Dom Casmurro"])


if __name__ == "__main__":
    unittest.main()
