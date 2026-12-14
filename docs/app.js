// Versão web da calculadora.
// A lógica é a mesma do calculadora.py: a expressão é calculada respeitando
// a ordem das operações, sem usar eval().

"use strict";

const SOMA = "+", SUBTRACAO = "−", MULTIPLICACAO = "×", DIVISAO = "÷";
const POTENCIA = "^", RAIZ = "√";
const OPERADORES = [SOMA, SUBTRACAO, MULTIPLICACAO, DIVISAO, POTENCIA];

// Teclas do teclado que viram símbolos do visor
const EQUIVALENTES = { "*": MULTIPLICACAO, "/": DIVISAO, "-": SUBTRACAO, "x": MULTIPLICACAO, ",": "." };

class ErroDeCalculo extends Error {}

// ---------------------------------------------------------------------
// 1. Lógica de cálculo
// ---------------------------------------------------------------------

function separarEmPartes(expressao) {
  expressao = expressao.replace(/,/g, ".");
  const partes = [];
  let i = 0;
  while (i < expressao.length) {
    let c = expressao[i];
    if (c === " ") {
      i++;
    } else if (/[0-9.]/.test(c)) {
      const inicio = i;
      while (i < expressao.length && /[0-9.]/.test(expressao[i])) i++;
      const texto = expressao.slice(inicio, i);
      if ((texto.match(/\./g) || []).length > 1 || texto === ".") {
        throw new ErroDeCalculo("Número inválido");
      }
      partes.push(parseFloat(texto));
    } else {
      c = EQUIVALENTES[c] || c;
      if (![...OPERADORES, RAIZ, "(", ")"].includes(c)) {
        throw new ErroDeCalculo("Símbolo desconhecido");
      }
      partes.push(c);
      i++;
    }
  }
  return partes;
}

// Ordem das operações: parênteses e raiz, potência (da direita para a esquerda),
// sinal negativo (−2^2 = −4), multiplicação e divisão, soma e subtração.
function avaliar(partes) {
  let posicao = 0;
  const proxima = () => partes[posicao];
  const consumir = () => partes[posicao++];

  function somaESubtracao() {
    let resultado = multiplicacaoEDivisao();
    while (proxima() === SOMA || proxima() === SUBTRACAO) {
      if (consumir() === SOMA) resultado += multiplicacaoEDivisao();
      else resultado -= multiplicacaoEDivisao();
    }
    return resultado;
  }

  function multiplicacaoEDivisao() {
    let resultado = sinal();
    while (proxima() === MULTIPLICACAO || proxima() === DIVISAO) {
      if (consumir() === MULTIPLICACAO) {
        resultado *= sinal();
      } else {
        const divisor = sinal();
        if (divisor === 0) throw new ErroDeCalculo("Divisão por zero");
        resultado /= divisor;
      }
    }
    return resultado;
  }

  function sinal() {
    if (proxima() === SUBTRACAO) { consumir(); return -sinal(); }
    if (proxima() === SOMA) { consumir(); return sinal(); }
    return potencia();
  }

  function potencia() {
    const base = valor();
    if (proxima() === POTENCIA) {
      consumir();
      const resultado = Math.pow(base, sinal());
      if (Number.isNaN(resultado)) throw new ErroDeCalculo("Potência sem resultado real");
      return resultado;
    }
    return base;
  }

  function valor() {
    const parte = consumir();
    if (typeof parte === "number") return parte;
    if (parte === "(") {
      const resultado = somaESubtracao();
      if (consumir() !== ")") throw new ErroDeCalculo("Parêntese não fechado");
      return resultado;
    }
    if (parte === RAIZ) {
      const radicando = valor();
      if (radicando < 0) throw new ErroDeCalculo("Raiz de número negativo");
      return Math.sqrt(radicando);
    }
    throw new ErroDeCalculo("Expressão incompleta");
  }

  if (partes.length === 0) throw new ErroDeCalculo("Expressão vazia");
  const resultado = somaESubtracao();
  if (posicao < partes.length) throw new ErroDeCalculo("Sobrou algo na expressão");
  return resultado;
}

function fecharParenteses(expressao) {
  const abertos = (expressao.match(/\(/g) || []).length - (expressao.match(/\)/g) || []).length;
  return expressao + ")".repeat(Math.max(abertos, 0));
}

function calcularExpressao(expressao) {
  const resultado = avaliar(separarEmPartes(fecharParenteses(expressao)));
  if (!Number.isFinite(resultado)) throw new ErroDeCalculo("Resultado fora do limite");
  return resultado;
}

function formatarNumero(numero) {
  if (numero === 0) return "0";
  if (Math.abs(numero) >= 1e15 || Math.abs(numero) < 1e-9) {
    const [mantissa, expoente] = numero.toExponential(10).split("e");
    return mantissa.replace(/\.?0+$/, "") + "e" + parseInt(expoente, 10);
  }
  const texto = Math.abs(numero) >= 1
    ? String(Number(numero.toPrecision(12)))
    : numero.toFixed(12).replace(/\.?0+$/, "");
  return texto;
}

// ---------------------------------------------------------------------
// 2. Interface
// ---------------------------------------------------------------------

const visor = document.getElementById("visor");
const conta = document.getElementById("conta");

let expressao = "";
let resultadoExibido = false;

const ultimoCaractere = () => expressao.slice(-1);

function digitar(simbolo) {
  if (resultadoExibido) {
    // Depois de um resultado: um número começa uma conta nova,
    // um operador continua a conta a partir do resultado.
    if (/[0-9.(]/.test(simbolo) || simbolo === RAIZ) expressao = "";
    resultadoExibido = false;
    conta.textContent = "";
  }

  const ultimo = ultimoCaractere();

  if (OPERADORES.includes(simbolo)) {
    if (!expressao) {
      if (simbolo !== SUBTRACAO) return; // só o sinal de menos pode começar uma conta
    } else if (OPERADORES.includes(ultimo) && !(simbolo === SUBTRACAO && ultimo !== SUBTRACAO)) {
      expressao = expressao.slice(0, -1); // troca um operador pelo outro
      if (!expressao) return;
    } else if ((ultimo === "(" || ultimo === RAIZ) && simbolo !== SUBTRACAO) {
      return;
    }
  } else if (simbolo === ".") {
    const numeroAtual = (expressao.match(/[0-9.]*$/) || [""])[0];
    if (numeroAtual.includes(".")) return; // o número já tem vírgula
    if (!numeroAtual) simbolo = "0.";
  } else if ((simbolo === "(" || simbolo === RAIZ) && /[0-9.)]/.test(ultimo)) {
    simbolo = MULTIPLICACAO + simbolo; // 2(3+4) vira 2×(3+4)
  } else if (/[0-9]/.test(simbolo) && ultimo === ")") {
    simbolo = MULTIPLICACAO + simbolo; // (3+4)2 vira (3+4)×2
  } else if (simbolo === ")") {
    const abertos = (expressao.match(/\(/g) || []).length - (expressao.match(/\)/g) || []).length;
    if (abertos <= 0 || OPERADORES.includes(ultimo) || ultimo === "(") return;
  }

  expressao += simbolo;
  atualizarVisor();
}

function raizQuadrada() {
  // Com um número ou resultado no visor, calcula a raiz dele na hora.
  // Com o visor vazio ou depois de um operador, abre "√(" para usar no meio da conta.
  const ultimo = ultimoCaractere();
  if (!expressao || ([...OPERADORES, "(", RAIZ].includes(ultimo) && !resultadoExibido)) {
    digitar(RAIZ);
    digitar("(");
    return;
  }
  const atual = fecharParenteses(expressao);
  mostrarResultado(`√(${atual})`, `${RAIZ}(${atual})`);
}

function calcular() {
  if (!expressao || resultadoExibido) return;
  const atual = fecharParenteses(expressao);
  mostrarResultado(atual, atual);
}

function mostrarResultado(contaExibida, contaParaCalcular) {
  try {
    const resultado = formatarNumero(calcularExpressao(contaParaCalcular));
    conta.textContent = `${contaExibida} =`;
    expressao = resultado.replace("-", SUBTRACAO);
    resultadoExibido = true;
    atualizarVisor();
  } catch (erro) {
    if (!(erro instanceof ErroDeCalculo)) throw erro;
    conta.textContent = contaExibida;
    expressao = "";
    resultadoExibido = true;
    mostrarNoVisor("Erro");
  }
}

function limpar() {
  expressao = "";
  resultadoExibido = false;
  conta.textContent = "";
  atualizarVisor();
}

function apagar() {
  if (resultadoExibido) return limpar();
  expressao = expressao.slice(0, -1);
  atualizarVisor();
}

function atualizarVisor() {
  mostrarNoVisor(expressao || "0");
}

function mostrarNoVisor(texto) {
  visor.textContent = texto;
  visor.classList.toggle("medio", texto.length > 11 && texto.length <= 15);
  visor.classList.toggle("pequeno", texto.length > 15);
}

function clicar(tecla) {
  if (tecla === "C") limpar();
  else if (tecla === "⌫") apagar();
  else if (tecla === "=") calcular();
  else if (tecla === RAIZ) raizQuadrada();
  else digitar(tecla);
}

// Botões da tela
document.querySelectorAll("[data-tecla]").forEach((botao) => {
  botao.addEventListener("click", () => {
    clicar(botao.dataset.tecla);
    botao.blur();
  });
});

// Teclado
function piscar(tecla) {
  const botao = document.querySelector(`[data-tecla="${tecla}"]`);
  if (!botao) return;
  botao.classList.add("apertado");
  setTimeout(() => botao.classList.remove("apertado"), 110);
}

document.addEventListener("keydown", (evento) => {
  if (evento.ctrlKey || evento.metaKey || evento.altKey) return;

  let tecla = null;
  if (evento.key === "Enter" || evento.key === "=") tecla = "=";
  else if (evento.key === "Backspace") tecla = "⌫";
  else if (evento.key === "Escape" || evento.key === "Delete") tecla = "C";
  else if (evento.key.toLowerCase() === "r") tecla = RAIZ;
  else {
    const simbolo = EQUIVALENTES[evento.key] || evento.key;
    if (/^[0-9.()]$/.test(simbolo) || OPERADORES.includes(simbolo)) tecla = simbolo;
  }

  if (tecla) {
    evento.preventDefault();
    clicar(tecla);
    piscar(tecla);
  }
});

// Deixa as funções acessíveis pelo console do navegador, para testar
window.calculadora = { calcularExpressao, formatarNumero, clicar };
