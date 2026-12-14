"""
Testes da lógica da calculadora (não abrem a janela).

Para rodar:  python -m unittest
"""

import unittest

from calculadora import ErroDeCalculo, calcular_expressao, formatar_numero


def calcular(expressao):
    return formatar_numero(calcular_expressao(expressao))


class TestOperacoesBasicas(unittest.TestCase):
    def test_quatro_operacoes(self):
        self.assertEqual(calcular("2+3"), "5")
        self.assertEqual(calcular("10−4"), "6")
        self.assertEqual(calcular("6×7"), "42")
        self.assertEqual(calcular("9÷2"), "4.5")

    def test_teclas_do_teclado(self):
        self.assertEqual(calcular("6*7"), "42")
        self.assertEqual(calcular("9/3"), "3")
        self.assertEqual(calcular("10-4"), "6")
        self.assertEqual(calcular("1,5+1"), "2.5")

    def test_decimais(self):
        self.assertEqual(calcular("0.1+0.2"), "0.3")
        self.assertEqual(calcular("1.5×4"), "6")
        self.assertEqual(calcular(".5+.5"), "1")


class TestOrdemDasOperacoes(unittest.TestCase):
    def test_multiplicacao_antes_da_soma(self):
        self.assertEqual(calcular("2+3×4"), "14")
        self.assertEqual(calcular("10−6÷2"), "7")

    def test_parenteses(self):
        self.assertEqual(calcular("(2+3)×4"), "20")
        self.assertEqual(calcular("2×(3+(4−1))"), "12")

    def test_parenteses_abertos_sao_fechados_no_fim(self):
        self.assertEqual(calcular("2×(3+4"), "14")

    def test_potencia(self):
        self.assertEqual(calcular("2^10"), "1024")
        self.assertEqual(calcular("2^3^2"), "512")      # 2^(3^2)
        self.assertEqual(calcular("−2^2"), "-4")        # −(2^2)
        self.assertEqual(calcular("2^−1"), "0.5")
        self.assertEqual(calcular("3×2^2"), "12")

    def test_numeros_negativos(self):
        self.assertEqual(calcular("−5+3"), "-2")
        self.assertEqual(calcular("4×−2"), "-8")
        self.assertEqual(calcular("−(2+3)"), "-5")


class TestRaizQuadrada(unittest.TestCase):
    def test_raiz(self):
        self.assertEqual(calcular("√(16)"), "4")
        self.assertEqual(calcular("√(9+16)"), "5")
        self.assertEqual(calcular("2"), "2")
        self.assertEqual(calcular("√(2)"), "1.41421356237")

    def test_raiz_no_meio_da_conta(self):
        self.assertEqual(calcular("10+√(36)"), "16")
        self.assertEqual(calcular("2×√(49)"), "14")
        self.assertEqual(calcular("√(16"), "4")

    def test_raiz_de_negativo_da_erro(self):
        with self.assertRaises(ErroDeCalculo):
            calcular("√(−4)")


class TestErros(unittest.TestCase):
    def test_contas_invalidas(self):
        for expressao in ["", "2+", "×3", "2..3", "(", "()", "2+×3", "abc", "3)"]:
            with self.subTest(expressao=expressao):
                with self.assertRaises(ErroDeCalculo):
                    calcular(expressao)

    def test_divisao_por_zero(self):
        with self.assertRaises(ErroDeCalculo):
            calcular("5÷0")
        with self.assertRaises(ErroDeCalculo):
            calcular("5÷(2−2)")

    def test_numeros_grandes_demais(self):
        with self.assertRaises(ErroDeCalculo):
            calcular("10^400")
        with self.assertRaises(ErroDeCalculo):
            calcular("9^9^9")

    def test_codigo_nao_e_executado(self):
        # A versão antiga usava eval(), que executava qualquer código digitado.
        with self.assertRaises(ErroDeCalculo):
            calcular("__import__('os')")


class TestFormatacao(unittest.TestCase):
    def test_formatar(self):
        self.assertEqual(formatar_numero(5.0), "5")
        self.assertEqual(formatar_numero(-0.25), "-0.25")
        self.assertEqual(formatar_numero(1 / 3), "0.333333333333")
        self.assertEqual(formatar_numero(123456789.5), "123456789.5")
        self.assertEqual(formatar_numero(2.0 ** 60), "1.1529215046e18")
        self.assertEqual(formatar_numero(1e20), "1e20")
        self.assertEqual(formatar_numero(2.5e-12), "2.5e-12")
        self.assertEqual(formatar_numero(0.0), "0")


class TestDigitacao(unittest.TestCase):
    """Regras do visor: testadas com uma janela escondida, quando o Tkinter está disponível."""

    @classmethod
    def setUpClass(cls):
        try:
            import tkinter as tk
            cls.janela = tk.Tk()
            cls.janela.withdraw()
        except Exception:
            raise unittest.SkipTest("Tkinter sem tela disponível")
        from calculadora import Calculadora
        cls.Calculadora = Calculadora

    @classmethod
    def tearDownClass(cls):
        cls.janela.destroy()

    def setUp(self):
        for filho in self.janela.winfo_children():
            filho.destroy()
        self.calc = self.Calculadora(self.janela)

    def apertar(self, *botoes):
        for botao in botoes:
            self.calc.clicar(botao)
        return self.calc.texto_visor.get()

    def test_conta_simples(self):
        self.assertEqual(self.apertar("1", "2", "+", "3", "="), "15")
        self.assertEqual(self.calc.texto_conta.get(), "12+3 =")

    def test_operador_trocado(self):
        self.assertEqual(self.apertar("5", "+", "×"), "5×")

    def test_uma_virgula_por_numero(self):
        self.assertEqual(self.apertar("1", ".", "5", "."), "1.5")
        self.assertEqual(self.apertar("+", "."), "1.5+0.")

    def test_numero_depois_do_resultado_comeca_conta_nova(self):
        self.apertar("2", "+", "2", "=")
        self.assertEqual(self.apertar("7"), "7")

    def test_operador_depois_do_resultado_continua_a_conta(self):
        self.apertar("2", "+", "2", "=")
        self.assertEqual(self.apertar("×", "3", "="), "12")

    def test_raiz_do_numero_no_visor(self):
        self.assertEqual(self.apertar("8", "1", "√"), "9")

    def test_raiz_do_resultado(self):
        self.assertEqual(self.apertar("9", "+", "7", "=", "√"), "4")

    def test_raiz_no_meio_da_conta(self):
        self.assertEqual(self.apertar("2", "+", "√"), "2+√(")
        self.assertEqual(self.apertar("9", "="), "5")

    def test_multiplicacao_implicita(self):
        self.assertEqual(self.apertar("2", "("), "2×(")

    def test_potencia(self):
        self.assertEqual(self.apertar("2", "xⁿ", "8", "="), "256")

    def test_erro_e_recomeco(self):
        self.assertEqual(self.apertar("5", "÷", "0", "="), "Erro")
        self.assertEqual(self.apertar("3"), "3")

    def test_apagar_e_limpar(self):
        self.assertEqual(self.apertar("1", "2", "3", "⌫"), "12")
        self.assertEqual(self.apertar("C"), "0")


if __name__ == "__main__":
    unittest.main()
