"""
╔══════════════════════════════════════════════╗
║         Detector de Golpes v1.0              ║
║   Análise de mensagens suspeitas (BR)        ║
║          Desenvolvido por: victor Borges              ║
╚══════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import re
import datetime

# ══════════════════════════════════════════
#     BASE DE PADRÕES DE GOLPE (PT-BR)
# ══════════════════════════════════════════
PADROES = {
    "Urgência Falsa": (
        "ALTO", "#FF8800",
        "Golpistas criam pressão de tempo para você não pensar com calma.",
        [
            r"conta.{0,15}(foi|será|sera)?\s*(bloquead|suspens|cancel)",
            r"pix.{0,15}(bloquead|cancel|suspens)",
            r"(24|48|12)\s*h(oras)?\s*para\s*(regulariz|resolv|confirm)",
            r"\(\u00faltimo\s*aviso\)|ultimo\s*aviso",
            r"a\u00e7\u00e3o\s*imediata|a[cç][aã]o\s*urgente",
            r"sua\s*(conta|cart[aã]o|chave)\s*ser[aá]\s*encerrad",
        ]
    ),
    "Falso Prêmio / Sorteio": (
        "ALTO", "#FF8800",
        "Promessas de prêmios fáceis são clássicas em golpes de phishing.",
        [
            r"voc[eê]\s*(foi\s*)?sorteado",
            r"voc[eê]\s*ganhou",
            r"parab[eé]ns.{0,20}(ganhou|sorteio|pr[eê]mio)",
            r"resgat(e|ar)\s*(seu|o)\s*pr[eê]mio",
            r"clique\s*(aqui)?\s*para\s*(resgatar|receber|liberar)",
            r"voc[eê]\s*foi\s*selecionado",
        ]
    ),
    "Golpe Bancário/Financeiro": (
        "CRÍTICO", "#FF4444",
        "Bancos nunca pedem senha, token ou código por mensagem.",
        [
            r"(informe|envie|confirme).{0,20}(senha|token|c[oó]digo)",
            r"central\s*de\s*seguran[cç]a.{0,20}(banco|caixa|ita[uú]|bradesco|nubank|santander)",
            r"atualiz(e|ar)\s*(seus\s*)?dados\s*banc[aá]rios",
            r"seu\s*cart[aã]o\s*foi\s*(bloquead|clonad)",
            r"bradesc[o0]|ita[uú]\d|caixa-?gov|nubank-?seguro|santander-?oficial",
        ]
    ),
    "Golpe de Entrega/Encomenda": (
        "MÉDIO", "#FFCC00",
        "Golpe comum fingindo ser Correios ou transportadoras.",
        [
            r"encomenda.{0,15}(retid|pendente|aguardando)",
            r"taxa\s*de\s*(libera[cç][aã]o|reten[cç][aã]o|al[fí]andeg)",
            r"correios.{0,20}(pendente|retid|taxa)",
            r"objeto.{0,15}(retido|aguardando\s*pagamento)",
        ]
    ),
    "Link Suspeito": (
        "ALTO", "#FF8800",
        "Links com domínios estranhos ou imitando marcas são sinal claro de phishing.",
        [
            r"https?:\/\/[^\s]*\d{1,3}-\d{1,3}-\d{1,3}",
            r"https?:\/\/(bit\.ly|tinyurl|t\.co|is\.gd)\/\S+",
            r"\.(tk|xyz|top|click|info|ru|cn)\b",
            r"(bradesc[o0]|ita[uú]|caixa|nubank|santander|gov)[.\-](?!com\.br)\w+",
        ]
    ),
    "Pressão Psicológica": (
        "MÉDIO", "#FFCC00",
        "Frases que tentam te assustar ou criar pânico para agir sem pensar.",
        [
            r"n[aã]o\s*ignore\s*esta\s*mensagem",
            r"voc[eê]\s*(ser[aá]\s*)?process(ado|ad[oa])",
            r"d[ií]vida\s*ser[aá]\s*negativada",
            r"seu\s*nome\s*(ir[aá]|sera|ser[aá])\s*(para\s*o\s*)?spc|serasa",
        ]
    ),
}

EXPLICACOES_GERAIS = """
💡 DICA GERAL: Bancos, Correios e órgãos do governo NUNCA pedem senha,
token ou código de verificação por WhatsApp, SMS ou e-mail.

Na dúvida:
1. Não clique em nenhum link da mensagem
2. Ligue direto para o número oficial da empresa/banco
3. Acesse o site digitando o endereço você mesmo
4. Desconfie de qualquer urgência extrema
"""


# ══════════════════════════════════════════
#           FUNÇÕES DE ANÁLISE
# ══════════════════════════════════════════

def analisar_mensagem(texto):
    """Retorna lista de alertas encontrados na mensagem."""
    resultado = []
    txt = texto.lower()
    for categoria, (nivel, cor, explicacao, padroes) in PADROES.items():
        matches = []
        for p in padroes:
            for m in re.finditer(p, txt, re.IGNORECASE):
                matches.append(m.group())
        if matches:
            resultado.append({
                "categoria": categoria,
                "nivel": nivel,
                "cor": cor,
                "explicacao": explicacao,
                "matches": list(dict.fromkeys(matches))[:4],
            })
    return resultado


def calcular_score(alertas):
    pesos = {"CRÍTICO": 40, "ALTO": 25, "MÉDIO": 15}
    return min(sum(pesos.get(a["nivel"], 0) for a in alertas), 100)


def classificar_score(score):
    if score == 0:
        return "✅ SEM SINAIS DE GOLPE", "#44FF88"
    elif score < 30:
        return "🟡 ATENÇÃO LEVE", "#FFCC00"
    elif score < 60:
        return "🟠 SUSPEITO", "#FF8800"
    else:
        return "🔴 ALTA CHANCE DE GOLPE", "#FF4444"


# ══════════════════════════════════════════
#           INTERFACE GRÁFICA
# ══════════════════════════════════════════

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("🛡️ Detector de Golpes v1.0")
        self.root.geometry("900x720")
        self.root.configure(bg="#0D0D1A")
        self.historico = []
        self._ui()

    def _ui(self):
        # Header
        h = tk.Frame(self.root, bg="#0D0D1A")
        h.pack(fill="x", padx=20, pady=(16, 0))
        tk.Label(h, text="🛡️ Detector de Golpes",
                 font=("Consolas", 20, "bold"), fg="#00FFD4", bg="#0D0D1A").pack(side="left")
        tk.Label(h, text="  WhatsApp · SMS · E-mail",
                 font=("Consolas", 9), fg="#445566", bg="#0D0D1A").pack(side="left", pady=6)
        self.lbl_hora = tk.Label(h, text="", font=("Consolas", 9), fg="#334455", bg="#0D0D1A")
        self.lbl_hora.pack(side="right")
        self._tick()

        ttk.Separator(self.root).pack(fill="x", padx=20, pady=6)

        st = ttk.Style()
        st.theme_use("clam")
        st.configure("TNotebook", background="#0D0D1A", borderwidth=0)
        st.configure("TNotebook.Tab", background="#12122A", foreground="#00FFD4",
                     font=("Consolas", 10, "bold"), padding=[12, 5])
        st.map("TNotebook.Tab",
               background=[("selected", "#00FFD4")],
               foreground=[("selected", "#0D0D1A")])

        nb = ttk.Notebook(self.root)
        nb.pack(fill="both", expand=True, padx=20, pady=4)

        self._aba_analisar(nb)
        self._aba_historico(nb)
        self._aba_sobre(nb)

    # ── Aba Analisador ────────────────────
    def _aba_analisar(self, nb):
        f = tk.Frame(nb, bg="#0D0D1A")
        nb.add(f, text="🔍  Analisar Mensagem")

        tk.Label(f, text="Cole aqui a mensagem que você recebeu:",
                 font=("Consolas", 11, "bold"), fg="#00FFD4", bg="#0D0D1A"
                 ).pack(anchor="w", padx=14, pady=(12, 3))

        self.inp = scrolledtext.ScrolledText(f, height=7, font=("Consolas", 11),
                                              bg="#12122A", fg="#E0E0FF",
                                              insertbackground="#00FFD4",
                                              relief="flat", bd=2, wrap="word")
        self.inp.pack(fill="x", padx=14)

        bf = tk.Frame(f, bg="#0D0D1A")
        bf.pack(fill="x", padx=14, pady=8)
        self._btn(bf, "🔍 VERIFICAR",  self._analisar, "#00FFD4", "#0D0D1A").pack(side="left", padx=(0, 6))
        self._btn(bf, "🧹 Limpar",     self._limpar,   "#1A1A2E", "#AAAACC").pack(side="left", padx=(0, 6))
        self._btn(bf, "📋 Ver exemplo", self._exemplo,  "#0A1A0A", "#44FF88").pack(side="left")

        ttk.Separator(f).pack(fill="x", padx=14, pady=6)

        # Resultado — score grande
        sf = tk.Frame(f, bg="#0D0D1A")
        sf.pack(fill="x", padx=14, pady=(4, 8))
        self.lbl_veredito = tk.Label(sf, text="Cole uma mensagem e clique em VERIFICAR",
                                      font=("Consolas", 14, "bold"),
                                      fg="#AAAACC", bg="#0D0D1A")
        self.lbl_veredito.pack(anchor="w")

        self.bar = tk.Canvas(sf, height=22, bg="#12122A", relief="flat",
                              bd=0, highlightthickness=0)
        self.bar.pack(fill="x", pady=(6, 0))

        # Detalhes
        tk.Label(f, text="📋 O que foi encontrado:", font=("Consolas", 10, "bold"),
                 fg="#00FFD4", bg="#0D0D1A").pack(anchor="w", padx=14, pady=(8, 2))

        self.out = scrolledtext.ScrolledText(f, height=11, font=("Consolas", 10),
                                              bg="#0A0A12", fg="#E0E0FF",
                                              relief="flat", bd=2, state="disabled", wrap="word")
        self.out.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # ── Aba Histórico ────────────────────
    def _aba_historico(self, nb):
        f = tk.Frame(nb, bg="#0D0D1A")
        nb.add(f, text="📜  Histórico")
        tk.Label(f, text="Mensagens verificadas nesta sessão:",
                 font=("Consolas", 11, "bold"), fg="#00FFD4", bg="#0D0D1A"
                 ).pack(anchor="w", padx=14, pady=(12, 3))
        self.out_hist = scrolledtext.ScrolledText(f, font=("Consolas", 10),
                                                   bg="#0A0A12", fg="#AAAACC",
                                                   relief="flat", bd=2, state="disabled")
        self.out_hist.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # ── Aba Sobre ────────────────────────
    def _aba_sobre(self, nb):
        f = tk.Frame(nb, bg="#0D0D1A")
        nb.add(f, text="ℹ️  Sobre")
        txt = scrolledtext.ScrolledText(f, font=("Consolas", 10),
                                         bg="#0A0A12", fg="#AAAACC",
                                         relief="flat", bd=2)
        txt.pack(fill="both", expand=True, padx=14, pady=14)
        txt.insert("end", f"""
╔══════════════════════════════════════════════════╗
║           🛡️ Detector de Golpes v1.0             ║
╚══════════════════════════════════════════════════╝

📌 O QUE FAZ
   Analisa mensagens de WhatsApp, SMS ou e-mail e detecta
   padrões comuns de golpes que circulam no Brasil.

🔍 CATEGORIAS DETECTADAS
   🔴 Golpe Bancário/Financeiro — pedido de senha/token
   🟠 Urgência Falsa — "conta bloqueada", "pix cancelado"
   🟠 Falso Prêmio/Sorteio — "você ganhou"
   🟠 Link Suspeito — domínios falsos, encurtadores
   🟡 Golpe de Entrega — "encomenda retida"
   🟡 Pressão Psicológica — ameaças, medo

{EXPLICACOES_GERAIS}

⚠️  LIMITAÇÕES
   Esta ferramenta usa reconhecimento de padrões (regex).
   Ela ajuda a identificar sinais comuns, mas não garante
   100% de precisão. Sempre use o bom senso e confirme por
   canais oficiais.

👤 Desenvolvido por: Você
🐍 Python 3 + Tkinter
""")
        txt.configure(state="disabled")

    # ── Helpers ──────────────────────────
    def _btn(self, parent, txt, cmd, bg, fg):
        return tk.Button(parent, text=txt, command=cmd,
                         font=("Consolas", 10, "bold"),
                         bg=bg, fg=fg, activebackground=fg, activeforeground=bg,
                         relief="flat", padx=12, pady=6, cursor="hand2")

    def _escrever(self, w, txt):
        w.configure(state="normal")
        w.delete("1.0", "end")
        w.insert("end", txt)
        w.configure(state="disabled")

    def _tick(self):
        self.lbl_hora.config(text=datetime.datetime.now().strftime("%d/%m/%Y  %H:%M:%S"))
        self.root.after(1000, self._tick)

    # ── Ações ────────────────────────────
    def _analisar(self):
        texto = self.inp.get("1.0", "end").strip()
        if not texto:
            messagebox.showwarning("Aviso", "Cole uma mensagem para verificar.")
            return

        alertas = analisar_mensagem(texto)
        score = calcular_score(alertas)
        veredito, cor = classificar_score(score)

        self.lbl_veredito.config(text=f"{veredito}   ({score}/100)", fg=cor)

        self.bar.update()
        w = self.bar.winfo_width()
        self.bar.delete("all")
        self.bar.create_rectangle(0, 0, w, 22, fill="#1A1A2E", outline="")
        self.bar.create_rectangle(0, 0, int(w * score / 100), 22, fill=cor, outline="")

        if alertas:
            out = ""
            for a in alertas:
                out += f"[{a['nivel']}] {a['categoria']}\n"
                out += f"   💡 {a['explicacao']}\n"
                for m in a["matches"]:
                    out += f"   → trecho encontrado: \"{m}\"\n"
                out += "\n"
            out += "─" * 50 + "\n" + EXPLICACOES_GERAIS
        else:
            out = "✅ Nenhum padrão de golpe conhecido foi encontrado.\n\n"
            out += "Isso não garante 100% que a mensagem é segura — sempre\n"
            out += "desconfie de links e pedidos de dados pessoais.\n\n"
            out += EXPLICACOES_GERAIS

        self._escrever(self.out, out)

        ts = datetime.datetime.now().strftime("%H:%M:%S")
        self.historico.append(
            f"[{ts}] {veredito} ({score}/100) | Alertas: {len(alertas)}\n"
            f"  ↳ {texto[:70]}{'...' if len(texto) > 70 else ''}\n\n"
        )
        self._escrever(self.out_hist, "".join(self.historico))

    def _limpar(self):
        self.inp.delete("1.0", "end")
        self._escrever(self.out, "")
        self.lbl_veredito.config(text="Cole uma mensagem e clique em VERIFICAR", fg="#AAAACC")
        self.bar.delete("all")

    def _exemplo(self):
        self.inp.delete("1.0", "end")
        self.inp.insert("end",
            "🚨 ÚLTIMO AVISO: Sua conta no Banco foi BLOQUEADA por segurança. "
            "Para evitar o encerramento definitivo, confirme seus dados e senha "
            "agora em: http://bradesc0-seguranca.tk/confirmar "
            "Você tem 24h para regularizar ou seu nome será negativado no Serasa."
        )


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
