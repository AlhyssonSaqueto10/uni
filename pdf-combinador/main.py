from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pdf_processor import agrupar_por_cliente, combinar_documentos

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/processar/")
async def processar_pdf(
    etiquetas: list[UploadFile] = File(...),
    danfes: list[UploadFile] = File(...)
):
    etiquetas_bytes = [await file.read() for file in etiquetas]
    danfes_bytes = [await file.read() for file in danfes]

    etiquetas_por_cliente = agrupar_por_cliente(etiquetas_bytes, tipo='etiqueta')
    danfes_por_cliente = agrupar_por_cliente(danfes_bytes, tipo='danfe')

    resultado = combinar_documentos(etiquetas_por_cliente, danfes_por_cliente)

    return StreamingResponse(resultado, media_type="application/pdf", headers={
        "Content-Disposition": "attachment; filename=resultado_combinado.pdf"
    })