from fastapi import UploadFile, HTTPException
import PyPDF2
import io

async def process_file(file: UploadFile) -> str:
    content = ""
    if file.filename.endswith(".pdf"):
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(await file.read()))
            for page in pdf_reader.pages:
                text = page.extract_text()
                if text:
                    content += text
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading PDF: {str(e)}")
    elif file.filename.endswith(".txt"):
         try:
            content = (await file.read()).decode("utf-8")
         except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error reading text file: {str(e)}")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format")
    
    return content
