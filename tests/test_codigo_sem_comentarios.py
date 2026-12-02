import ast
import io
import tokenize
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVOS = sorted(caminho for caminho in RAIZ.rglob("*.py") if ".venv" not in caminho.parts)


def possui_comentario(codigo: str) -> bool:
    tokens = tokenize.generate_tokens(io.StringIO(codigo).readline)
    return any(token.type == tokenize.COMMENT for token in tokens)


def possui_docstring(codigo: str) -> bool:
    nos = (ast.parse(codigo), *ast.walk(ast.parse(codigo)))
    com_corpo = filter(lambda no: isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)), nos)
    return any(map(lambda no: ast.get_docstring(no) is not None, com_corpo))


class CodigoSemComentariosTest(unittest.TestCase):
    def test_varre_algum_arquivo(self):
        self.assertGreater(len(ARQUIVOS), 5)

    def test_nenhum_arquivo_tem_comentario_ou_docstring(self):
        for caminho in ARQUIVOS:
            with self.subTest(arquivo=str(caminho.relative_to(RAIZ))):
                codigo = caminho.read_text(encoding="utf-8")
                self.assertFalse(possui_comentario(codigo))
                self.assertFalse(possui_docstring(codigo))


if __name__ == "__main__":
    unittest.main()
