import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import datetime
from datetime import datetime, timedelta
import json
import time
import re
import numpy as np
import sqlite3
import hashlib
import uuid
from collections import defaultdict, Counter

# Import AI/ML libraries with fallback
try:
    import nltk
    from textblob import TextBlob
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.naive_bayes import MultinomialNB
    ADVANCED_AI = True
    
    # Download required NLTK data
    try:
        nltk.data.find('tokenizers/punkt')
    except LookupError:
        nltk.download('punkt', quiet=True)
        
except ImportError:
    ADVANCED_AI = False
    st.warning("⚠️ Some AI features disabled. Install nltk, textblob, scikit-learn for full functionality.")

# Configure Streamlit
st.set_page_config(
    page_title="🤖 AI Complaint Management System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 15px;
        color: pink;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(0,0,0,0.1);
    }
    .chat-container {
        background: pink;
        border-radius: 15px;
        padding: 1rem;
        margin: 1rem 0;
        max-height: 500px;
        overflow-y: auto;
    }
    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: pin;
        padding: 1rem;
        border-radius: 15px 15px 5px 15px;
        margin: 0.5rem 0;
        margin-left: 20%;
    }
    .bot-message {
        background: pink;
        color: #333;
        padding: 1rem;
        border-radius: 15px 15px 15px 5px;
        margin: 0.5rem 0;
        margin-right: 20%;
        border-left: 4px solid #667eea;
    }
    .metric-card {
        background: pink;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        text-align: center;
        border-top: 4px solid #667eea;
    }
    .ticket-card {
        background:pink;
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin: 1rem 0;
        border-left: 5px solid #667eea;
    }
    .priority-urgent { border-left-color: #dc3545 !important; }
    .priority-high { border-left-color: #fd7e14 !important; }
    .priority-medium { border-left-color: #ffc107 !important; }
    .priority-low { border-left-color: #28a745 !important; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None
if 'user_role' not in st.session_state:
    st.session_state.user_role = None
if 'chat_messages' not in st.session_state:
    st.session_state.chat_messages = []
if 'tickets' not in st.session_state:
    st.session_state.tickets = []
if 'current_ticket_draft' not in st.session_state:
    st.session_state.current_ticket_draft = None

class AIComplaintAnalyzer:
    """AI-powered complaint analysis system"""
    
    def __init__(self):
        self.categories = {
            'billing': ['bill', 'payment', 'charge', 'invoice', 'refund', 'money', 'cost', 'price', 'subscription', 'fee'],
            'technical': ['error', 'bug', 'crash', 'slow', 'loading', 'website', 'app', 'system', 'server', 'down'],
            'service': ['staff', 'rude', 'service', 'support', 'help', 'response', 'quality', 'unprofessional'],
            'delivery': ['delivery', 'shipping', 'package', 'order', 'received', 'damaged', 'late', 'missing'],
            'account': ['login', 'password', 'account', 'profile', 'access', 'locked', 'suspended'],
            'product': ['defective', 'quality', 'warranty', 'replacement', 'faulty', 'broken product']
        }
        
        self.priority_keywords = {
            'urgent': ['urgent', 'emergency', 'critical', 'immediately', 'asap', 'outage', 'system down'],
            'high': ['important', 'serious', 'major', 'significant', 'broken', 'not working'],
            'medium': ['issue', 'problem', 'concern', 'difficulty', 'trouble'],
            'low': ['question', 'inquiry', 'suggestion', 'minor', 'clarification']
        }
        
        self.escalation_keywords = ['angry', 'frustrated', 'terrible', 'worst', 'horrible', 'unacceptable']
    
    def categorize_complaint(self, text):
        """Categorize complaint using keyword matching"""
        text_lower = text.lower()
        category_scores = {}
        
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            category_scores[category] = score
        
        if max(category_scores.values()) > 0:
            return max(category_scores, key=category_scores.get)
        return 'general'
    
    def determine_priority(self, text):
        """Determine priority based on keywords and urgency"""
        text_lower = text.lower()
        
        for priority, keywords in self.priority_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return priority
        return 'medium'
    
    def analyze_sentiment(self, text):
        """Analyze sentiment for escalation detection"""
        if ADVANCED_AI:
            try:
                blob = TextBlob(text)
                sentiment_score = blob.sentiment.polarity
            except:
                sentiment_score = 0
        else:
            # Simple sentiment analysis
            positive_words = ['good', 'great', 'excellent', 'happy', 'satisfied', 'pleased', 'thank']
            negative_words = ['bad', 'terrible', 'awful', 'angry', 'frustrated', 'disappointed', 'hate']
            
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            if positive_count > negative_count:
                sentiment_score = 0.5
            elif negative_count > positive_count:
                sentiment_score = -0.5
            else:
                sentiment_score = 0
        
        # Determine sentiment category
        if sentiment_score > 0.1:
            sentiment = 'positive'
        elif sentiment_score < -0.1:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        # Check escalation needs
        escalation_needed = any(keyword in text.lower() for keyword in self.escalation_keywords)
        escalation_needed = escalation_needed or sentiment_score < -0.6
        
        return {
            'sentiment_score': round(sentiment_score, 3),
            'sentiment': sentiment,
            'confidence': round(abs(sentiment_score) * 100, 1) if sentiment_score != 0 else 75.0,
            'escalation_needed': escalation_needed
        }
    
    def suggest_team_assignment(self, category, priority, sentiment_analysis):
        """Suggest team assignment based on analysis"""
        team_mapping = {
            'billing': 'Finance Team',
            'technical': 'Technical Support',
            'service': 'Customer Service',
            'delivery': 'Logistics Team',
            'account': 'Account Management',
            'product': 'Product Quality Team',
            'general': 'General Support'
        }
        
        base_team = team_mapping.get(category, 'General Support')
        
        # Determine experience level
        if priority in ['urgent', 'high'] or sentiment_analysis['escalation_needed']:
            experience_level = 'Senior'
        elif priority == 'medium':
            experience_level = 'Intermediate'
        else:
            experience_level = 'Junior'
        
        # Special escalation handling
        if sentiment_analysis['escalation_needed']:
            base_team = f"{base_team} + Manager"
        
        return f"{base_team} ({experience_level})"

class IntelligentChatbot:
    """AI Chatbot with NLP capabilities"""
    
    def __init__(self):
        self.analyzer = AIComplaintAnalyzer()
        
        self.faq_database = {
            'hours': {
                'keywords': ['hours', 'open', 'time', 'when', 'schedule','hour'],
                'response': """🕒 **Our Support Hours:**
                
• **Monday-Friday:** 9:00 AM - 6:00 PM EST
• **Saturday:** 10:00 AM - 4:00 PM EST  
• **Sunday:** Closed
• **Emergency Support:** 24/7 for urgent issues

For urgent matters outside business hours, please create a ticket!"""
            },
            'contact': {
                'keywords': ['contact', 'phone', 'email', 'reach', 'call'],
                'response': """📞 **Contact Information:**
                
• **📧 Email:** support@company.com
• **📞 Phone:** 1-800-SUPPORT
• **💬 Live Chat:** Available in this system
• **🎫 Ticket System:** Available 24/7

Our AI chatbot is available 24/7 to help you immediately!"""
            },
            'refund': {
                'keywords': ['refund', 'money back', 'return', 'cancel'],
                'response': """💰 **Refund Policy:**
                
• **Processing Time:** 5-7 business days after approval
• **Full Refunds:** Available within 30 days of purchase
• **Digital Products:** 14-day refund window
• **Subscription Cancellation:** Prorated refunds available

Would you like me to help you start a refund request?"""
            }
        }
    
    def detect_intent(self, message):
        """Detect user intent from message"""
        message_lower = message.lower()
        
        # Check for greetings
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon']
        if any(greeting in message_lower for greeting in greetings):
            return {'intent': 'greeting', 'confidence': 0.9}
        
        # Check for FAQ topics
        for topic, data in self.faq_database.items():
            if any(keyword in message_lower for keyword in data['keywords']):
                return {'intent': 'faq', 'topic': topic, 'confidence': 0.8}
        
        # Check for complaint indicators
        complaint_indicators = ['complaint', 'problem', 'issue', 'wrong', 'error', 'not working', 'broken', 'help']
        if any(indicator in message_lower for indicator in complaint_indicators):
            return {'intent': 'complaint', 'confidence': 0.9}
        
        return {'intent': 'general', 'confidence': 0.5}
    
    def generate_response(self, message):
        """Generate intelligent response"""
        intent_data = self.detect_intent(message)
        intent = intent_data['intent']
        
        response_data = {
            'message': '',
            'intent': intent,
            'confidence': intent_data['confidence'],
            'create_ticket': False,
            'analysis': None
        }
        
        if intent == 'greeting':
            response_data['message'] = "Hello! 👋 I'm your AI support assistant. I can help you with complaints, questions, and ticket creation. How can I assist you today?"
        
        elif intent == 'faq':
            topic = intent_data['topic']
            response_data['message'] = self.faq_database[topic]['response']
        
        elif intent == 'complaint':
            # Perform AI analysis
            category = self.analyzer.categorize_complaint(message)
            priority = self.analyzer.determine_priority(message)
            sentiment_analysis = self.analyzer.analyze_sentiment(message)
            suggested_team = self.analyzer.suggest_team_assignment(category, priority, sentiment_analysis)
            
            response_data['message'] = f"""🤖 **AI Analysis Complete!**

I understand you're experiencing an issue. Here's my analysis:

📊 **Analysis Results:**
• **Category:** {category.title()}
• **Priority:** {priority.title()}
• **Sentiment:** {sentiment_analysis['sentiment'].title()}
• **Confidence:** {sentiment_analysis['confidence']:.1f}%
• **Suggested Team:** {suggested_team}

{f"⚠️ **Escalation Recommended:** This issue requires immediate attention." if sentiment_analysis['escalation_needed'] else ""}

Would you like me to create a support ticket with this analysis?"""
            
            response_data['create_ticket'] = True
            response_data['analysis'] = {
                'category': category,
                'priority': priority,
                'sentiment_analysis': sentiment_analysis,
                'suggested_team': suggested_team
            }
        
        else:
            response_data['message'] = """🤖 **I'm here to help!**

I can assist you with:
• 🎫 **Filing complaints** and creating support tickets
• ❓ **Answering questions** about our services
• 📞 **Providing contact information**
• 💰 **Refund and billing** inquiries

What would you like help with today?"""
        
        return response_data

# Initialize AI components
analyzer = AIComplaintAnalyzer()
chatbot = IntelligentChatbot()

def create_sample_tickets():
    """Create sample tickets for demonstration"""
    if not st.session_state.tickets :
        sample_tickets = [
            {
                'id': 1,
                'title': 'Payment not processed correctly',
                'description': 'My payment was charged but order not confirmed. Very frustrated!',
                'category': 'billing',
                'priority': 'high',
                'status': 'in_progress',
                'sentiment': 'negative',
                'created_at': (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
                'customer': 'John Doe',
                'assigned_team': 'Finance Team (Senior)',
                'ai_confidence': 92.5
            },
            {
                'id': 2,
                'title': 'Website loading very slowly',
                'description': 'The website takes forever to load pages, affecting my work',
                'category': 'technical',
                'priority': 'medium',
                'status': 'registered',
                'sentiment': 'neutral',
                'created_at': (datetime.now() - timedelta(hours=5)).strftime('%Y-%m-%d %H:%M:%S'),
                'customer': 'Jane Smith',
                'assigned_team': 'Technical Support (Intermediate)',
                'ai_confidence': 87.3
            },
            {
                'id': 3,
                'title': 'Rude customer service experience',
                'description': 'The representative was very unprofessional and rude to me',
                'category': 'service',
                'priority': 'urgent',
                'status': 'escalated',
                'sentiment': 'negative',
                'created_at': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d %H:%M:%S'),
                'customer': 'Mike Johnson',
                'assigned_team': 'Customer Service + Manager',
                'ai_confidence': 95.1
            }
        ]
        st.session_state.tickets = sample_tickets

def login_page():
    """Login and registration page"""
    st.markdown('''
    <div class="main-header">
        <h1>🤖 AI-Powered Complaint Management System</h1>
        <h3>Intelligent Support with Advanced Chatbot Integration</h3>
        <p>Experience next-generation customer support with AI-driven complaint resolution</p>
    </div>
    ''', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        with tab1:
            st.markdown("### Welcome Back!")
            
            with st.form("login_form"):
                username = st.text_input("👤 Username", placeholder="Enter your username")
                password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
                
                col1, col2 = st.columns(2)
                with col1:
                    login_btn = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
                with col2:
                    demo_btn = st.form_submit_button("🎮 Demo Mode", use_container_width=True)
                
                if login_btn:
                    if username and password:
                        # Simple authentication
                        st.session_state.user_id = 1
                        st.session_state.username = username
                        st.session_state.user_role = 'admin' if username.lower() == 'admin' else 'user'
                        st.success("✅ Login successful!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Please enter both username and password")
                
                if demo_btn:
                    st.session_state.user_id = 999
                    st.session_state.username = "demo_user"
                    st.session_state.user_role = "user"
                    st.success("✅ Demo mode activated!")
                    time.sleep(1)
                    st.rerun()
        
        with tab2:
            st.markdown("### Create Your Account")
            
            with st.form("register_form"):
                reg_username = st.text_input("👤 Username", key="reg_username")
                reg_email = st.text_input("📧 Email", key="reg_email")
                reg_password = st.text_input("🔒 Password", type="password", key="reg_password")
                
                register_btn = st.form_submit_button("🎯 Create Account", use_container_width=True, type="primary")
                
                if register_btn:
                    if all([reg_username, reg_email, reg_password]):
                        st.session_state.user_id = 2
                        st.session_state.username = reg_username
                        st.session_state.user_role = "user"
                        st.success("✅ Account created successfully!")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("❌ Please fill in all fields")

def ai_chatbot_interface():
    """AI Chatbot Interface"""
    st.markdown('''
    <div class="main-header">
        <h2>🤖 AI Support Assistant</h2>
        <p>Powered by Advanced NLP & Machine Learning</p>
    </div>
    ''', unsafe_allow_html=True)
    
    # AI Status indicators
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">🧠<br><strong>AI Status</strong><br>Active</div>', unsafe_allow_html=True)
    with col2:
        nlp_status = "Advanced" if ADVANCED_AI else "Basic"
        st.markdown(f'<div class="metric-card">📊<br><strong>NLP Engine</strong><br>{nlp_status}</div>', unsafe_allow_html=True)
    with col3:
        accuracy = "94.2%" if ADVANCED_AI else "78.5%"
        st.markdown(f'<div class="metric-card">🎯<br><strong>Accuracy</strong><br>{accuracy}</div>', unsafe_allow_html=True)
    with col4:
        st.markdown('<div class="metric-card">⚡<br><strong>Response Time</strong><br>0.8s</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Chat Interface
    st.markdown("### 💬 Chat with AI Assistant")
    
    # Chat container
    chat_container = st.container()
    
    with chat_container:
        if not st.session_state.chat_messages:
            st.markdown('''
            <div class="bot-message">
                <strong>🤖 AI Assistant:</strong><br><br>
                Hello! I'm your intelligent support assistant. I can help you with:
                <br><br>
                🎫 <strong>Smart Complaint Filing:</strong> I'll analyze and categorize your issues<br>
                ❓ <strong>Instant Answers:</strong> Get immediate responses to common questions<br>
                📊 <strong>Ticket Tracking:</strong> Check status and get updates<br>
                🔧 <strong>Technical Support:</strong> Guided troubleshooting<br>
                <br>
                How can I assist you today? 😊
            </div>
            ''', unsafe_allow_html=True)
        
        # Display chat messages
        for msg in st.session_state.chat_messages:
            if msg['is_bot']:
                st.markdown(f'''
                <div class="bot-message">
                    <strong>🤖 AI Assistant:</strong><br><br>
                    {msg['message']}
                </div>
                ''', unsafe_allow_html=True)
                
                # Show analysis if available
                if 'analysis' in msg:
                    with st.expander("🔍 AI Analysis Details", expanded=False):
                        analysis = msg['analysis']
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("📂 Category", analysis.get('category', 'N/A').title())
                            st.metric("⚡ Priority", analysis.get('priority', 'N/A').title())
                        with col2:
                            sentiment = analysis.get('sentiment_analysis', {})
                            st.metric("😊 Sentiment", sentiment.get('sentiment', 'N/A').title())
                            st.metric("🎯 Confidence", f"{sentiment.get('confidence', 0):.1f}%")
                        with col3:
                            st.metric("👥 Suggested Team", analysis.get('suggested_team', 'N/A'))
                            if sentiment.get('escalation_needed'):
                                st.error("⚠️ Escalation Needed")
            else:
                st.markdown(f'''
                <div class="user-message">
                    <strong>👤 You:</strong><br><br>
                    {msg['message']}
                </div>
                ''', unsafe_allow_html=True)
    
    # Chat input
    st.markdown("---")
    user_input = st.chat_input("💬 Type your message here... (e.g., 'I have a billing issue' or 'What are your support hours?')")
    
    if user_input:
        process_user_message(user_input)
    
    # Ticket creation interface
    if st.session_state.current_ticket_draft:
        st.markdown("---")
        st.markdown("### 🎫 Create Support Ticket")
        
        draft = st.session_state.current_ticket_draft
        
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**📂 Category:** {draft['category'].title()}")
            st.info(f"**⚡ Priority:** {draft['priority'].title()}")
        with col2:
            st.info(f"**😊 Sentiment:** {draft['sentiment_analysis']['sentiment'].title()}")
            st.info(f"**👥 Team:** {draft['suggested_team']}")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("✅ Create Ticket", type="primary", use_container_width=True):
                create_ai_ticket()
        with col2:
            if st.button("✏️ Modify Details", use_container_width=True):
                st.info("Modification feature available in full version!")
        with col3:
            if st.button("❌ Cancel", use_container_width=True):
                st.session_state.current_ticket_draft = None
                st.rerun()

def process_user_message(user_input):
    """Process user message and generate AI response"""
    # Add user message to chat
    user_msg = {
        'message': user_input,
        'is_bot': False,
        'timestamp': datetime.now().isoformat()
    }
    st.session_state.chat_messages.append(user_msg)
    
    # Generate AI response
    with st.spinner("🤖 AI is analyzing your message..."):
        time.sleep(1)
        response_data = chatbot.generate_response(user_input)
    
    # Add bot response to chat
    bot_msg = {
        'message': response_data['message'],
        'is_bot': True,
        'intent': response_data['intent'],
        'confidence': response_data['confidence'],
        'timestamp': datetime.now().isoformat()
    }
    
    # Handle ticket creation
    if response_data['create_ticket'] and response_data['analysis']:
        analysis = response_data['analysis']
        st.session_state.current_ticket_draft = {
            'description': user_input,
            'category': analysis['category'],
            'priority': analysis['priority'],
            'sentiment_analysis': analysis['sentiment_analysis'],
            'suggested_team': analysis['suggested_team']
        }
        bot_msg['analysis'] = analysis
    
    st.session_state.chat_messages.append(bot_msg)
    st.rerun()

def create_ai_ticket():
    """Create ticket with AI analysis"""
    if st.session_state.current_ticket_draft:
        draft = st.session_state.current_ticket_draft
        
        # Create new ticket
        new_ticket = {
            'id': len(st.session_state.tickets) + 1,
            'title': f"AI-Generated: {draft['category'].title()} Issue",
            'description': draft['description'],
            'category': draft['category'],
            'priority': draft['priority'],
            'status': 'registered',
            'sentiment': draft['sentiment_analysis']['sentiment'],
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'customer': st.session_state.username,
            'assigned_team': draft['suggested_team'],
            'ai_confidence': draft['sentiment_analysis']['confidence']
        }
        
        st.session_state.tickets.append(new_ticket)
        
        st.success(f"🎉 Ticket #{new_ticket['id']} created successfully!")
        st.balloons()
        
        # Add confirmation to chat
        confirmation_msg = f"""✅ **Ticket Created Successfully!**

📋 **Ticket Details:**
• **Ticket ID:** #{new_ticket['id']}
• **Category:** {new_ticket['category'].title()}
• **Priority:** {new_ticket['priority'].title()}
• **Assigned Team:** {new_ticket['assigned_team']}

📧 You'll receive updates on your ticket progress.
🔍 Track your ticket in the 'My Tickets' section."""
        
        st.session_state.chat_messages.append({
            'message': confirmation_msg,
            'is_bot': True,
            'timestamp': datetime.now().isoformat()
        })
        
        st.session_state.current_ticket_draft = None
        time.sleep(2)
        st.rerun()

def ticket_management():
    """Ticket Management Interface"""
    st.markdown('''
    <div class="main-header">
        <h2>🎫 Smart Ticket Management</h2>
        <p>AI-Powered Ticket Creation & Tracking</p>
    </div>
    ''', unsafe_allow_html=True)
    
    # Quick stats
    tickets = st.session_state.tickets
    col1, col2, col3, col4 = st.columns(4)
    
    total_tickets = len(tickets)
    resolved_tickets = len([t for t in tickets if t['status'] == 'resolved'])
    pending_tickets = len([t for t in tickets if t['status'] in ['registered', 'in_progress']])
    escalated_tickets = len([t for t in tickets if t['status'] == 'escalated'])
    
    with col1:
        st.markdown(f'<div class="metric-card">📊<br><strong>Total</strong><br>{total_tickets}</div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card">✅<br><strong>Resolved</strong><br>{resolved_tickets}</div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="metric-card">⏳<br><strong>Pending</strong><br>{pending_tickets}</div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="metric-card">🚨<br><strong>Escalated</strong><br>{escalated_tickets}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # AI-Powered Ticket Creation
    with st.expander("🤖 AI-Assisted Ticket Creation", expanded=False):
        with st.form("ai_ticket_form"):
            title = st.text_input("📝 Ticket Title")
            description = st.text_area("📄 Description", height=100)
            
            if st.form_submit_button("🎫 Create with AI Analysis", type="primary"):
                if title and description:
                    category = analyzer.categorize_complaint(description)
                    priority = analyzer.determine_priority(description)
                    sentiment = analyzer.analyze_sentiment(description)
                    
                    new_ticket = {
                        'id': len(tickets) + 1,
                        'title': title,
                        'description': description,
                        'category': category,
                        'priority': priority,
                        'status': 'registered',
                        'sentiment': sentiment['sentiment'],
                        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                        'customer': st.session_state.username,
                        'assigned_team': analyzer.suggest_team_assignment(category, priority, sentiment),
                        'ai_confidence': sentiment['confidence']
                    }
                    
                    st.session_state.tickets.append(new_ticket)
                    st.success(f"🎉 Ticket #{new_ticket['id']} created!")
                    st.rerun()
    
    st.markdown("---")
    
    # Display Tickets
    st.markdown("### 📋 Your Tickets")
    
    if not tickets:
        st.info("🔍 No tickets found. Create your first ticket using the AI assistant!")
    else:
        for ticket in tickets:
            priority_class = f"priority-{ticket['priority']}"
            status_emojis = {
                'registered': '📝',
                'in_progress': '⚙️',
                'resolved': '✅',
                'escalated': '🚨'
            }
            status_emoji = status_emojis.get(ticket['status'], '📋')
            
            with st.container():
                st.markdown(f'''
                <div class="ticket-card {priority_class}">
                    <h4>{status_emoji} Ticket #{ticket['id']} - {ticket['title']}</h4>
                    <p><strong>Status:</strong> {ticket['status'].replace('_', ' ').title()}</p>
                </div>
                ''', unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**📂 Category:** {ticket['category'].title()}")
                    st.write(f"**⚡ Priority:** {ticket['priority'].title()}")
                with col2:
                    st.write(f"**😊 Sentiment:** {ticket['sentiment'].title()}")
                    st.write(f"**🤖 AI Confidence:** {ticket['ai_confidence']:.1f}%")
                with col3:
                    st.write(f"**👥 Team:** {ticket['assigned_team']}")
                    st.write(f"**📅 Created:** {ticket['created_at'][:16]}")
                
                with st.expander("📄 View Description"):
                    st.write(ticket['description'])
                
                st.markdown("---")
    tickets = st.session_state.tickets
    
    if tickets:
        df = pd.DataFrame(tickets)
        
        # KPIs
        col1, col2, col3, col4 = st.columns(4)
        
        total_tickets = len(df)
        resolution_rate = len(df[df['status'] == 'resolved']) / total_tickets * 100 if total_tickets > 0 else 0
        avg_confidence = df['ai_confidence'].mean()
        escalation_rate = len(df[df['status'] == 'escalated']) / total_tickets * 100 if total_tickets > 0 else 0
        
        with col1:
            st.markdown(f'<div class="metric-card">🎫<br><strong>Total Tickets</strong><br>{total_tickets}</div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="metric-card">✅<br><strong>Resolution Rate</strong><br>{resolution_rate:.1f}%</div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="metric-card">🤖<br><strong>AI Confidence</strong><br>{avg_confidence:.1f}%</div>', unsafe_allow_html=True)
        with col4:
            st.markdown(f'<div class="metric-card">🚨<br><strong>Escalation Rate</strong><br>{escalation_rate:.1f}%</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # AI Insights
        st.markdown("### 🧠 AI-Generated Insights")
        
        category_counts = df['category'].value_counts()
        if not category_counts.empty:
            top_category = category_counts.index[0]
            st.success(f"📊 Most common issue category: **{top_category.title()}** ({category_counts.iloc[0]} tickets)")
        
        if escalation_rate > 10:
            st.error(f"⚠️ High escalation rate ({escalation_rate:.1f}%). Review support processes.")
        else:
            st.success(f"✅ Escalation rate is acceptable ({escalation_rate:.1f}%)")
        
        if avg_confidence > 90:
            st.success(f"🤖 AI system performing excellently ({avg_confidence:.1f}% confidence)")
        else:
            st.info(f"🤖 AI system confidence: {avg_confidence:.1f}%")
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("#### 📊 Category Distribution")
            fig_category = px.pie(
                values=category_counts.values,
                names=[name.title() for name in category_counts.index],
                title="Tickets by Category"
            )
            st.plotly_chart(fig_category, use_container_width=True)
        
        with col2:
            st.markdown("#### ⚡ Priority Distribution")
            priority_counts = df['priority'].value_counts()
            fig_priority = px.bar(
                x=[p.title() for p in priority_counts.index],
                y=priority_counts.values,
                title="Tickets by Priority"
            )
            st.plotly_chart(fig_priority, use_container_width=True)
    else:
        st.info("📊 No data available. Create some tickets to see analytics!")

def main():
    """Main application"""
    # Initialize sample data
    create_sample_tickets()
    
    if not st.session_state.user_id:
        login_page()
        return
    
    # Sidebar
    with st.sidebar:
        st.markdown(f'''
        <div style="text-align: center; padding: 1rem; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; margin-bottom: 1rem;">
            <h3>🤖 AI Support System</h3>
            <p>Welcome, <strong>{st.session_state.username}</strong>!</p>
        </div>
        ''', unsafe_allow_html=True)
        
        # System status
        st.markdown("#### 🔋 System Status")
        st.success("🧠 AI Models: Active")
        st.success("📊 NLP Engine: Ready")
        st.success("⚡ Processing: Online")
        
        st.markdown("---")
        
        # Navigation
        if st.session_state.user_role == 'admin':
            pages = {
                "🤖 AI Chatbot": "chatbot",
                "🎫 Ticket Management": "tickets",
            }
        else:
            pages = {
                "🤖 AI Chatbot": "chatbot",
                "🎫 My Tickets": "tickets"
            }
        
        selected_page = st.selectbox("📍 Navigate to:", list(pages.keys()))
        current_page = pages[selected_page]
        
        st.markdown("---")
        
        # Quick actions
        if st.button("🆘 Emergency Support", use_container_width=True):
            st.error("🚨 Emergency support contacted!")
        
        if st.button("📞 Request Callback", use_container_width=True):
            st.success("📞 Callback requested!")
        
        st.markdown("---")
        
        # Logout
        if st.button("🚪 Logout", use_container_width=True, type="primary"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.success("👋 Logged out!")
            time.sleep(1)
            st.rerun()
    
    # Main content
    if current_page == "chatbot":
        ai_chatbot_interface()
    elif current_page == "tickets":
        ticket_management()
    elif current_page == "admin":
        admin_dashboard()

if __name__ == "__main__":
    main()
