import unittest
from datetime import date
from decimal import Decimal

from biblioteca.comparacao import total_multas_funcional, total_multas_imperativo
from biblioteca.modelos import Emprestimo, Livro, Usuario

REFERENCIA = date(2026, 12, 2)
LIVRO = Livro(1, "Duna", "Frank Herbert", "Ficção científica")
USUARIO = Usuario(1, "Ana", "001")

CENARIOS = {
    "vazio": (),
    "todos_no_prazo": (Emprestimo(1, LIVRO, USUARIO, date(2026, 12, 1), date(2026, 12, 8)),),
    "misto": (
        Emprestimo(1, LIVRO, USUARIO, date(2026, 11, 1), date(2026, 11, 8)),
        Emprestimo(2, LIVRO, USUARIO, date(2026, 11, 20), date(2026, 11, 27)),
        Emprestimo(3, LIVRO, USUARIO, date(2026, 11, 1), date(2026, 11, 8), date(2026, 11, 30)),
        Emprestimo(4, LIVRO, USUARIO, date(2026, 11, 25), REFERENCIA),
    ),
}


class ComparacaoTest(unittest.TestCase):
    def test_versoes_produzem_o_mesmo_resultado(self):
        for nome, emprestimos in CENARIOS.items():
            with self.subTest(cenario=nome):
                self.assertEqual(
                    total_multas_imperativo(emprestimos, REFERENCIA),
                    total_multas_funcional(emprestimos, REFERENCIA),
                )

    def test_valor_esperado_no_cenario_misto(self):
        self.assertEqual(total_multas_funcional(CENARIOS["misto"], REFERENCIA), Decimal("58.00"))


if __name__ == "__main__":
    unittest.main()
