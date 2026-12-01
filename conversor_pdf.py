# Python | conversor_pdf.py | Python 3.9+ com PyMuPDF e Tkinter | Windows, macOS e Linux
"""Converta PDFs em imagens pela janela ou execute com --help para usar o terminal."""

import argparse
import math
import multiprocessing
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from queue import Empty, Queue
from threading import Thread


def dpi_automatico(pagina):
    # A transformação mapeia a imagem unitária para a página, medida em pontos.
    dpi = 600
    for imagem in pagina.get_image_info():
        a, b, c, d, _, _ = imagem["transform"]
        for pixels, pontos in ((imagem["width"], math.hypot(a, b)),
                               (imagem["height"], math.hypot(c, d))):
            if pontos > 0:
                dpi = max(dpi, math.ceil(72 * pixels / pontos))
    return dpi


def pasta_exclusiva(destino, nome):
    # O Windows elimina espaços e pontos no fim do nome ao criar uma pasta.
    nome = nome.rstrip(" .") or "PDF"
    indice = 1
    while True:
        pasta = destino / (nome if indice == 1 else f"{nome} ({indice})")
        try:
            pasta.mkdir()
            return pasta
        except FileExistsError:
            indice += 1


def converter_pdf(arquivo, destino, formato, dpi):
    import pymupdf

    with pymupdf.open(arquivo) as documento:
        if not documento.is_pdf:
            raise ValueError("O arquivo não é um PDF.")
        if documento.needs_pass:
            raise ValueError("O PDF exige senha para abrir.")
        if not len(documento):
            raise ValueError("O PDF não tem páginas.")

        pasta = pasta_exclusiva(destino, arquivo.stem)
        try:
            digitos = max(3, len(str(len(documento))))
            for numero, pagina in enumerate(documento, 1):
                resolucao = dpi or dpi_automatico(pagina)
                escala = resolucao / 72
                largura = math.ceil(pagina.rect.width * escala)
                altura = math.ceil(pagina.rect.height * escala)
                if largura * altura > 100_000_000:
                    raise ValueError(f"Página {numero}: {largura} × {altura} pixels. "
                                     "Escolha um DPI menor para caber na memória.")
                imagem = pagina.get_pixmap(dpi=resolucao, colorspace=pymupdf.csRGB, alpha=False)
                imagem.save(pasta / f"pagina-{numero:0{digitos}d}.{formato}")
                del imagem
        except BaseException:
            shutil.rmtree(pasta)
            raise
        return f"{len(documento)} pág. em {pasta.name}"


def converter_lote(arquivos, destino, formato, dpi, relatar):
    destino.mkdir(parents=True, exist_ok=True)
    quantidade = min(len(arquivos), os.cpu_count() or 1, 4)
    with ProcessPoolExecutor(quantidade, mp_context=multiprocessing.get_context("spawn")) as pool:
        tarefas = {pool.submit(converter_pdf, pdf, destino, formato, dpi): pdf for pdf in arquivos}
        falhas = 0
        for tarefa in as_completed(tarefas):
            try:
                mensagem = tarefa.result()
            except Exception as erro:
                falhas += 1
                mensagem = f"Erro — {erro}"
            relatar(tarefas[tarefa], mensagem)
    return falhas


def abrir_janela():
    import subprocess
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    import pymupdf

    janela = tk.Tk()
    janela.title("PDF em imagens")
    if sys.platform == "win32" and getattr(sys, "frozen", False):
        try:
            janela.iconbitmap(default=str(Path(__file__).with_name("conversor.ico")))
        except tk.TclError:
            pass
    janela.geometry(f"{min(1060, janela.winfo_screenwidth() - 32)}x{min(680, janela.winfo_screenheight() - 88)}")
    janela.minsize(790, 500)
    fundo, papel, tinta, cinza = "#eff3f4", "#ffffff", "#152d33", "#485e66"
    linha, verde, claro, noite = "#d9e2e3", "#006c65", "#d2eee6", "#103c40"
    fonte = "Segoe UI" if sys.platform == "win32" else "DejaVu Sans"
    janela.configure(bg=fundo)
    janela.option_add("*Font", (fonte, 10))
    estilo = ttk.Style(janela)
    estilo.theme_use("clam")
    estilo.configure("TButton", font=(fonte, 10), padding=(11, 6), relief="flat",
                     borderwidth=1, bordercolor=linha, background=papel, foreground=tinta)
    estilo.map("TButton", background=[("disabled", fundo), ("active", "#e5efed")],
               foreground=[("disabled", "#74878b")])
    estilo.configure("Acao.TButton", background=verde, foreground=papel, bordercolor=verde,
                     font=(fonte, 10, "bold"), padding=(17, 9))
    estilo.map("Acao.TButton", background=[("disabled", "#dce6e5"), ("active", "#005851")],
               foreground=[("disabled", "#536b69"), ("!disabled", papel)])
    estilo.configure("Importar.TButton", background=claro, foreground=noite, font=(fonte, 10, "bold"))
    estilo.map("Importar.TButton", background=[("disabled", fundo), ("active", "#b9dfd5")])
    estilo.configure("Treeview", font=(fonte, 10), rowheight=33, background=papel,
                     fieldbackground=papel, foreground=tinta, borderwidth=0)
    estilo.map("Treeview", background=[("selected", claro)], foreground=[("selected", tinta)])
    estilo.configure("Treeview.Heading", background="#eef4f3", foreground=cinza,
                     font=(fonte, 9, "bold"), padding=(6, 6), relief="flat")
    estilo.configure("TCombobox", padding=5, arrowsize=13, bordercolor=linha, arrowcolor=verde)
    estilo.map("TCombobox", fieldbackground=[("readonly", papel)], background=[("readonly", fundo)])
    estilo.configure("Lote.Horizontal.TProgressbar", thickness=5, borderwidth=0,
                     troughcolor=linha, background=verde)

    def painel(pai, cor=papel, borda=False):
        return tk.Frame(pai, bg=cor, highlightbackground=linha, highlightthickness=int(borda))

    def rotulo(pai, texto="", tamanho=10, cor=tinta, negrito=False, **opcoes):
        return tk.Label(pai, text=texto, bg=pai["bg"], fg=cor, anchor="w", bd=0,
                        font=(fonte, tamanho, "bold" if negrito else "normal"), **opcoes)

    ocupado = False
    ultimo_destino = None
    eventos = Queue()
    documento = None
    documento_id = None
    pagina = 0
    agendamento = None
    formato = tk.StringVar(value="PNG")
    dpi = tk.StringVar(value="Automática")
    status = tk.StringVar(value="Pronto para adicionar PDFs.")
    detalhe = tk.StringVar()
    contador = tk.StringVar()
    paginacao = tk.StringVar(value="—")

    def atualizar_acoes():
        itens = lista.get_children()
        quantidade = len(itens)
        contador.set(f"{quantidade} {'arquivo' if quantidade == 1 else 'arquivos'}")
        for botao, habilitado in ((iniciar, quantidade), (apagar, quantidade),
                                  (remover, lista.selection()), (selecionar, True), (pasta, True),
                                  (formatos, True), (resolucoes, True), (abrir, ultimo_destino)):
            botao.state(["!disabled" if habilitado and not ocupado else "disabled"])
        if quantidade:
            vazio.place_forget()
        else:
            vazio.place(relx=.5, rely=.55, anchor="center")

    def adicionar(caminhos):
        primeiro = None
        for caminho in caminhos:
            pdf = Path(caminho).absolute()
            item = str(pdf)
            if not lista.exists(item):
                lista.insert("", "end", iid=item, values=(pdf.name, "Na fila"))
                primeiro = primeiro or item
        if primeiro:
            lista.selection_set(primeiro)
            lista.see(primeiro)
            progresso.configure(value=0)
            status.set("Fila pronta para converter.")
        atualizar_acoes()

    def selecionar_pdfs():
        if not ocupado:
            adicionar(filedialog.askopenfilenames(parent=janela, title="Adicionar PDFs",
                                                  filetypes=[("PDF", "*.pdf *.PDF"), ("Todos", "*")]))

    def importar_pasta():
        caminho = filedialog.askdirectory(parent=janela, title="Adicionar PDFs de uma pasta")
        if caminho:
            try:
                pdfs = sorted(p for p in Path(caminho).iterdir() if p.suffix.lower() == ".pdf" and p.is_file())
            except OSError as erro:
                messagebox.showerror("Adicionar pasta", str(erro), parent=janela)
                return
            adicionar(pdfs)
            if not pdfs:
                status.set("Nenhum PDF encontrado nessa pasta.")

    def excluir(itens):
        if ocupado or not itens:
            return
        lista.delete(*itens)
        if lista.get_children() and not lista.selection():
            lista.selection_set(lista.get_children()[0])
        progresso.configure(value=0)
        status.set("Fila atualizada.")
        selecionar_previa()
        atualizar_acoes()

    def desenhar_previa():
        nonlocal agendamento
        agendamento = None
        visor.delete("all")
        visor.imagem = None
        largura, altura = visor.winfo_width(), visor.winfo_height()
        if largura < 4 or altura < 4:
            return
        if documento is None:
            mensagem = "Selecione um PDF" if documento_id is None else "Prévia indisponível"
            visor.create_text(largura/2, altura/2, text=mensagem, fill=cinza, font=(fonte, 11))
            return
        try:
            folha = documento[pagina]
            escala = min(max(1, largura - 28) / folha.rect.width, max(1, altura - 28) / folha.rect.height)
            pix = folha.get_pixmap(matrix=pymupdf.Matrix(escala, escala), alpha=False, colorspace=pymupdf.csRGB)
            visor.imagem = tk.PhotoImage(data=pix.tobytes("ppm"), format="PPM")
            x, y = (largura - pix.width)//2, (altura - pix.height)//2
            visor.create_rectangle(x+2, y+3, x+pix.width+2, y+pix.height+3, fill="#c8d6d3", outline="")
            visor.create_image(x, y, image=visor.imagem, anchor="nw")
        except Exception:
            visor.create_text(largura/2, altura/2, text="Prévia indisponível", fill=cinza)

    def programar_previa(evento=None):
        nonlocal agendamento
        if agendamento is not None:
            janela.after_cancel(agendamento)
        agendamento = janela.after(70, desenhar_previa)

    def navegar(delta):
        nonlocal pagina
        total = len(documento) if documento is not None else 0
        pagina = max(0, min(pagina + delta, total - 1))
        paginacao.set(f"{pagina + 1} de {total}" if total else "—")
        anterior.state(["!disabled" if pagina > 0 else "disabled"])
        proxima.state(["!disabled" if pagina + 1 < total else "disabled"])
        programar_previa()

    def selecionar_previa(evento=None):
        nonlocal documento, documento_id, pagina
        selecionados = lista.selection()
        item = selecionados[0] if selecionados else None
        if item != documento_id:
            if documento is not None:
                documento.close()
            documento, documento_id, pagina = None, item, 0
            if item:
                try:
                    candidato = pymupdf.open(item)
                    if candidato.is_pdf and not candidato.needs_pass and len(candidato):
                        documento = candidato
                    else:
                        candidato.close()
                except Exception:
                    pass
        resultado = lista.set(item, "resultado") if item else ""
        detalhe.set(resultado if resultado.startswith("Erro") else (item or ""))
        navegar(0)
        atualizar_acoes()

    def trabalhar(selecao, destino, extensao, resolucao):
        try:
            falhas = converter_lote(selecao, destino, extensao, resolucao,
                                   lambda pdf, msg: eventos.put(("pdf", pdf, msg)))
            sucessos = len(selecao) - falhas
            resumo = f"Conversão finalizada. {sucessos} de {len(selecao)} concluídos."
        except Exception as erro:
            sucessos = 0
            resumo = f"Erro ao converter o lote: {erro}"
        eventos.put(("fim", destino if sucessos else None, resumo))

    def atualizar():
        nonlocal ocupado, ultimo_destino
        try:
            while True:
                tipo, caminho, mensagem = eventos.get_nowait()
                if tipo == "fim":
                    ocupado = False
                    if caminho:
                        ultimo_destino = caminho
                    status.set(mensagem)
                    selecionar_previa()
                    return
                item = str(caminho)
                lista.set(item, "resultado", mensagem)
                lista.item(item, tags=("erro" if mensagem.startswith("Erro") else "pronto",))
                n = int(progresso["value"]) + 1
                progresso.configure(value=n)
                status.set(f"Processados {n} de {len(lista.get_children())} arquivos.")
        except Empty:
            janela.after(100, atualizar)

    def iniciar_lote():
        nonlocal ocupado
        destino = filedialog.askdirectory(parent=janela, title="Escolha onde salvar as imagens")
        if not destino:
            return
        selecao = [Path(item) for item in lista.get_children()]
        ocupado = True
        for item in lista.get_children():
            lista.set(item, "resultado", "Na fila")
            lista.item(item, tags=())
        atualizar_acoes()
        progresso.configure(value=0, maximum=len(selecao))
        status.set("Convertendo os PDFs…")
        resolucao = None if dpi.get() == "Automática" else int(dpi.get())
        Thread(target=trabalhar, args=(selecao, Path(destino), formato.get().lower(), resolucao)).start()
        janela.after(100, atualizar)

    def abrir_destino():
        try:
            if sys.platform == "win32":
                os.startfile(ultimo_destino)
            else:
                subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(ultimo_destino)])
        except OSError as erro:
            messagebox.showerror("Abrir pasta", str(erro), parent=janela)

    def fechar():
        if ocupado:
            messagebox.showinfo("Conversão em andamento", "Aguarde o fim do lote para fechar.", parent=janela)
        else:
            if documento is not None:
                documento.close()
            janela.destroy()

    topo = painel(janela, noite)
    topo.pack(fill="x")
    marca = tk.Canvas(topo, width=44, height=44, bg=noite, highlightthickness=0)
    marca.pack(side="left", padx=(24, 12), pady=14)
    marca.create_polygon(6, 4, 25, 4, 32, 11, 32, 32, 6, 32, fill="#73cbb2")
    marca.create_polygon(13, 11, 31, 11, 39, 19, 39, 40, 13, 40, fill="#e5fff5")
    marca.create_polygon(31, 11, 39, 19, 31, 19, fill="#97d7c2")
    marca.create_line(19, 26, 33, 26, fill=verde, width=2)
    marca.create_line(19, 31, 29, 31, fill=verde, width=2)
    rotulo(topo, "PDF em imagens", 21, papel, True).pack(side="left")

    corpo = painel(janela, fundo)
    corpo.pack(fill="both", expand=True, padx=18, pady=(16, 10))
    corpo.columnconfigure(0, weight=3, uniform="paineis")
    corpo.columnconfigure(1, weight=2, uniform="paineis")
    corpo.rowconfigure(0, weight=1)
    fila = painel(corpo, borda=True)
    fila.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
    previa = painel(corpo, borda=True)
    previa.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
    fila.columnconfigure(0, weight=1)
    fila.rowconfigure(2, weight=1)
    cab = painel(fila)
    cab.grid(row=0, column=0, sticky="ew", padx=16, pady=(14, 8))
    rotulo(cab, "Fila de conversão", 15, negrito=True).pack(side="left")
    rotulo(cab, textvariable=contador, cor=cinza).pack(side="right")
    barra = painel(fila)
    barra.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 12))
    selecionar = ttk.Button(barra, text="Adicionar PDFs", style="Importar.TButton", command=selecionar_pdfs)
    selecionar.pack(side="left")
    pasta = ttk.Button(barra, text="Adicionar pasta", command=importar_pasta)
    pasta.pack(side="left", padx=6)
    tabela = painel(fila)
    tabela.grid(row=2, column=0, sticky="nsew", padx=12)
    lista = ttk.Treeview(tabela, columns=("arquivo", "resultado"), show="headings", height=3)
    for chave, titulo, largura in (("arquivo", "Arquivo", 185), ("resultado", "Resultado", 120)):
        lista.heading(chave, text=titulo, anchor="w")
        lista.column(chave, width=largura, minwidth=65, anchor="w")
    rolagem = ttk.Scrollbar(tabela, command=lista.yview)
    rolagem.pack(side="right", fill="y")
    lista.configure(yscrollcommand=rolagem.set)
    lista.pack(fill="both", expand=True)
    lista.tag_configure("erro", foreground="#a33c33")
    lista.tag_configure("pronto", foreground=verde)
    vazio = painel(tabela)
    icone = tk.Canvas(vazio, width=58, height=56, bg=papel, highlightthickness=0)
    icone.pack(pady=(0, 6))
    icone.create_oval(1, 0, 56, 55, fill="#eef6f3", outline="")
    icone.create_rectangle(17, 12, 35, 38, fill="#c5e1d9", outline="")
    icone.create_polygon(22, 17, 34, 17, 40, 23, 40, 43, 22, 43, fill=papel, outline=verde)
    icone.create_line(26, 29, 36, 29, fill=verde)
    icone.create_line(26, 34, 33, 34, fill=verde)
    rotulo(vazio, "Nenhum PDF na fila", 12, negrito=True).pack()
    rotulo(vazio, "Ctrl+O para adicionar arquivos", 9, cinza).pack(pady=(2, 0))
    rodape = painel(fila)
    rodape.grid(row=3, column=0, sticky="ew", padx=16, pady=(6, 12))
    rotulo(rodape, textvariable=detalhe, cor=cinza, tamanho=9, wraplength=360,
           justify="left").pack(fill="x", pady=(0, 5))
    remover = ttk.Button(rodape, text="Remover seleção", command=lambda: excluir(lista.selection()))
    remover.pack(side="left")
    apagar = ttk.Button(rodape, text="Limpar fila", command=lambda: excluir(lista.get_children()))
    apagar.pack(side="left", padx=6)

    rotulo(previa, "Prévia", 15, negrito=True).pack(anchor="w", padx=16, pady=(14, 10))
    visor = tk.Canvas(previa, bg="#e6efed", highlightthickness=0, width=1, height=1)
    visor.pack(fill="both", expand=True, padx=12)
    visor.bind("<Configure>", programar_previa)
    navegacao = painel(previa)
    navegacao.pack(pady=8)
    anterior = ttk.Button(navegacao, text="Anterior", width=7, command=lambda: navegar(-1))
    anterior.pack(side="left")
    rotulo(navegacao, textvariable=paginacao).pack(side="left", padx=12)
    proxima = ttk.Button(navegacao, text="Próxima", width=7, command=lambda: navegar(1))
    proxima.pack(side="left")

    exportar = painel(janela, borda=True)
    exportar.pack(fill="x", padx=18, pady=(0, 8))
    campos = painel(exportar)
    campos.pack(side="left", padx=16, pady=11)
    rotulo(campos, "Formato", 9, cinza, True).grid(row=0, column=0, sticky="w")
    rotulo(campos, "Resolução (DPI)", 9, cinza, True).grid(row=0, column=1, sticky="w")
    formatos = ttk.Combobox(campos, textvariable=formato, values=("PNG", "JPG"), state="readonly", width=7)
    formatos.grid(row=1, column=0, padx=(0, 12), pady=(3, 0))
    resolucoes = ttk.Combobox(campos, textvariable=dpi, values=("Automática", 72, 150, 200, 300, 600, 1200),
                              state="readonly", width=13)
    resolucoes.grid(row=1, column=1, pady=(3, 0))
    iniciar = ttk.Button(exportar, text="Converter e salvar…", style="Acao.TButton", command=iniciar_lote)
    iniciar.pack(side="right", padx=(5, 16))
    abrir = ttk.Button(exportar, text="Abrir destino", command=abrir_destino)
    abrir.pack(side="right", padx=5)
    progresso = ttk.Progressbar(janela, style="Lote.Horizontal.TProgressbar")
    progresso.pack(fill="x", padx=18)
    rotulo(janela, textvariable=status, tamanho=9, cor=cinza).pack(anchor="w", padx=18, pady=(4, 8))
    lista.bind("<<TreeviewSelect>>", selecionar_previa)
    lista.bind("<Delete>", lambda evento: excluir(lista.selection()))
    janela.bind("<Control-o>", lambda evento: selecionar_pdfs())
    janela.protocol("WM_DELETE_WINDOW", fechar)
    selecionar_previa()
    janela.mainloop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivos", nargs="*", type=Path, help="PDFs a converter")
    parser.add_argument("-o", "--saida", type=Path, default=Path("imagens"), help="pasta de destino")
    parser.add_argument("--formato", choices=("png", "jpg"), default="png")
    parser.add_argument("--dpi", type=int, choices=(72, 150, 200, 300, 600, 1200),
                        help="resolução fixa (padrão automático: 600 DPI ou mais, conforme as imagens do PDF)")
    args = parser.parse_args()
    try:
        import pymupdf
    except ImportError:
        parser.exit(1, 'Instale a dependência com: python -m pip install "PyMuPDF>=1.24.3"\n')
    if args.arquivos:
        arquivos = list(dict.fromkeys(pdf.absolute() for pdf in args.arquivos))
        try:
            falhas = converter_lote(arquivos, args.saida, args.formato, args.dpi,
                                    lambda pdf, msg: print(f"{pdf}: {msg}", flush=True))
        except OSError as erro:
            parser.exit(1, f"Erro ao converter o lote: {erro}\n")
        return int(falhas > 0)
    abrir_janela()
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
