import PyPDF2

def read_pdf(file_path):
    """
    Parses and reads the content of a PDF file.

    Args:
        file_path (str): The path to the PDF file to read.

    Returns:
        str: The text content of the PDF file.
    """
    try:
        with open(file_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
    except Exception as e:
        return f"An error occurred while reading the PDF: {str(e)}"