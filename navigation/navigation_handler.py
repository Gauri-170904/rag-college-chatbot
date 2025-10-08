import re
import threading
import time

class NavigationHandler:
    def __init__(self):
        # Define navigation keywords
        self.navigation_keywords = [
            "take me to", "go to", "navigate to", "show me", 
            "direct me to", "lead me to", "find room", "room number", "where is"
        ]

    def is_navigation_request(self, query):
        """Check if the query is a navigation request"""
        query_lower = query.lower()
        for keyword in self.navigation_keywords:
            if keyword in query_lower:
                return True
        return False

    def extract_room_number(self, query):
        """Extract room number from the query"""
        # Look for room numbers in the format of 2-4 digits
        room_pattern = r'\b\d{2,4}\b'
        matches = re.findall(room_pattern, query)
        if matches:
            return matches[0]
        return None

    def navigate_to_location(self, location):
        """Simulate navigation to a location"""
        # Just return a simple response for the chatbot to speak
        response = f"Okay, taking you to room number {location}."
        
        # Simulate navigation in a separate thread
        nav_thread = threading.Thread(target=self._simulate_navigation, args=(location,))
        nav_thread.start()
        
        return response

    def _simulate_navigation(self, location):
        """Simulate the navigation process"""
        print(f"Navigation simulation started for room {location}")
        
        # Simulate navigation steps
        steps = [
            "Initializing navigation system...",
            "Calculating optimal path...",
            "Path calculated, following navigation lights...",
            f"Approaching room {location}...",
            f"Arrived at room {location}. Navigation complete."
        ]
        
        for i, step in enumerate(steps):
            print(f"Navigation: {step}")
            time.sleep(2)  # Simulate time delay
        
        print(f"Navigation to room {location} completed successfully!")