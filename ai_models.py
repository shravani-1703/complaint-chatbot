import re
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import numpy as np
from datetime import datetime, timedelta

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

class ComplaintAnalyzer:
    def __init__(self):
        # Predefined categories and their keywords
        self.categories = {
            'billing': ['bill', 'payment', 'charge', 'invoice', 'refund', 'money', 'cost', 'price'],
            'technical': ['error', 'bug', 'crash', 'slow', 'loading', 'website', 'app', 'system'],
            'service': ['staff', 'rude', 'service', 'support', 'help', 'response', 'quality'],
            'delivery': ['delivery', 'shipping', 'package', 'order', 'received', 'damaged'],
            'account': ['login', 'password', 'account', 'profile', 'access', 'locked']
        }
        
        # Priority keywords
        self.priority_keywords = {
            'urgent': ['urgent', 'emergency', 'critical', 'immediately', 'asap', 'outage'],
            'high': ['important', 'serious', 'major', 'significant', 'broken'],
            'medium': ['issue', 'problem', 'concern', 'difficulty'],
            'low': ['question', 'inquiry', 'suggestion', 'minor']
        }
        
        # Escalation keywords for priority determination
        self.escalation_keywords = ['angry', 'frustrated', 'terrible', 'worst', 'horrible', 'unacceptable']
    
    def categorize_complaint(self, text):
        """Categorize complaint using keyword matching and NLP"""
        text_lower = text.lower()
        category_scores = {}
        
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            category_scores[category] = score
        
        # Return category with highest score, default to 'general'
        if max(category_scores.values()) > 0:
            return max(category_scores, key=category_scores.get)
        return 'general'
    
    def determine_priority(self, text):
        """Determine priority based on keywords and urgency indicators"""
        text_lower = text.lower()
        
        # Check for escalation keywords that indicate high priority
        if any(keyword in text_lower for keyword in self.escalation_keywords):
            return 'urgent'
        
        # Check for priority keywords
        if any(keyword in text_lower for keyword in self.priority_keywords['urgent']):
            return 'urgent'
        elif any(keyword in text_lower for keyword in self.priority_keywords['high']):
            return 'high'
        elif any(keyword in text_lower for keyword in self.priority_keywords['medium']):
            return 'medium'
        else:
            return 'low'
    
    def analyze_complaint(self, text):
        """Analyze complaint and return category, priority, and escalation status"""
        category = self.categorize_complaint(text)
        priority = self.determine_priority(text)
        
        # Check if escalation is needed based on keywords
        escalation_needed = any(keyword in text.lower() for keyword in self.escalation_keywords)
        
        return {
            'category': category,
            'priority': priority,
            'escalation_needed': escalation_needed,
            'confidence': 85.0  # Default confidence score
        }
    
    def suggest_assignment(self, category, priority, escalation_needed=False):
        """Suggest team assignment based on category and priority"""
        team_mapping = {
            'billing': 'Finance Team',
            'technical': 'Technical Support',
            'service': 'Customer Service',
            'delivery': 'Logistics Team',
            'account': 'Account Management',
            'general': 'General Support'
        }
        
        suggested_team = team_mapping.get(category, 'General Support')
        
        # For urgent/high priority or escalated cases, suggest senior team members
        if priority in ['urgent', 'high'] or escalation_needed:
            suggested_team += ' (Senior)'
        
        return suggested_team

class ChatbotNLP:
    def __init__(self):
        self.complaint_analyzer = ComplaintAnalyzer()
        
        # Common FAQ responses
        self.faq_responses = {
            'hours': "Our support hours are Monday-Friday 9AM-6PM, Saturday 10AM-4PM.",
            'contact': "You can reach us at support@company.com or call 1-800-SUPPORT.",
            'refund': "Refund requests are processed within 5-7 business days after approval.",
            'shipping': "Standard shipping takes 3-5 business days, express shipping 1-2 days.",
            'account': "To reset your password, click 'Forgot Password' on the login page."
        }
    
    def process_message(self, message):
        """Process user message and determine response"""
        message_lower = message.lower()
        
        # Check if it's a FAQ
        for keyword, response in self.faq_responses.items():
            if keyword in message_lower:
                return {
                    'type': 'faq',
                    'response': response,
                    'create_ticket': False
                }
        
        # Check if user wants to file a complaint
        complaint_indicators = ['complaint', 'problem', 'issue', 'wrong', 'error', 'not working']
        if any(indicator in message_lower for indicator in complaint_indicators):
            analysis = self.complaint_analyzer.analyze_complaint(message)
            return {
                'type': 'complaint',
                'response': "I understand you're experiencing an issue. Let me help you file a complaint ticket.",
                'create_ticket': True,
                'analysis': analysis
            }
        
        # Default response
        return {
            'type': 'general',
            'response': "I'm here to help! You can ask me about our services, file a complaint, or get support information.",
            'create_ticket': False
        }

# Initialize global instances
complaint_analyzer = ComplaintAnalyzer()
chatbot_nlp = ChatbotNLP()
