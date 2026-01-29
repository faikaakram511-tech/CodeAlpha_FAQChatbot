"""
FAQ Chatbot with Semantic Matching
Main Streamlit Application

Author: CodeAlpha Internship Project
Date: January 2026
"""

import streamlit as st
import json
import pandas as pd
from datetime import datetime
import time

# Import custom modules
from nlp_processor import TextPreprocessor
from matching_engine import MatchingEngine
from faq_manager import FAQManager

# Page configuration
st.set_page_config(
    page_title="FAQ Chatbot 🤖",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .confidence-high {
        color: #4CAF50;
        font-weight: bold;
    }
    .confidence-medium {
        color: #FF9800;
        font-weight: bold;
    }
    .confidence-low {
        color: #F44336;
        font-weight: bold;
    }
    .match-info {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-top: 0.5rem;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize all session state variables"""
    if 'messages' not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "👋 Hello! I'm your FAQ Assistant. Ask me anything from our knowledge base!"
        })
    
    if 'faq_manager' not in st.session_state:
        st.session_state.faq_manager = FAQManager()
    
    if 'preprocessor' not in st.session_state:
        st.session_state.preprocessor = TextPreprocessor()
    
    if 'matching_engine' not in st.session_state:
        st.session_state.matching_engine = MatchingEngine()
        # Load FAQs into matching engine
        faqs = st.session_state.faq_manager.get_all_faqs()
        if faqs:
            questions = [faq['question'] for faq in faqs]
            st.session_state.matching_engine.fit(questions)
    
    if 'show_details' not in st.session_state:
        st.session_state.show_details = True

# Initialize
init_session_state()

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Settings & FAQ Manager")
    
    # Statistics
    total_faqs = len(st.session_state.faq_manager.get_all_faqs())
    st.metric("📊 Total FAQs", total_faqs)
    
    st.markdown("---")
    
    # Settings
    st.markdown("### 🎛️ Display Settings")
    st.session_state.show_details = st.checkbox("Show Match Details", value=True)
    
    confidence_threshold = st.slider(
        "Confidence Threshold (%)",
        min_value=0,
        max_value=100,
        value=30,
        help="Minimum confidence score to accept a match"
    )
    
    st.markdown("---")
    
    # Add new FAQ
    st.markdown("### ➕ Add New FAQ")
    with st.form("add_faq_form"):
        new_question = st.text_input("Question", placeholder="Enter the question...")
        new_answer = st.text_area("Answer", placeholder="Enter the answer...")
        new_category = st.text_input("Category", placeholder="e.g., Account, Billing")
        
        submit_faq = st.form_submit_button("Add FAQ")
        
        if submit_faq:
            if new_question and new_answer:
                success = st.session_state.faq_manager.add_faq(
                    new_question, new_answer, new_category
                )
                if success:
                    st.success("✅ FAQ added successfully!")
                    # Refit matching engine
                    faqs = st.session_state.faq_manager.get_all_faqs()
                    questions = [faq['question'] for faq in faqs]
                    st.session_state.matching_engine.fit(questions)
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Failed to add FAQ")
            else:
                st.warning("⚠️ Please fill in both question and answer")
    
    st.markdown("---")
    
    # View FAQs
    st.markdown("### 📋 Existing FAQs")
    faqs = st.session_state.faq_manager.get_all_faqs()
    
    if faqs:
        # Search FAQs
        search_term = st.text_input("🔍 Search FAQs", placeholder="Type to search...")
        
        # Filter FAQs
        if search_term:
            filtered_faqs = [
                faq for faq in faqs 
                if search_term.lower() in faq['question'].lower() 
                or search_term.lower() in faq['answer'].lower()
            ]
        else:
            filtered_faqs = faqs
        
        st.markdown(f"*Showing {len(filtered_faqs)} of {len(faqs)} FAQs*")
        
        # Display FAQs in expander
        for idx, faq in enumerate(filtered_faqs[:10]):  # Show first 10
            with st.expander(f"❓ {faq['question'][:50]}..."):
                st.markdown(f"**Question:** {faq['question']}")
                st.markdown(f"**Answer:** {faq['answer']}")
                st.markdown(f"**Category:** {faq.get('category', 'N/A')}")
                
                # Delete button
                if st.button(f"🗑️ Delete", key=f"del_{faq['id']}"):
                    st.session_state.faq_manager.delete_faq(faq['id'])
                    st.success("Deleted!")
                    time.sleep(0.5)
                    st.rerun()
    else:
        st.info("No FAQs available. Add some to get started!")
    
    st.markdown("---")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant",
            "content": "👋 Chat cleared! How can I help you?"
        })
        st.rerun()

# Main content
st.markdown('<div class="main-header">🤖 FAQ Chatbot with Semantic Matching</div>', unsafe_allow_html=True)
st.markdown("---")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask me anything from our FAQ..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🔍 Searching for the best answer..."):
            # Get FAQs
            faqs = st.session_state.faq_manager.get_all_faqs()
            
            if not faqs:
                response = "😕 **No FAQs available yet!**\n\nPlease add some FAQs using the sidebar to get started."
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
            else:
                # Preprocess query
                processed_query = st.session_state.preprocessor.preprocess(prompt)
                
                # Get all FAQ questions
                questions = [faq['question'] for faq in faqs]
                
                # Find best match
                best_idx, scores = st.session_state.matching_engine.match(processed_query)
                
                # Get confidence score (0-100)
                confidence = scores['combined'] * 100
                
                # Prepare response based on confidence
                if confidence >= confidence_threshold:
                    matched_faq = faqs[best_idx]
                    
                    # Determine confidence level
                    if confidence >= 60:
                        conf_class = "confidence-high"
                        conf_emoji = "✅"
                        quality = "Excellent"
                    elif confidence >= 40:
                        conf_class = "confidence-medium"
                        conf_emoji = "🤔"
                        quality = "Good"
                    else:
                        conf_class = "confidence-low"
                        conf_emoji = "😐"
                        quality = "Fair"
                    
                    # Build response
                    response = f"{conf_emoji} **Based on your question, here's what I found:**\n\n"
                    response += f"{matched_faq['answer']}\n\n"
                    response += f"<span class='{conf_class}'>Confidence: {confidence:.1f}%</span> | Match Quality: {quality}"
                    
                    # Add detailed match info if enabled
                    if st.session_state.show_details:
                        response += "\n\n---\n"
                        response += "**🔍 Match Reasoning:**\n"
                        response += f"- TF-IDF Score: {scores['tfidf']*100:.1f}%\n"
                        response += f"- Semantic (SBERT) Score: {scores['sbert']*100:.1f}%\n"
                        response += f"- Fuzzy Match Score: {scores['fuzzy']*100:.1f}%\n\n"
                        
                        if scores['sbert'] > 0.7:
                            response += "✓ Strong semantic similarity detected\n"
                        if scores['tfidf'] > 0.6:
                            response += "✓ Common keywords found\n"
                        if scores['fuzzy'] > 0.8:
                            response += "✓ Very similar phrasing\n"
                    
                    st.markdown(response, unsafe_allow_html=True)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    
                else:
                    # Low confidence response
                    response = "😕 **I'm not confident about this match.**\n\n"
                    response += "I couldn't find a good answer to your question. Could you please:\n"
                    response += "- Rephrase your question\n"
                    response += "- Provide more details\n"
                    response += "- Check the FAQ list in the sidebar\n\n"
                    response += f"*(Best match confidence was only {confidence:.1f}%)*"
                    
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; font-size: 0.9rem;'>
        💡 <strong>Tip:</strong> Ask questions naturally! The chatbot understands meaning, not just keywords.<br>
        🔧 Built with Streamlit | 🧠 Powered by NLP & Semantic Matching
    </div>
""", unsafe_allow_html=True)