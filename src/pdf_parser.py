import fitz


class PDFParser:
    def extract_from_bytes(self, pdf_bytes):
        try:
            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            text = ""

            for page in doc:
                text += page.get_text()

            metadata = {
                "page_count": len(doc)
            }

            doc.close()
            return text.strip(), metadata

        except Exception as e:
            return "", {"error": str(e)}