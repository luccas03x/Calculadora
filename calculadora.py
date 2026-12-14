"""
Calculadora em Python com interface gráfica (Tkinter).

O arquivo tem duas partes:
  1. A lógica de cálculo: lê a expressão do visor e calcula o resultado,
     respeitando a ordem das operações, sem usar eval().
  2. A interface: a janela, o visor, os botões e os atalhos de teclado.

Para abrir a calculadora:  python calculadora.py
"""

import math

# --------------------------------------------------------------------
# 1. Lógica de cálculo
# --------------------------------------------------------------------

# Símbolos que aparecem no visor
SOMA, SUBTRACAO, MULTIPLICACAO, DIVISAO = "+", "−", "×", "÷"
POTENCIA, RAIZ = "^", "√"
OPERADORES = (SOMA, SUBTRACAO, MULTIPLICACAO, DIVISAO, POTENCIA)

# Teclas do teclado que viram símbolos do visor
EQUIVALENTES = {"*": MULTIPLICACAO, "/": DIVISAO, "-": SUBTRACAO, "x": MULTIPLICACAO, ",": "."}


class ErroDeCalculo(Exception):
    """Expressão inválida ou conta impossível (como divisão por zero)."""


def separar_em_partes(expressao):
    """Quebra o texto do visor em números, operadores e parênteses."""
    expressao = expressao.replace(",", ".")
    partes = []
    i = 0
    while i < len(expressao):
        caractere = expressao[i]
        if caractere == " ":
            i += 1
        elif caractere.isdigit() or caractere == ".":
            inicio = i
            while i < len(expressao) and (expressao[i].isdigit() or expressao[i] == "."):
                i += 1
            texto = expressao[inicio:i]
            if texto.count(".") > 1 or texto == ".":
                raise ErroDeCalculo(f"Número inválido: {texto}")
            partes.append(float(texto))
        else:
            caractere = EQUIVALENTES.get(caractere, caractere)
            if caractere not in OPERADORES + (RAIZ, "(", ")"):
                raise ErroDeCalculo(f"Símbolo desconhecido: {caractere}")
            partes.append(caractere)
            i += 1
    return partes


class Avaliador:
    """
    Calcula a expressão respeitando a ordem das operações:
      1. parênteses e raiz quadrada
      2. potência (da direita para a esquerda: 2^3^2 = 2^9)
      3. sinal negativo (−2^2 = −4)
      4. multiplicação e divisão
      5. soma e subtração
    """

    def __init__(self, partes):
        self.partes = partes
        self.posicao = 0

    def proxima(self):
        return self.partes[self.posicao] if self.posicao < len(self.partes) else None

    def consumir(self):
        parte = self.proxima()
        self.posicao += 1
        return parte

    def calcular(self):
        if not self.partes:
            raise ErroDeCalculo("Expressão vazia")
        resultado = self.soma_e_subtracao()
        if self.proxima() is not None:
            raise ErroDeCalculo(f"Sobrou '{self.proxima()}' na expressão")
        return resultado

    def soma_e_subtracao(self):
        resultado = self.multiplicacao_e_divisao()
        while self.proxima() in (SOMA, SUBTRACAO):
            if self.consumir() == SOMA:
                resultado += self.multiplicacao_e_divisao()
            else:
                resultado -= self.multiplicacao_e_divisao()
        return resultado

    def multiplicacao_e_divisao(self):
        resultado = self.sinal()
        while self.proxima() in (MULTIPLICACAO, DIVISAO):
            if self.consumir() == MULTIPLICACAO:
                resultado *= self.sinal()
            else:
                divisor = self.sinal()
                if divisor == 0:
                    raise ErroDeCalculo("Divisão por zero")
                resultado /= divisor
        return resultado

    def sinal(self):
        if self.proxima() == SUBTRACAO:
            self.consumir()
            return -self.sinal()
        if self.proxima() == SOMA:
            self.consumir()
            return self.sinal()
        return self.potencia()

    def potencia(self):
        base = self.valor()
        if self.proxima() == POTENCIA:
            self.consumir()
            expoente = self.sinal()
            try:
                resultado = base ** expoente
            except (OverflowError, ZeroDivisionError):
                raise ErroDeCalculo("Potência fora do limite")
            if isinstance(resultado, complex):
                raise ErroDeCalculo("Potência sem resultado real")
            return resultado
        return base

    def valor(self):
        parte = self.consumir()
        if isinstance(parte, float):
            return parte
        if parte == "(":
            resultado = self.soma_e_subtracao()
            if self.consumir() != ")":
                raise ErroDeCalculo("Parêntese não fechado")
            return resultado
        if parte == RAIZ:
            radicando = self.valor()
            if radicando < 0:
                raise ErroDeCalculo("Raiz de número negativo")
            return math.sqrt(radicando)
        raise ErroDeCalculo("Expressão incompleta")


def fechar_parenteses(expressao):
    """Fecha os parênteses que ficaram abertos no fim: '2×(3+4' vira '2×(3+4)'."""
    abertos = expressao.count("(") - expressao.count(")")
    return expressao + ")" * max(abertos, 0)


def calcular_expressao(expressao):
    """Recebe o texto do visor e devolve o resultado como número."""
    partes = separar_em_partes(fechar_parenteses(expressao))
    resultado = Avaliador(partes).calcular()
    if math.isinf(resultado) or math.isnan(resultado):
        raise ErroDeCalculo("Resultado fora do limite")
    return resultado


def formatar_numero(numero):
    """
    Mostra o número de um jeito limpo:
      5.0 vira 5, 0.1 + 0.2 mostra 0.3 (e não 0.30000000000000004),
      números muito grandes ou muito pequenos aparecem em notação científica.
    """
    if numero == 0:
        return "0"
    if abs(numero) >= 1e15 or abs(numero) < 1e-9:
        mantissa, expoente = f"{numero:.10e}".split("e")
        mantissa = mantissa.rstrip("0").rstrip(".")
        return f"{mantissa}e{int(expoente)}"
    texto = f"{numero:.12g}" if abs(numero) >= 1 else f"{round(numero, 12):.12f}"
    if "." in texto and "e" not in texto:
        texto = texto.rstrip("0").rstrip(".")
    return texto


# --------------------------------------------------------------------
# 2. Interface gráfica (Tkinter)
# --------------------------------------------------------------------

CORES = {
    "fundo": "#0E0E0E",           # fundo da janela
    "botao": "#1C1C1C",           # botões de número
    "botao_operador": "#2A2A2A",  # botões de operação
    "botao_igual": "#FF9500",     # botão de igual
    "botao_clicado": "#3A3A3A",
    "texto": "#FFFFFF",
    "texto_operador": "#FF9500",
    "texto_secundario": "#8A8A8A",
}

# Cada botão: (texto, linha, coluna, quantas linhas ocupa, quantas colunas ocupa)
BOTOES = [
    ("C", 0, 0, 1, 1), ("⌫", 0, 1, 1, 1), ("(", 0, 2, 1, 1), (")", 0, 3, 1, 1),
    ("√", 1, 0, 1, 1), ("xⁿ", 1, 1, 1, 1), (DIVISAO, 1, 2, 1, 1), (MULTIPLICACAO, 1, 3, 1, 1),
    ("7", 2, 0, 1, 1), ("8", 2, 1, 1, 1), ("9", 2, 2, 1, 1), (SUBTRACAO, 2, 3, 1, 1),
    ("4", 3, 0, 1, 1), ("5", 3, 1, 1, 1), ("6", 3, 2, 1, 1), (SOMA, 3, 3, 1, 1),
    ("1", 4, 0, 1, 1), ("2", 4, 1, 1, 1), ("3", 4, 2, 1, 1), ("=", 4, 3, 2, 1),
    ("0", 5, 0, 1, 2), (".", 5, 2, 1, 1),
]


class Calculadora:
    def __init__(self, janela):
        import tkinter as tk
        from tkinter import font

        self.tk = tk
        self.janela = janela
        self.expressao = ""
        self.resultado_exibido = False

        familias = set(font.families())
        fonte = next((f for f in ("Segoe UI", "SF Pro Display", "Ubuntu", "Inter", "DejaVu Sans")
                      if f in familias), "TkDefaultFont")

        self.fonte = fonte

        janela.title("Calculadora")
        janela.config(bg=CORES["fundo"], padx=14, pady=14)
        janela.minsize(300, 460)

        # Visor: a conta anterior em cima, em cinza, e a expressão atual embaixo
        self.texto_conta = tk.StringVar()
        self.texto_visor = tk.StringVar(value="0")
        tk.Label(janela, textvariable=self.texto_conta, anchor="e", font=(fonte, 13),
                 bg=CORES["fundo"], fg=CORES["texto_secundario"]).grid(
            row=0, column=0, columnspan=4, sticky="ew", padx=6)
        self.visor = tk.Label(janela, textvariable=self.texto_visor, anchor="e", font=(fonte, 34),
                              bg=CORES["fundo"], fg=CORES["texto"])
        self.visor.grid(row=1, column=0, columnspan=4, sticky="ew", padx=6, pady=(0, 12))

        for texto, linha, coluna, altura, largura in BOTOES:
            if texto == "=":
                fundo, cor_texto = CORES["botao_igual"], CORES["fundo"]
            elif texto.isdigit() or texto == ".":
                fundo, cor_texto = CORES["botao"], CORES["texto"]
            else:
                fundo, cor_texto = CORES["botao_operador"], CORES["texto_operador"]

            # Os botões são Labels com clique, porque o tk.Button ignora a cor de fundo no macOS
            botao = tk.Label(janela, text=texto, font=(fonte, 18), bg=fundo, fg=cor_texto, cursor="hand2")
            botao.bind("<ButtonPress-1>", lambda e, b=botao: b.config(bg=CORES["botao_clicado"]))
            botao.bind("<ButtonRelease-1>", lambda e, b=botao, f=fundo, t=texto: self.soltar(e, b, f, t))
            botao.grid(row=linha + 2, column=coluna, rowspan=altura, columnspan=largura,
                       sticky="nsew", padx=4, pady=4)

        for coluna in range(4):
            janela.grid_columnconfigure(coluna, weight=1, uniform="coluna")
        for linha in range(2, 8):
            janela.grid_rowconfigure(linha, weight=1, uniform="linha")

        janela.bind("<Key>", self.tecla)

    # ---------- ações dos botões ----------

    def soltar(self, evento, botao, fundo, texto):
        """Volta a cor do botão e só conta o clique se o mouse foi solto em cima dele."""
        botao.config(bg=fundo)
        if 0 <= evento.x < botao.winfo_width() and 0 <= evento.y < botao.winfo_height():
            self.clicar(texto)

    def clicar(self, texto):
        if texto == "C":
            self.limpar()
        elif texto == "⌫":
            self.apagar()
        elif texto == "=":
            self.calcular()
        elif texto == "√":
            self.raiz_quadrada()
        elif texto == "xⁿ":
            self.digitar(POTENCIA)
        else:
            self.digitar(texto)

    def digitar(self, simbolo):
        if self.resultado_exibido:
            # Depois de um resultado: um número começa uma conta nova,
            # um operador continua a conta a partir do resultado.
            if simbolo.isdigit() or simbolo in (".", "(", RAIZ):
                self.expressao = ""
            self.resultado_exibido = False
            self.texto_conta.set("")

        ultimo = self.expressao[-1:] if self.expressao else ""

        if simbolo in OPERADORES:
            if not self.expressao:
                if simbolo != SUBTRACAO:
                    return  # só o sinal de menos pode começar uma conta
            elif ultimo in OPERADORES and not (simbolo == SUBTRACAO and ultimo != SUBTRACAO):
                self.expressao = self.expressao[:-1]  # troca um operador pelo outro
                if not self.expressao:
                    return
            elif ultimo in ("(", RAIZ) and simbolo != SUBTRACAO:
                return
        elif simbolo == ".":
            numero_atual = ""
            for caractere in reversed(self.expressao):
                if not (caractere.isdigit() or caractere == "."):
                    break
                numero_atual = caractere + numero_atual
            if "." in numero_atual:
                return  # o número já tem vírgula
            if not numero_atual:
                simbolo = "0."
        elif simbolo in ("(", RAIZ) and (ultimo.isdigit() or ultimo in (")", ".")):
            simbolo = MULTIPLICACAO + simbolo  # 2(3+4) vira 2×(3+4)
        elif simbolo.isdigit() and ultimo == ")":
            simbolo = MULTIPLICACAO + simbolo  # (3+4)2 vira (3+4)×2
        elif simbolo == ")":
            if self.expressao.count("(") <= self.expressao.count(")") or ultimo in OPERADORES + ("(",):
                return

        self.expressao += simbolo
        self.atualizar_visor()

    def raiz_quadrada(self):
        """
        Com um número ou resultado no visor, calcula a raiz dele na hora.
        Com o visor vazio ou depois de um operador, abre '√(' para usar no meio da conta.
        """
        ultimo = self.expressao[-1:] if self.expressao else ""
        if not self.expressao or (ultimo in OPERADORES + ("(", RAIZ) and not self.resultado_exibido):
            self.digitar(RAIZ)
            self.digitar("(")
            return
        conta = fechar_parenteses(self.expressao)
        self.mostrar_resultado(f"√({conta})", f"{RAIZ}({conta})")

    def calcular(self):
        if not self.expressao or self.resultado_exibido:
            return
        conta = fechar_parenteses(self.expressao)
        self.mostrar_resultado(conta, conta)

    def mostrar_resultado(self, conta_exibida, conta):
        try:
            resultado = formatar_numero(calcular_expressao(conta))
            self.texto_conta.set(f"{conta_exibida} =")
            self.expressao = resultado.replace("-", SUBTRACAO)
        except ErroDeCalculo:
            self.texto_conta.set(conta_exibida)
            self.expressao = ""
            self.texto_visor.set("Erro")
            self.resultado_exibido = True
            return
        self.resultado_exibido = True
        self.atualizar_visor()

    def limpar(self):
        self.expressao = ""
        self.resultado_exibido = False
        self.texto_conta.set("")
        self.atualizar_visor()

    def apagar(self):
        if self.resultado_exibido:
            self.limpar()
            return
        self.expressao = self.expressao[:-1]
        self.atualizar_visor()

    def atualizar_visor(self):
        texto = self.expressao or "0"
        tamanho = 34 if len(texto) <= 12 else 26 if len(texto) <= 17 else 20
        self.visor.config(font=(self.fonte, tamanho))
        self.texto_visor.set(texto if len(texto) <= 24 else "…" + texto[-23:])

    # ---------- teclado ----------

    def tecla(self, evento):
        if evento.keysym in ("Return", "KP_Enter") or evento.char == "=":
            self.calcular()
        elif evento.keysym == "BackSpace":
            self.apagar()
        elif evento.keysym in ("Escape", "Delete"):
            self.limpar()
        elif evento.char:
            caractere = EQUIVALENTES.get(evento.char, evento.char)
            if caractere.isdigit() or caractere in OPERADORES + (".", "(", ")"):
                self.digitar(caractere)
            elif caractere == "r":
                self.raiz_quadrada()


def main():
    import tkinter as tk

    janela = tk.Tk()
    Calculadora(janela)
    janela.mainloop()


if __name__ == "__main__":
    main()
