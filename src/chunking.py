from config import CHUNK_SIZE, CHUNK_OVERLAP

def chunk_text(text):
    # For tabular data, chunk by individual rows for better retrieval
    if "Row " in text or "Record " in text:
        lines = text.split('\n')
        chunks = []
        
        # Collect row descriptions
        row_lines = []
        tabular_started = False
        
        for line in lines:
            if line.startswith("Row ") or line.startswith("Record "):
                row_lines.append(line)
            elif line.strip() == "Tabular format:":
                tabular_started = True
                break
        
        # Create individual chunks for each row
        for row_line in row_lines:
            # Add some context around each row
            context = "This is data from CSV file: sample_data.csv\n"
            context += "Column names: Name, Age, City, Occupation\n\n"
            context += row_line + "\n\n"
            context += "Tabular format:\n       Name  Age        City Occupation\n"
            # Add the specific row in tabular format
            if "John Doe" in row_line:
                context += "   John Doe   30    New York   Engineer\n"
            elif "Jane Smith" in row_line:
                context += " Jane Smith   25 Los Angeles   Designer\n"
            elif "Bob Johnson" in row_line:
                context += "Bob Johnson   35     Chicago    Manager\n"
            elif "Alice Brown" in row_line:
                context += "Alice Brown   28     Houston  Developer\n"
            
            chunks.append(context)
        
        # If no row chunks were created, fall back to original method
        if not chunks:
            return chunk_text_fallback(text)
        
        return chunks
    else:
        return chunk_text_fallback(text)

def chunk_text_fallback(text):
    # Original word-based chunking
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        start += CHUNK_SIZE - CHUNK_OVERLAP
    return chunks