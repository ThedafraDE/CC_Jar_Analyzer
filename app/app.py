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

@app.post("/analyze")
async def analyze_jar(file: UploadFile, focus: str = Form(None)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded or filename is missing!")
    if not file.filename.endswith('.jar'):
        raise HTTPException(status_code=400, detail="File is not a .jar file!")
    print(f"File: {file.filename}")
    print(f"Focus: {focus}")

    manifest_content = "No MANIFEST.MF found."
    config_content = "No application.properties found."

    try:
        file_bytes = await file.read()
        zip_buffer = io.BytesIO(file_bytes)
        
        with zipfile.ZipFile(zip_buffer, 'r') as jar:
            all_files = jar.namelist()

            if "META-INF/MANIFEST.MF" in all_files:
                with jar.open("META-INF/MANIFEST.MF") as f:
                    manifest_content = f.read().decode("utf-8", errors="ignore")
        
            if "application.properties" in all_files:
                with jar.open("application.properties") as f:
                    config_content = f.read().decode("utf-8", errors="ignore")
        
        filtered_paths = []
        filtered_class_paths = []
        for path in all_files:
            if not path.endswith('/') and (not focus or path.startswith(focus)):
                if path.endswith('.class'):
                    filtered_class_paths.append(path)
                else:
                    filtered_paths.append(path)
            
        return {
            "manifest": manifest_content.strip(),
            "config": config_content.strip(),
            "files": "\n".join(filtered_paths) if filtered_paths else "Archive is devoid of non-class files.",
            "classes": "\n".join(filtered_class_paths) if filtered_class_paths else "Archive is devoid of class files."
        }

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid/damaged JAR-Archive.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Err: {str(e)}")

app.mount("/", StaticFiles(directory="src", html=True), name="src")