from fastapi import FastAPI, UploadFile, HTTPException, Form
from fastapi.responses import PlainTextResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import zipfile
import io
import json
import hashlib
from pathlib import Path
import os

app = FastAPI(title="JAR Structure Analyzer")
INDEX_FILE_PATH = "./src/index.html"
CACHE_DIR_PATH = "./src/history"


CACHE_DIR = Path(CACHE_DIR_PATH)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def filter_by_focus(focus: str | None, paths: list[str] | None) -> str | None:
    if not paths:
        return None
    if not focus:
        return "\n".join(paths)
    
    filtered = []
    for path in paths:
        if(path.startswith(focus)):
            filtered.append(path)
    return "\n".join(filtered) if filtered else None


@app.post("/analyze")
async def analyze_jar(file: UploadFile, focus: str = Form(None)):
    #Validate Input
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded or filename is missing!")
    if not file.filename.endswith('.jar'):
        raise HTTPException(status_code=400, detail="File is not a .jar file!")
    print(f"File: {file.filename}")
    print(f"Focus: {focus}")

    manifest_content = "No MANIFEST.MF found."
    config_content = "No application.properties found."

    try:
        #Read file
        file_bytes = await file.read()

        #check for cache hit
        file_hash = hashlib.sha256(file_bytes).hexdigest()
        cache_file = CACHE_DIR / f"{file_hash}.json"
        if cache_file.exists():
            with open(cache_file, "r", encoding="utf-8") as f:
                cached_result = json.load(f)
            cached_result["cache_hit"] = True

            #Focus specific results should not be cached since focus is not part of the hash
            focused_files = filter_by_focus(focus, cached_result.get("files", []))
            focused_classes = filter_by_focus(focus, cached_result.get("classes", []))
            cached_result["focus_classes_str"] = focused_classes if focused_classes else "Archive is devoid of targeted class files."
            cached_result["focus_files_str"] = focused_files if focused_files else "Archive is devoid of targeted non-class files."
            return cached_result


        zip_buffer = io.BytesIO(file_bytes)
        
        with zipfile.ZipFile(zip_buffer, 'r') as jar:
            all_files = jar.namelist()

            if "META-INF/MANIFEST.MF" in all_files:
                with jar.open("META-INF/MANIFEST.MF") as f:
                    manifest_content = f.read().decode("utf-8", errors="ignore")
        
            if "application.properties" in all_files:
                with jar.open("application.properties") as f:
                    config_content = f.read().decode("utf-8", errors="ignore")
        
        sorted_files = []
        sorted_classes = []
        for path in all_files:
            if not path.endswith('/'):
                if path.endswith('.class'):
                    sorted_classes.append(path)
                else:
                    sorted_files.append(path)

        focused_files = filter_by_focus(focus, sorted_files)
        focused_classes = filter_by_focus(focus, sorted_classes)
        
        result_data = {
            "cache_hit": False,
            "manifest": manifest_content.strip(),
            "config": config_content.strip(),
            "files": sorted_files,
            "classes": sorted_classes,
            "files_str": "\n".join(sorted_files) if sorted_files else "Archive is devoid of non-class files.",
            "classes_str": "\n".join(sorted_classes) if sorted_classes else "Archive is devoid of class files.",
            "focus_files_str": focused_files if focused_files else "Archive is devoid of targeted non-class files.",
            "focus_classes_str": focused_classes if focused_classes else "Archive is devoid of targeted class files."
        }

        with open(cache_file, "w", encoding="utf-8") as f:
            json.dump(result_data, f, ensure_ascii=False, indent=4)

        return result_data

    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="Invalid/damaged JAR-Archive.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Err: {str(e)}")

app.mount("/", StaticFiles(directory="src", html=True), name="src")