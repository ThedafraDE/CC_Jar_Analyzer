from fastapi import FastAPI, UploadFile, HTTPException, Form
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import zipfile
import io
import os

app = FastAPI(title="JAR Structure Analyzer")
INDEX_FILE_PATH = "./src/index.html"



#@app.get("/")
#def read_root():
#    if not os.path.exists(INDEX_FILE_PATH):
#        raise HTTPException(status_code=404)
#    # Liefert die echte HTML-Datei aus
#    return FileResponse(INDEX_FILE_PATH)

@app.post("/analyze", response_class=PlainTextResponse)
async def analyze_jar(file: UploadFile, focus: str = Form(None)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded or filename is missing!")
    if not file.filename.endswith('.jar'):
        raise HTTPException(status_code=400, detail="File is not a .jar file!")
    print(f"File: {file.filename}")
    print(f"Focus: {focus}")
    try:
        file_bytes = await file.read()
        zip_buffer = io.BytesIO(file_bytes)
        
        with zipfile.ZipFile(zip_buffer, 'r') as jar:
            all_files = jar.namelist()
            
        filtered_paths = []
        for path in all_files:
            if not path.endswith('.class') and not path.endswith('/') and (not focus or path.startswith(focus)):
                filtered_paths.append(path)
                
        if not filtered_paths:
            return "Archive is devoid of non-class files."
            
        return "\n".join(filtered_paths)

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid/damaged JAR-Archive.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Err: {str(e)}")

app.mount("/", StaticFiles(directory="src", html=True), name="src")