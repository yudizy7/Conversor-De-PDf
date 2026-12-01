# PDF em imagens

Converta vários PDFs de uma vez, folheie as páginas antes de exportar e salve uma imagem PNG ou JPG por página. Cada documento ganha sua própria pasta. O processamento acontece no seu computador.

![Fila de conversão com dois PDFs e prévia da página selecionada](docs/interface.png)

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

## Licença e código correspondente

O conversor é distribuído sob a GNU Affero General Public License, versão 3. A tag `v1.0.0` identifica o código do aplicativo usado para gerar a primeira release. As versões e fontes do renderizador e dos demais componentes estão documentadas junto das licenças. [Licença do aplicativo](LICENSE) · [Componentes e fontes](licencas/README.md)
