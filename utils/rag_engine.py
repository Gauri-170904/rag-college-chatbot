import PyPDF2
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss
import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer
import re
import os

class RAGEngine:
    def __init__(self, pdf_path, chunk_size=500, chunk_overlap=50):
        self.pdf_path = pdf_path
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Initialize models
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.tokenizer = GPT2Tokenizer.from_pretrained('gpt2')
        self.chat_model = GPT2LMHeadModel.from_pretrained('gpt2')
        
        # Set pad token
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Extract text from PDF
        self.text_chunks = self._extract_text_from_pdf()
        
        # Create embeddings and index
        self.embeddings = self._create_embeddings()
        self.index = self._create_faiss_index()
        
        print(f"Loaded {len(self.text_chunks)} text chunks from PDF")
    
    def _extract_text_from_pdf(self):
        """Extract text from PDF and split into chunks"""
        chunks = []
        
        if not os.path.exists(self.pdf_path):
            print(f"Warning: PDF file not found at {self.pdf_path}")
            return chunks
        
        try:
            with open(self.pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Limit to first 10 pages to prevent memory issues
                num_pages = min(len(reader.pages), 10)
                text = ""
                
                for i in range(num_pages):
                    page = reader.pages[i]
                    page_text = page.extract_text()
                    text += page_text + "\n"
        
            # Clean up text
            text = re.sub(r'\s+', ' ', text)
            
            # Split text into chunks
            start = 0
            while start < len(text):
                end = start + self.chunk_size
                if end > len(text):
                    end = len(text)
                else:
                    # Find the nearest sentence boundary
                    while end < len(text) and text[end] not in '.!?':
                        end += 1
                    if end < len(text):
                        end += 1  # Include the sentence ending punctuation
                
                chunk = text[start:end].strip()
                if chunk:
                    chunks.append(chunk)
                
                start = end - self.chunk_overlap
        
        except Exception as e:
            print(f"Error processing PDF: {e}")
            # Create a minimal sample text if PDF processing fails
            chunks = [
                "This is a sample college information document. It contains details about the college's programs, faculty, and facilities.",
                "The college offers various undergraduate and graduate programs across multiple departments.",
                "For navigation, ask me to take you to specific rooms like 'Take me to 414' or 'Where is 414'."
            ]
        
        return chunks
    
    def _create_embeddings(self):
        """Create embeddings for text chunks"""
        print("Creating embeddings...")
        try:
            embeddings = self.embedding_model.encode(self.text_chunks)
            return embeddings.astype('float32')
        except Exception as e:
            print(f"Error creating embeddings: {e}")
            return np.array([]).astype('float32')
    
    def _create_faiss_index(self):
        """Create FAISS index for similarity search"""
        if len(self.embeddings) == 0:
            print("No embeddings to create index from")
            return None
        
        dimension = self.embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(self.embeddings)
        index.add(self.embeddings)
        
        return index
    
    def retrieve_context(self, query, top_k=3):
        """Retrieve relevant context for the query"""
        if self.index is None or len(self.embeddings) == 0:
            return "No context available from the college information PDF."
        
        query_embedding = self.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        scores, indices = self.index.search(query_embedding, top_k)
        
        # Get the most relevant chunks
        context_chunks = [self.text_chunks[i] for i in indices[0] if i < len(self.text_chunks)]
        return " ".join(context_chunks)
    
    def generate_response(self, query, context):
        """Generate a response based on query and context"""
        # Prepare input for the model
        input_text = f"Context: {context}\n\nQuestion: {query}\n\nAnswer:"
        
        # Tokenize input
        inputs = self.tokenizer.encode(input_text, return_tensors='pt')
        
        # Generate response
        with torch.no_grad():
            outputs = self.chat_model.generate(
                inputs,
                max_length=inputs.shape[1] + 150,
                num_return_sequences=1,
                do_sample=True,
                temperature=0.7,
                top_k=50,
                top_p=0.95,
                pad_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode the response
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract just the answer part
        answer_start = response.find("Answer:") + len("Answer:")
        if answer_start > len("Answer:") - 1:
            answer = response[answer_start:].strip()
        else:
            answer = response[len(input_text):].strip()
        
        # Clean up the answer
        answer = answer.split("\n")[0]  # Take only the first line
        
        return answer if answer else "I couldn't find a specific answer to your question in the college information."