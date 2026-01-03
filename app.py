#!/usr/bin/env python3
"""
Tax Bot - Interactive Tax Advisory Chatbot
Uses the tax_advisor engine to provide personalized tax advice.
"""

import sys
import streamlit as st
from pathlib import Path
from datetime import datetime

# Add project root and service directory to path
current_dir = Path(__file__).resolve().parent
service_dir = current_dir / "service"
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))
if str(service_dir) not in sys.path:
    sys.path.insert(0, str(service_dir))

# Import the tax advisor engine
try:
    from tax_advisor import get_tax_advice
except ImportError as e:
    st.error(f"❌ Failed to import tax_advisor: {str(e)}")
    st.error(f"Current sys.path: {sys.path}")
    st.stop()

# ============================================================
# Page Configuration
# ============================================================
st.set_page_config(
    page_title="Tax Bot - AI Tax Advisor",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# Custom CSS for Premium Design
# ============================================================
st.markdown("""
<style>
    /* Main container styling */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Chat message styling */
    .stChatMessage {
        background-color: rgba(255, 255, 255, 0.95);
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: linear-gradient(180deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Title styling */
    h1 {
        color: white;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
        font-weight: 700;
    }
    
    /* Input box styling */
    .stTextInput > div > div > input {
        border-radius: 20px;
        border: 2px solid #667eea;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 20px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        border: none;
        padding: 10px 30px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 12px rgba(102, 126, 234, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# Session State Initialization
# ============================================================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "👋 Hello! I'm your AI Tax Advisor. I can help you with:\n\n"
                      "• Tax-saving strategies under Chapter VI-A\n"
                      "• Deduction limits (80C, 80D, 80CCD, etc.)\n"
                      "• Old vs New tax regime comparison\n"
                      "• Investment recommendations\n\n"
                      "Ask me anything about Indian Income Tax!"
        }
    ]

if "income_details" not in st.session_state:
    st.session_state.income_details = {}

if "deductions" not in st.session_state:
    st.session_state.deductions = []

# ============================================================
# Sidebar - User Context
# ============================================================
with st.sidebar:
    st.title("💼 Your Tax Profile")
    st.markdown("---")
    
    # Income Details
    st.subheader("📊 Income Information")
    gross_salary = st.number_input(
        "Gross Annual Salary (₹)",
        min_value=0,
        value=st.session_state.income_details.get("Gross Salary", 0),
        step=10000,
        help="Your total annual salary before deductions"
    )
    
    # Current Deductions
    st.subheader("💸 Current Deductions")
    section_80c = st.number_input(
        "Section 80C (₹)",
        min_value=0,
        max_value=150000,
        value=0,
        step=5000,
        help="PPF, ELSS, LIC, etc. (Max: ₹1.5L)"
    )
    
    section_80ccd = st.number_input(
        "Section 80CCD(1B) - NPS (₹)",
        min_value=0,
        max_value=50000,
        value=0,
        step=5000,
        help="Additional NPS contribution (Max: ₹50K)"
    )
    
    section_80d = st.number_input(
        "Section 80D - Health Insurance (₹)",
        min_value=0,
        max_value=100000,
        value=0,
        step=5000,
        help="Health insurance premiums"
    )
    
    # Update session state
    if gross_salary > 0:
        st.session_state.income_details = {
            "Gross Salary": f"₹{gross_salary:,.2f}",
            "Total Deductions": f"₹{section_80c + section_80ccd + section_80d:,.2f}"
        }
        
        st.session_state.deductions = []
        if section_80c > 0:
            st.session_state.deductions.append(f"80C: ₹{section_80c:,.2f}")
        if section_80ccd > 0:
            st.session_state.deductions.append(f"80CCD(1B): ₹{section_80ccd:,.2f}")
        if section_80d > 0:
            st.session_state.deductions.append(f"80D: ₹{section_80d:,.2f}")
    
    st.markdown("---")
    
    # Clear Chat Button
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = [st.session_state.messages[0]]  # Keep welcome message
        st.rerun()
    
    st.markdown("---")
    st.caption("💡 Tip: Provide your income details for personalized advice!")

# ============================================================
# Main Chat Interface
# ============================================================
st.title("💰 Tax Bot - Your AI Tax Advisor")
st.markdown("### Ask me anything about Indian Income Tax!")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask your tax question here..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("🤔 Analyzing your query..."):
            try:
                # Get advice from tax_advisor engine
                response = get_tax_advice(
                    question=prompt,
                    deductions=st.session_state.deductions if st.session_state.deductions else None,
                    income_details=st.session_state.income_details if st.session_state.income_details else None
                )
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                error_msg = f"❌ Sorry, I encountered an error: {str(e)}\n\nPlease check your API keys in the .env file."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# ============================================================
# Footer
# ============================================================
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: white;'>
        <p>🔒 Your data is secure and not stored permanently</p>
        <p>⚡ Powered by AI & Neo4j Knowledge Graph</p>
    </div>
    """,
    unsafe_allow_html=True
)
