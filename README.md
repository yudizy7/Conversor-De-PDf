# PDF em imagens

![Release](https://img.shields.io/badge/release-v1.0.0-blue)
![Python](https://img.shields.io/badge/Python-3.12-yellow)
![Plataforma](https://img.shields.io/badge/plataforma-Windows%2064--bit-lightgrey)
![Licença](https://img.shields.io/badge/licen%C3%A7a-AGPL--3.0-green)

Converta vários PDFs de uma vez, folheie as páginas antes de exportar e salve uma imagem PNG ou JPG por página. Cada documento ganha sua própria pasta. O processamento acontece no seu computador, sem enviar nenhum arquivo para a internet.

![Fila de conversão com dois PDFs e prévia da página selecionada](docs/interface.png)

## Funcionalidades

- **Conversão em lote** — adicione vários PDFs ou uma pasta inteira de uma vez
- **Prévia página a página** — confira cada página antes de exportar
- **PNG ou JPG por página** — arquivos nomeados como `pagina-001.png`
- **Resolução automática inteligente** — começa em 600 DPI e aumenta conforme a densidade das imagens de cada página
- **Uma pasta por documento** — saída organizada, com sufixo numérico se a pasta já existir
- **Processamento paralelo** — usa vários núcleos do processador para converter mais rápido
- **Interface gráfica ou terminal** — use a janela do programa ou a linha de comando
- **100% local** — nenhum PDF sai do seu computador

## Usar no Windows

1. Baixe [ConversorPDF.exe](downloads/ConversorPDF.exe) para Windows de 64 bits. O executável inclui o Python. Veja também as [notas da versão v1.0.0](https://github.com/yudizy7/Conversor-De-PDf/releases/tag/v1.0.0).
2. Clique em **Adicionar PDFs** ou **Adicionar pasta**. Use **Anterior** e **Próxima** para conferir as páginas do PDF selecionado.
3. Escolha o formato e a resolução. Clique em **Converter e salvar…** e selecione a pasta de saída.
4. Ao terminar, clique em **Abrir destino**. As páginas recebem nomes como `pagina-001.png`. Se uma pasta de documento já existir, o conversor cria outra com um sufixo numérico.

## Qualidade da imagem

**PNG + Automática** é o padrão. O PNG comprime sem perdas os pixels renderizados. A resolução automática começa em 600 DPI e aumenta conforme a densidade das imagens incorporadas em cada página. Textos e desenhos vetoriais passam a ter resolução fixa na exportação.

Para arquivos menores, escolha JPG ou reduza o DPI. O limite de 100 milhões de pixels por página evita alocações excessivas de memória. Se um documento exceder o limite, a fila continua e o resultado indica qual página precisa de um DPI menor.

## Executar pelo código-fonte

No Windows, com Python 3.12 de 64 bits e Tkinter, execute na pasta do projeto:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe conversor_pdf.py
```

Também é possível converter diretamente pelo terminal:

```powershell
.\.venv\Scripts\python.exe conversor_pdf.py "Catálogo.pdf" "Proposta.pdf" -o imagens
.\.venv\Scripts\python.exe conversor_pdf.py "Catálogo.pdf" --formato jpg --dpi 150
```

## Gerar o executável

No Windows x64, use o ambiente virtual acima e instale o Microsoft Visual C++ Redistributable x64. O empacotamento procura a biblioteca `MSVCP140.dll` na instalação do Python e em `System32`. A variável opcional `VC_REDIST_DIR` permite indicar o diretório do runtime.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean ConversorPDF.spec
```

O resultado fica em `dist\ConversorPDF.exe`. O pacote inclui a interface, o renderizador, o ícone e os avisos de licença.

## Tecnologias

- **Python 3.12** — linguagem do aplicativo
- **PyMuPDF / MuPDF** — renderização das páginas do PDF
- **Tkinter (Tcl/Tk)** — interface gráfica
- **PyInstaller** — geração do executável para Windows

## Estrutura do projeto

```
Conversor-De-PDf/
├── conversor_pdf.py        # Aplicativo (interface gráfica + terminal)
├── ConversorPDF.spec       # Receita do PyInstaller para gerar o .exe
├── conversor.ico           # Ícone do programa
├── requirements.txt        # Dependência de execução (PyMuPDF)
├── requirements-build.txt  # Dependências para gerar o executável
├── docs/                   # Imagens da documentação
├── downloads/              # Executável do Windows + checksum SHA-256
├── licencas/               # Licenças dos componentes utilizados
├── LICENSE                 # Licença do aplicativo (AGPL-3.0)
└── README.md
```

## Licença e código correspondente

O conversor é distribuído sob a GNU Affero General Public License, versão 3. A tag `v1.0.0` identifica o código do aplicativo usado para gerar a primeira release. As versões e fontes do renderizador e dos demais componentes estão documentadas junto das licenças. [Licença do aplicativo](LICENSE) · [Componentes e fontes](licencas/README.md)

## Autor

**Yudi Sardinha** — desenvolvedor em Belém, PA, estudante de Análise e Desenvolvimento de Sistemas na Estácio.

- GitHub: [@yudizy7](https://github.com/yudizy7)
- LinkedIn: [linkedin.com/in/yudixz](https://www.linkedin.com/in/yudixz/)
- Portfólio: [yudisites.netlify.app](https://yudisites.netlify.app/)
