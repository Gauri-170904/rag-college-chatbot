import os
import tkinter as tk
from tkinter import scrolledtext, messagebox
from utils import SpeechHandler, RAGEngine
from navigation import NavigationHandler
from config import PDF_PATH, CHUNK_SIZE, CHUNK_OVERLAP, RATE, VOLUME, NAVIGATION_KEYWORDS
import threading

class CollegeRAGChatbotGUI:
    def __init__(self):
        print("Initializing College RAG Chatbot GUI...")
        self.root = tk.Tk()
        self.root.title("College RAG Chatbot with Navigation")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize components
        print("Initializing speech handler...")
        self.speech_handler = SpeechHandler(rate=RATE, volume=VOLUME)
        print("Initializing RAG engine...")
        self.rag_engine = RAGEngine(
            pdf_path=PDF_PATH,
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP
        )
        print("Initializing navigation handler...")
        self.navigation_handler = NavigationHandler()
        
        # Create GUI elements
        print("Creating GUI elements...")
        self.create_widgets()
        
        # Bind key events
        self.root.bind('<Return>', self.on_enter_press)
        self.root.bind('<Shift_L>', self.on_shift_press)
        self.root.bind('<Shift_R>', self.on_shift_press)
        
        # Welcome message
        self.display_message("Hello! I am your college information and navigation assistant. Press Enter to speak to me, and press Shift to exit.", "Bot")
        print("GUI initialization complete!")
    
    def create_widgets(self):
        # Title label
        title_label = tk.Label(
            self.root, 
            text="College RAG Chatbot with Navigation", 
            font=("Arial", 20, "bold"), 
            bg="#4a7abc", 
            fg="white",
            pady=10
        )
        title_label.pack(fill=tk.X)
        
        # Chat history
        self.chat_history = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            state='disabled',
            font=("Arial", 12),
            bg="white",
            height=25
        )
        self.chat_history.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Buttons frame
        button_frame = tk.Frame(self.root, bg="#f0f0f0")
        button_frame.pack(pady=10)
        
        # Speak button
        self.speak_button = tk.Button(
            button_frame,
            text="Press Enter to Speak",
            command=self.speak_button_click,
            font=("Arial", 12),
            bg="#4CAF50",
            fg="white",
            padx=20,
            pady=10
        )
        self.speak_button.pack(side=tk.LEFT, padx=5)
        
        # Exit button
        self.exit_button = tk.Button(
            button_frame,
            text="Press Shift to Exit",
            command=self.exit_program,
            font=("Arial", 12),
            bg="#f44336",
            fg="white",
            padx=20,
            pady=10
        )
        self.exit_button.pack(side=tk.LEFT, padx=5)
        
        # Instructions
        instructions = tk.Label(
            self.root,
            text="Instructions: Press Enter or click 'Speak' to ask a question. Press Shift or click 'Exit' to quit.",
            font=("Arial", 10),
            bg="#f0f0f0",
            fg="#555"
        )
        instructions.pack(pady=(0, 10))
    
    def display_message(self, message, sender):
        """Display a message in the chat history"""
        self.chat_history.config(state='normal')
        self.chat_history.insert(tk.END, f"{sender}: {message}\n\n")
        self.chat_history.config(state='disabled')
        self.chat_history.yview(tk.END)  # Auto-scroll to the end
    
    def speak_button_click(self):
        """Handle speak button click"""
        self.speak_to_chatbot()
    
    def speak_to_chatbot(self):
        """Handle the process of speaking to the chatbot"""
        self.display_message("Listening... Please speak your question.", "System")
        
        # Listen for user input
        user_input = self.speech_handler.listen()
        
        if user_input is None:
            self.display_message("Could not understand your speech. Please try again.", "Bot")
            return
        
        self.display_message(user_input, "You")
        
        # Check for exit command
        if "quit" in user_input.lower() or "exit" in user_input.lower():
            self.exit_program()
            return
        
        # Check if it's a navigation request
        if self.navigation_handler.is_navigation_request(user_input):
            # Extract room number or location
            room_number = self.navigation_handler.extract_room_number(user_input)
            if room_number:
                # Handle navigation request
                response = self.navigation_handler.navigate_to_location(room_number)
                self.speech_handler.speak(response)
                self.display_message(response, "Bot")
            else:
                # If no room number found, prompt for clarification
                response = "I heard a navigation request but couldn't identify the specific room number. Could you please specify a room number?"
                self.speech_handler.speak(response)
                self.display_message(response, "Bot")
        else:
            # Handle regular RAG query
            # Retrieve relevant context from PDF
            context = self.rag_engine.retrieve_context(user_input)
            
            # Generate response
            response = self.rag_engine.generate_response(user_input, context)
            
            # Speak the response
            self.speech_handler.speak(response)
            
            # Display the response
            self.display_message(response, "Bot")
    
    def on_enter_press(self, event):
        """Handle Enter key press"""
        self.speak_to_chatbot()
    
    def on_shift_press(self, event):
        """Handle Shift key press"""
        self.exit_program()
    
    def exit_program(self):
        """Exit the program"""
        self.display_message("Thank you for using the college information and navigation assistant. Goodbye!", "Bot")
        self.speech_handler.speak("Thank you for using the college information and navigation assistant. Goodbye!")
        self.root.after(2000, self.root.destroy)  # Close after 2 seconds
    
    def run(self):
        """Start the GUI application"""
        print("Starting GUI application...")
        self.root.mainloop()

if __name__ == "__main__":
    print("Starting College RAG Chatbot...")
    
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Create a sample PDF if one doesn't exist
    if not os.path.exists(PDF_PATH):
        print(f"PDF file not found at {PDF_PATH}. Creating a sample PDF.")
        import io
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        c.drawString(100, 750, "College Information")
        c.drawString(100, 730, "This is a sample college information document.")
        c.drawString(100, 710, "It contains details about the college's programs, faculty, and facilities.")
        c.drawString(100, 690, "You can ask questions about admission, courses, campus life, etc.")
        c.drawString(100, 670, "For navigation, ask me to take you to specific rooms like 'Take me to 414' or 'Where is 414'.")
        c.save()
        
        # Write the PDF to file
        with open(PDF_PATH, 'wb') as f:
            f.write(buffer.getvalue())
        print(f"Sample PDF created at {PDF_PATH}")
    
    # Initialize and run the chatbot GUI
    print("Initializing chatbot...")
    chatbot = CollegeRAGChatbotGUI()
    print("Running chatbot...")
    chatbot.run()