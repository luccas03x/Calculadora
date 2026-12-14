<h1 align="center">Calculadora</h1>
<p align="center"><i>Calculadora com interface gráfica em Python (Tkinter), com parênteses, potência e raiz quadrada</i></p>

<p align="center">
  <img src="img/web.png" alt="Versão web da calculadora mostrando a conta 12×(3+4) = 84" width="360">
</p>

<p align="center">
  <a href="https://luccas03x.github.io/Calculadora/"><b>🔗 Abrir a calculadora no navegador</b></a>
</p>

---

## 📌 Sobre o projeto

A **Calculadora** é um programa de mesa feito em **Python** com a biblioteca **Tkinter**. A ideia era praticar a criação de uma interface gráfica e a lógica por trás de uma calculadora de verdade, que entende uma expressão inteira e não só uma conta por vez.

Ela faz:

- **As quatro operações**, com números decimais (aceita ponto ou vírgula)
- **Parênteses**, inclusive um dentro do outro. Os que ficarem abertos são fechados sozinhos no fim
- **Potência** (`xⁿ`), como `2^10`
- **Raiz quadrada** (`√`), de dois jeitos: com um número no visor, calcula a raiz dele na hora; com o visor vazio ou depois de um operador, abre `√(` para usar no meio da conta, como em `10 + √(36)`
- **Ordem das operações** correta: `2 + 3 × 4` dá `14`, e não `20`
- **Botão de apagar** (`⌫`) e **atalhos de teclado**

Em cima do resultado, em cinza, fica a conta que foi feita, para conferir o que foi digitado.

> ⚠️ **Projeto revisado em 2026.** Na primeira versão, a raiz quadrada só funcionava com um número sozinho no visor, alguns erros travavam o visor e o cálculo usava `eval()`, que executa qualquer código digitado. Na revisão, eu reescrevi a lógica de cálculo, corrigi esses problemas, organizei o repositório e fiz a versão web. A versão original continua no histórico de commits.

## 🖥️ Versão original e versão web

O programa é feito em **Python com Tkinter**, que abre uma janela no computador. Esse tipo de programa não roda no navegador, então não dava para publicá-lo no GitHub Pages.

Por isso eu fiz uma **versão web** (pasta `docs/`) com as mesmas funções, em HTML, CSS e JavaScript. A lógica de cálculo é a mesma do Python, passada para JavaScript: as duas versões dão os mesmos resultados e tratam os mesmos erros.

<p align="center">
  <img src="img/original.png" alt="Janela do programa em Python mostrando a conta 2^10+√(81) = 1033" width="300">
  <br>
  <sub>O programa em Python (Tkinter)</sub>
</p>

### ⌨️ Atalhos de teclado

Funcionam nas duas versões.

| Tecla | Ação |
| --- | --- |
| `0`–`9`, `.` ou `,` | Números |
| `+` `-` `*` `/` | Operações |
| `^` | Potência |
| `R` | Raiz quadrada |
| `(` `)` | Parênteses |
| `Enter` ou `=` | Calcular |
| `Backspace` | Apagar o último caractere |
| `Esc` | Limpar tudo |

## 🛠️ Tecnologias

**Programa em Python**

- Python 3
- Tkinter (interface gráfica, já vem com o Python)
- `math` (raiz quadrada)
- `unittest` (testes)
- PyInstaller (para gerar o executável, opcional)

**Versão web**

- HTML5, CSS3 e JavaScript puro, sem frameworks
- GitHub Pages para publicar

## 📁 Estrutura

```
Calculadora/
├── calculadora.py         # lógica de cálculo e interface (Tkinter)
├── test_calculadora.py    # testes automatizados
├── MinhaCalculadora.spec  # configuração do PyInstaller (executável)
├── docs/                  # versão web (GitHub Pages)
│   ├── index.html
│   ├── style.css
│   └── app.js
└── img/                   # imagens do README
```

## ▶️ Como executar

**Versão web:** é só abrir o [link do site](https://luccas03x.github.io/Calculadora/). Para rodar localmente, basta abrir o `docs/index.html` no navegador.

**Programa em Python:** não precisa instalar nenhuma biblioteca, só o Python.

1. Instale o **Python 3.8 ou superior**. No Linux, o Tkinter pode precisar ser instalado à parte (no Ubuntu: `sudo apt install python3-tk`).
2. Clone o repositório e entre na pasta:
   ```bash
   git clone https://github.com/luccas03x/Calculadora.git
   cd Calculadora
   ```
3. Execute:
   ```bash
   python calculadora.py
   ```

**Testes:**

```bash
python -m unittest
```

Os testes conferem as contas, a ordem das operações, a raiz quadrada, os casos de erro e as regras do visor.

**Executável (opcional):** com o PyInstaller instalado (`pip install pyinstaller`), o comando abaixo gera um programa que abre sem precisar do Python, na pasta `dist/`:

```bash
pyinstaller MinhaCalculadora.spec
```

## 🔧 O que mudou na revisão

Estes eram os problemas da primeira versão e o que eu fiz com cada um:

- **O cálculo usava `eval()`.** O `eval()` executa como código Python qualquer coisa que estiver no visor. Numa calculadora dá certo para contas, mas é uma prática perigosa. Troquei por um avaliador próprio, que lê a expressão símbolo por símbolo e respeita a ordem das operações (parênteses e raiz, potência, multiplicação e divisão, soma e subtração).
- **Raiz quadrada incompleta.** Ela só funcionava com um número sozinho no visor; com uma conta, dava erro. Agora ela calcula a raiz da conta inteira, ou abre `√(` para usar no meio de uma expressão.
- **Erro que travava o visor.** Num dos casos de erro da raiz, faltavam os parênteses em `limpar_visor`, então a função não era chamada e o "Erro" ficava grudado no número anterior.
- **Resultados estranhos.** `0.1 + 0.2` mostrava `0.30000000000000004`, e `√9` mostrava `3.0`. Agora os números são formatados: inteiros sem `.0`, decimais sem lixo de arredondamento e números muito grandes em notação científica.
- **Digitação sem regras.** Dava para digitar `5++×3` ou `1.2.3`. Agora um operador novo substitui o anterior, cada número aceita uma vírgula só e `2(3+4)` vira `2×(3+4)` automaticamente.
- **Potência aparecia como `**`.** O botão `xⁿ` escrevia o operador do Python no visor. Agora aparece `^`, e os sinais de vezes e dividir aparecem como `×` e `÷`.
- **Janela desalinhada.** O botão `C` ficava sozinho numa linha no fim, e os botões não acompanhavam o tamanho da janela. Reorganizei o teclado em grade, com o `=` maior, e acrescentei o botão de apagar.
- **Sem teclado.** Era preciso clicar em tudo. Agora a calculadora aceita as teclas da tabela acima.
- **Cores que não apareciam no macOS.** O `tk.Button` ignora a cor de fundo no macOS. Os botões passaram a ser `Label`s com clique, que ficam iguais em todos os sistemas.
- **Repositório pesado.** O repositório tinha a pasta do ambiente virtual (`venv_calc/`, com o pip inteiro) e as pastas geradas pelo PyInstaller (`build/` e `dist/`, com um executável de 12 MB que só roda no Linux). Tirei tudo e criei um `.gitignore`.
- **README com instruções erradas.** O README mandava rodar `python.main.py`, que não existe, e instalar um `requirements.txt`, que também não existia. Ele também dizia que a calculadora fazia as contas "de forma linear", mas o `eval()` já respeitava a ordem das operações.
- **Sem testes.** Separei a lógica de cálculo da interface e escrevi testes automatizados para ela.

## 👥 Créditos

A primeira versão da calculadora foi feita por [Vinicius (ViniViscas)](https://github.com/ViniViscas/Calculadora). A revisão do código, os testes, a versão web e este README são meus.
