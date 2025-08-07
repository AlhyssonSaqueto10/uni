import re
import io
import fitz  # PyMuPDF
from PyPDF2 import PdfReader, PdfWriter

def extrair_nome_etiqueta(pagina):
    texto = pagina.get_text()
    match = re.search(r"Destinatário\s+(.+?)\n", texto)
    return match.group(1).strip() if match else None

def extrair_nome_danfe(pagina):
    texto = pagina.get_text()
    match = re.search(r"NOME / RAZÃO SOCIAL\s+([^\n]+)", texto)
    return match.group(1).strip() if match else None

def agrupar_por_cliente(files, tipo):
    clientes = {}
    for file_bytes in files:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for i, pagina in enumerate(doc):
            nome = extrair_nome_etiqueta(pagina) if tipo == 'etiqueta' else extrair_nome_danfe(pagina)
            if nome:
                if nome not in clientes:
                    clientes[nome] = []
                clientes[nome].append((file_bytes, i))
    return clientes

def combinar_documentos(etiquetas_por_cliente, danfes_por_cliente):
    writer = PdfWriter()
    nomes_em_comum = set(etiquetas_por_cliente.keys()) & set(danfes_por_cliente.keys())

    for nome in sorted(nomes_em_comum):
        for (file_bytes, idx) in etiquetas_por_cliente[nome]:
            reader = PdfReader(file_bytes)
            writer.add_page(reader.pages[idx])
        for (file_bytes, idx) in danfes_por_cliente[nome]:
            reader = PdfReader(file_bytes)
            writer.add_page(reader.pages[idx])

    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    return output