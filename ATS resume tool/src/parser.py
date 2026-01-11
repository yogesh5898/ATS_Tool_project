import pypdf
import docx
import io

def parse_resume(uploaded_file):
    """
    Parses resume text from various formats (PDF, DOCX, TXT).
    Args:
        uploaded_file: Streamlit UploadedFile object or file path.
    Returns:
        str: Extracted text.
    """
    if uploaded_file is None:
        return ""
    
    file_type = uploaded_file.name.split('.')[-1].lower()
    
    try:
        if file_type == 'pdf':
            return parse_pdf(uploaded_file)
        elif file_type == 'docx':
            return parse_docx(uploaded_file)
        elif file_type == 'txt':
            return parse_txt(uploaded_file)
        else:
            return "Error: Unsupported file format."
    except Exception as e:
        return f"Error parsing file: {str(e)}"

def parse_pdf(file):
    reader = pypdf.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text.strip()

def parse_docx(file):
    doc = docx.Document(file)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()

def parse_txt(file):
    return str(file.read(), "utf-8")
