import os
import PyPDF2
import pandas as pd
from chunking import chunk_text
from embeddings import generate_embedding
from db import create_extension, create_table, insert_embeddings
from rag_pipeline import run_rag

# =====================================================
# UTIL: PROGRESS BAR
# =====================================================
def print_progress(prefix, current, total, bar_length=40):
    percent = current / total
    filled = int(percent * bar_length)
    bar = "█" * filled + "-" * (bar_length - filled)
    print(f"\r{prefix} |{bar}| {percent*100:5.1f}%", end="", flush=True)

# =====================================================
# PDF TEXT EXTRACTION
# =====================================================
def extract_text_from_pdf(path):
    try:
        reader = PyPDF2.PdfReader(path)

        if reader.is_encrypted:
            try:
                reader.decrypt("")
            except:
                print(f"\n  ! PDF terenkripsi → skip: {path}")
                return None

        text = ""
        total_pages = len(reader.pages)

        print(f"  > Ekstraksi teks ({total_pages} halaman)...")

        for i, page in enumerate(reader.pages):
            t = page.extract_text()
            if t:
                text += t + "\n"
            print_progress("    Memproses halaman", i + 1, total_pages)

        print()
        return text

    except Exception as e:
        print(f"\n  ! Gagal membaca PDF: {path}")
        print("    Error:", e)
        return None

# =====================================================
# EXCEL TEXT EXTRACTION
# =====================================================
def extract_text_from_excel(path):
    try:
        # Read all sheets from the Excel file
        excel_data = pd.read_excel(path, sheet_name=None)
        
        text = ""
        sheet_names = list(excel_data.keys())
        total_sheets = len(sheet_names)
        
        print(f"  > Ekstraksi teks dari Excel ({total_sheets} sheet)...")
        
        for i, sheet_name in enumerate(sheet_names):
            df = excel_data[sheet_name]
            
            # Convert DataFrame to string representation
            sheet_text = f"\n--- Sheet: {sheet_name} ---\n"
            sheet_text += df.to_string(index=False)
            text += sheet_text + "\n\n"
            
            print_progress("    Memproses sheet", i + 1, total_sheets)
        
        print()
        return text

    except Exception as e:
        print(f"\n  ! Gagal membaca Excel: {path}")
        print("    Error:", e)
        return None

# =====================================================
# CSV/TSV TEXT EXTRACTION
# =====================================================
def extract_text_from_csv_tsv(path):
    try:
        # Determine delimiter based on file extension
        if path.lower().endswith('.tsv'):
            delimiter = '\t'
            file_type = 'TSV'
        else:
            delimiter = ','
            file_type = 'CSV'
        
        # Read CSV/TSV file
        df = pd.read_csv(path, delimiter=delimiter)
        
        # Convert DataFrame to more semantic text
        text_parts = []
        text_parts.append(f"This is data from {file_type} file: {os.path.basename(path)}")
        text_parts.append(f"The table contains {len(df)} rows and {len(df.columns)} columns.")
        text_parts.append(f"Column names: {', '.join(df.columns.tolist())}")
        text_parts.append("")  # Empty line
        
        # Add each row as a descriptive sentence
        for idx, row in df.iterrows():
            row_desc = f"Row {idx + 1}: "
            details = []
            for col in df.columns:
                details.append(f"{col} is {row[col]}")
            row_desc += ", ".join(details)
            text_parts.append(row_desc)
        
        # Also include the tabular format for completeness
        text_parts.append("")
        text_parts.append("Tabular format:")
        text_parts.append(df.to_string(index=False))
        
        text = "\n".join(text_parts)
        
        print(f"  > Ekstraksi teks dari {file_type} ({len(df)} baris, {len(df.columns)} kolom)")
        
        return text

    except Exception as e:
        print(f"\n  ! Gagal membaca {file_type}: {path}")
        print("    Error:", e)
        return None

# =====================================================
# JSON TEXT EXTRACTION (for tabular data)
# =====================================================
def extract_text_from_json(path):
    try:
        import json
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        text_parts = []
        text_parts.append(f"This is data from JSON file: {os.path.basename(path)}")
        
        # Handle different JSON structures
        if isinstance(data, list) and data and isinstance(data[0], dict):
            # List of dictionaries (tabular format)
            df = pd.DataFrame(data)
            text_parts.append(f"The JSON contains {len(df)} records with {len(df.columns)} fields.")
            text_parts.append(f"Field names: {', '.join(df.columns.tolist())}")
            text_parts.append("")
            
            # Add each record as descriptive text
            for idx, row in df.iterrows():
                record_desc = f"Record {idx + 1}: "
                details = []
                for col in df.columns:
                    details.append(f"{col} is {row[col]}")
                record_desc += ", ".join(details)
                text_parts.append(record_desc)
            
            text_parts.append("")
            text_parts.append("Tabular format:")
            text_parts.append(df.to_string(index=False))
            
            print(f"  > Ekstraksi teks dari JSON ({len(df)} baris, {len(df.columns)} kolom)")
            
        elif isinstance(data, dict):
            # Single dictionary
            text_parts.append("The JSON contains a single object with the following information:")
            for key, value in data.items():
                if isinstance(value, list) and value and isinstance(value[0], dict):
                    # Nested tabular data
                    df = pd.DataFrame(value)
                    text_parts.append(f"{key} contains {len(df)} records:")
                    for idx, row in df.iterrows():
                        record_desc = f"  Record {idx + 1}: "
                        details = []
                        for col in df.columns:
                            details.append(f"{col} is {row[col]}")
                        record_desc += ", ".join(details)
                        text_parts.append(record_desc)
                else:
                    text_parts.append(f"{key}: {value}")
            print("  > Ekstraksi teks dari JSON (dictionary format)")
        else:
            # Other formats
            text_parts.append(f"Raw JSON content: {str(data)}")
            print("  > Ekstraksi teks dari JSON (raw format)")
        
        text = "\n".join(text_parts)
        return text

    except Exception as e:
        print(f"\n  ! Gagal membaca JSON: {path}")
        print("    Error:", e)
        return None

# =====================================================
# INGEST PDF, EXCEL, CSV, TSV & JSON → POSTGRESQL
# =====================================================
def ingest_all_documents():
    print("\n=== MENGINJEST SEMUA DOKUMEN KE POSTGRESQL ===")

    # Get all supported files
    data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
    pdf_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".pdf")]
    excel_files = [f for f in os.listdir(data_dir) if f.lower().endswith((".xlsx", ".xls"))]
    csv_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".csv")]
    tsv_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".tsv")]
    json_files = [f for f in os.listdir(data_dir) if f.lower().endswith(".json")]

    all_files = pdf_files + excel_files + csv_files + tsv_files + json_files

    if not all_files:
        print("Tidak ada file didukung ditemukan dalam folder /data")
        print("Format yang didukung: PDF, Excel (.xlsx/.xls), CSV, TSV, JSON")
        return

    for file_name in all_files:
        file_path = os.path.join(data_dir, file_name)
        document_id = file_name

        print(f"\n- Memproses {file_name} ...")

        # Determine file type and extract text accordingly
        if file_name.lower().endswith(".pdf"):
            text = extract_text_from_pdf(file_path)
        elif file_name.lower().endswith((".xlsx", ".xls")):
            text = extract_text_from_excel(file_path)
        elif file_name.lower().endswith(".csv"):
            text = extract_text_from_csv_tsv(file_path)
        elif file_name.lower().endswith(".tsv"):
            text = extract_text_from_csv_tsv(file_path)
        elif file_name.lower().endswith(".json"):
            text = extract_text_from_json(file_path)
        else:
            print(f"  ! Tipe file tidak didukung: {file_name}")
            continue

        if not text:
            print(f"  ! Skip {file_name}")
            continue

        chunks = chunk_text(text)
        total_chunks = len(chunks)

        print(f"  > Membuat embedding untuk {total_chunks} chunk...")

        rows = []

        for idx, chunk in enumerate(chunks):
            emb = generate_embedding(chunk)

            if emb:
                rows.append((
                    document_id,
                    idx,
                    chunk,
                    emb
                ))

            print_progress("    Membuat embedding", idx + 1, total_chunks)

        print()

        if rows:
            insert_embeddings(rows)
            print(f"  > Ingest selesai ({len(rows)} chunk disimpan)")

# =====================================================
# QUERY LOOP
# =====================================================
def run_query_loop():
    print("\nRAG siap. Ketik 'exit' untuk berhenti.")
    while True:
        q = input("\nPertanyaan: ")
        if q.lower().strip() == "exit":
            break
        print("\nJawaban:\n", run_rag(q))

# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":
    create_extension()
    create_table()
    ingest_all_documents()
    run_query_loop()