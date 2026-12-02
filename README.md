# Sistema de Gerenciamento de Biblioteca

Projeto final da disciplina **Paradigmas de Linguagens de Programação** (UNIPÊ, 2026.2).
Integra **Programação Orientada a Objetos** e **Programação Funcional** em um sistema de biblioteca:
cadastro de livros e usuários, empréstimos, devoluções, controle de disponibilidade, multas por atraso,
relatórios e estatísticas. Os dados ficam em memória, sem banco de dados.

## Integrante

- José de Arimatéa Ferreira dos Santos Filho — RGM 33230609

## Linguagem e requisitos

- Python 3.10 ou superior
- Somente a biblioteca padrão, sem dependências externas

## Como executar

```bash
python3 main.py
python3 main.py 2026-12-02
```

O argumento opcional é a **data de referência** no formato `AAAA-MM-DD`, usada para calcular atrasos e
multas. Sem argumento, o sistema usa a data de hoje. A demonstração cadastra livros e usuários, registra
empréstimos e devoluções, tenta emprestar um livro que já está emprestado e exibe o filtro por categoria,
o relatório de multas, as estatísticas, a comparação entre paradigmas e a imutabilidade dos objetos.

## Como testar

```bash
python3 -m unittest -v
```

São 35 testes, que cobrem as regras de negócio, as funções puras, a imutabilidade, o empréstimo
simultâneo do mesmo livro, a equivalência entre as versões imperativa e funcional e a ausência de
comentários no código-fonte.

## Estrutura

```
sistema-biblioteca/
├── main.py                  demonstração executável (entrada e saída)
├── biblioteca/
│   ├── modelos.py           Livro, Usuario, Emprestimo (objetos imutáveis)
│   ├── biblioteca.py        Biblioteca: estado e operações de gerenciamento
│   ├── funcional.py         funções puras: filtros, multas, relatório e estatísticas
│   └── comparacao.py        total de multas nas versões imperativa e funcional
└── tests/                   testes automatizados (unittest)
```

## Modelagem orientada a objetos

| Classe | Responsabilidade |
|---|---|
| `Livro` | Representa um livro do acervo: identificador, título, autor e categoria. |
| `Usuario` | Representa uma pessoa cadastrada: identificador, nome e matrícula. |
| `Emprestimo` | Representa a retirada de **um** livro por **um** usuário: datas de empréstimo, prevista e efetiva de devolução. Informa se está ativo e gera uma nova versão de si mesmo ao ser devolvido. |
| `Biblioteca` | Gerencia o sistema: cadastra e consulta livros e usuários, registra empréstimos e devoluções, consulta empréstimos e disponibiliza relatório e estatísticas. |

**Relacionamentos:** a `Biblioteca` agrega vários livros, usuários e empréstimos (1 para \*).
Cada `Emprestimo` referencia exatamente um `Livro` e um `Usuario` (\* para 1), e um usuário pode ter
vários empréstimos.

**Encapsulamento:** o estado da `Biblioteca` fica em atributos privados (`_livros`, `_usuarios`,
`_emprestimos`, `_livros_emprestados`). Para fora, as coleções saem como tuplas (somente leitura) e toda
alteração passa pelos métodos `cadastrar_*`, `emprestar` e `devolver`, que validam as regras antes de
mudar o estado.

**Disponibilidade:** não fica guardada no livro. A biblioteca mantém o conjunto `_livros_emprestados`,
atualizado só em `emprestar` e `devolver`; um livro está disponível quando não está nesse conjunto. A
consulta é O(1), então emprestar e consultar não ficam mais lentos conforme o histórico de empréstimos
cresce (100 mil empréstimos registrados em menos de 0,2 s).

## Regras de negócio

1. Um usuário pode ter vários empréstimos; cada empréstimo tem um único usuário e um único livro.
2. Um livro não pode estar emprestado a mais de um usuário ao mesmo tempo (`emprestar` recusa).
3. Cada livro é um exemplar único.
4. A devolução registra a data e torna o livro disponível de novo.
5. Um empréstimo está atrasado quando a data prevista já passou e o livro não foi devolvido.
6. Multa de R$ 2,00 por dia de atraso; sem atraso, sem multa.
7. O relatório de multas considera apenas empréstimos ativos e atrasados na data de referência informada.
8. Empréstimos já devolvidos não geram multa; não há reservas nem múltiplos exemplares.

O prazo de devolução é de 7 dias (`PRAZO_DIAS`).
Valores em dinheiro usam `Decimal`, para evitar erro de arredondamento de ponto flutuante.

## Programação funcional

Todas as funções de `biblioteca/funcional.py` são **puras**: o resultado depende só dos argumentos,
não leem nem alteram estado externo e não modificam as coleções recebidas.

| Funcionalidade | Função | Operações |
|---|---|---|
| Filtragem de livros por categoria | `filtrar_por_categoria` | `filter` |
| Cálculo de multa | `calcular_multa(dias_atraso, valor_diario)` | função pura |
| Empréstimos atrasados | `filtrar_atrasados` | `filter` |
| Relatório de multas | `gerar_relatorio_multas` | `filter` → `map` → `reduce` |
| Estatísticas | `gerar_estatisticas`, `contar_por` | `reduce`, `filter` |

**Relatório de multas:** `filter` seleciona os empréstimos ativos e atrasados, `map` transforma cada um
em uma linha com dias de atraso e valor, e `reduce` soma os valores. A data de referência vem por
parâmetro e a multa diária é fixa em R$ 2,00.

**Estatísticas:** quantidade de livros por categoria e de empréstimos por usuário (`reduce` por meio de
`contar_por`, uma função de alta ordem que recebe a função de chave), empréstimos ativos, ativos em
atraso e valor total das multas (`reduce` do relatório).

**Imutabilidade:** `Livro`, `Usuario` e `Emprestimo` são `dataclass(frozen=True)`: qualquer tentativa
de alterar um atributo gera erro. A devolução não altera o empréstimo existente; `com_devolucao` cria
um novo objeto com a data preenchida. As funções devolvem tuplas e dicionários novos, e `contar_por`
cria um dicionário novo a cada passo do `reduce` em vez de alterar o acumulador.

**Separação entre puro e impuro:** a `Biblioteca` concentra as operações com efeito colateral (alterar o
estado em `emprestar` e `devolver`) e delega todo cálculo às funções puras. A entrada e a saída
(`print`, data atual) ficam só em `main.py`.

## Comparação entre paradigmas

`biblioteca/comparacao.py` calcula o **valor total das multas** de duas formas:

- `total_multas_imperativo`: laço `for`, condicional `if` e um acumulador que é reatribuído a cada volta.
- `total_multas_funcional`: `filter` dos atrasados, `map` para a multa de cada um e `reduce` para somar.

As duas produzem o mesmo resultado para as mesmas entradas; o teste `tests/test_comparacao.py` confere
isso em vários cenários, e a demonstração também imprime as duas.

## Empréstimo simultâneo

`emprestar` verifica a disponibilidade e depois registra o empréstimo. Se duas requisições fizerem isso
ao mesmo tempo, as duas podem ver o livro como disponível e emprestá-lo duas vezes. Funções puras e
objetos imutáveis não resolvem isso, porque o problema está no estado compartilhado da biblioteca. Por
isso `emprestar` e `devolver` executam a verificação e o registro dentro de uma trava (`threading.Lock`),
o que torna a operação atômica. O teste `test_emprestimo_simultaneo_do_mesmo_livro` dispara duas
tentativas ao mesmo tempo e confere que apenas uma é aceita.
