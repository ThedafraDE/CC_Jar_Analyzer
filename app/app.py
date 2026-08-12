from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import PlainTextResponse
import zipfile
import io

app = FastAPI(title="JAR Structure Analyzer")

@app.get("/")
def read_root():
    return {"status": "Service active. Send .jar via POST to /analyze"}

@app.post("/analyze", response_class=PlainTextResponse)
async def analyze_jar(file: UploadFile):
    if not file.filename.endswith('.jar'):
        raise HTTPException(status_code=400, detail="File is not a .jar file!")
    
    try:
        file_bytes = await file.read()
        zip_buffer = io.BytesIO(file_bytes)
        
        with zipfile.ZipFile(zip_buffer, 'r') as jar:
            all_files = jar.namelist()
            
        filtered_paths = []
        for path in all_files:
            if not path.endswith('.class'):
                filtered_paths.append(path)
                
        if not filtered_paths:
            return "Archive is devoid of non-class files."
            
        return "\n".join(filtered_paths)

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid/damaged JAR-Archive.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Err: {str(e)}")