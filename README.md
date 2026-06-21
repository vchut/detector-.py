# 🛡️ Detector de Golpes

![Capa do projeto](capa.svg)

Analisa mensagens de WhatsApp, SMS e e-mail e revela os sinais clássicos
de golpe antes que seja tarde demais.

## 🚀 Como usar

Precisa apenas de Python 3 instalado (o tkinter já vem incluso):

```bash
python3 detector_golpes.py
```

1. Cole a mensagem suspeita na caixa de texto
2. Clique em **🔍 VERIFICAR**
3. Veja o score de risco e os motivos do alerta

Clique em **📋 Ver exemplo** para testar com uma mensagem de golpe real.

## 🔍 O que ele detecta

| Categoria | Nível |
|---|---|
| Golpe Bancário/Financeiro | 🔴 Crítico |
| Urgência Falsa ("conta bloqueada") | 🟠 Alto |
| Falso Prêmio/Sorteio | 🟠 Alto |
| Link Suspeito | 🟠 Alto |
| Golpe de Entrega | 🟡 Médio |
| Pressão Psicológica | 🟡 Médio |

## ⚙️ Stack

- Python 3
- Tkinter (interface gráfica)
- Regex (detecção de padrões)
- **Zero dependências externas**

## ⚠️ Limitações

Esta ferramenta usa reconhecimento de padrões (regex), não inteligência
artificial. Ela ajuda a identificar sinais comuns de golpe, mas não
garante 100% de precisão. Sempre use o bom senso e confirme por canais
oficiais antes de fornecer qualquer dado pessoal.

## 💡 Dica geral

Bancos, Correios e órgãos do governo **nunca** pedem senha, token ou
código de verificação por WhatsApp, SMS ou e-mail. Na dúvida:

1. Não clique em nenhum link da mensagem
2. Ligue direto para o número oficial da empresa/banco
3. Acesse o site digitando o endereço você mesmo
4. Desconfie de qualquer urgência extrema

---

Feito 100% em Python por victor Borges 🐍
# detector-.py
