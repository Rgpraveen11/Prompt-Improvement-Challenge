import streamlit as st
import os
from dotenv import load_dotenv
from groq import Groq
from prompts import PROMPT_EXAMPLES

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Prompt Improvement Challenge",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if "original_response" not in st.session_state:
    st.session_state["original_response"] = ""

if "improved_response" not in st.session_state:
    st.session_state["improved_response"] = ""

if "original_prompt" not in st.session_state:
    st.session_state["original_prompt"] = ""

if "improved_prompt" not in st.session_state:
    st.session_state["improved_prompt"] = ""

# Application title
st.title("🤖 Prompt Improvement Challenge")

st.write(
    "Compare simple prompts with improved prompts "
    "and understand how prompt engineering works."
)

# Get API key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    st.warning("Please add your Groq API key in the .env file.")

# Sidebar settings
st.sidebar.title("⚙️ Settings")

model = st.sidebar.text_input(
    "Groq Model",
    value="openai/gpt-oss-20b"
)

st.sidebar.info(
    "Select an example or enter your own prompts."
)

# Prompt example selection
st.header("📝 Select a Prompt Example")

example_name = st.selectbox(
    "Choose one of the five examples",
    list(PROMPT_EXAMPLES.keys())
)

example = PROMPT_EXAMPLES[example_name]

# Prompt input columns
col1, col2 = st.columns(2)

with col1:
    st.subheader("Original Prompt")

    original_prompt = st.text_area(
        "Simple prompt",
        value=example["original"],
        height=180
    )

with col2:
    st.subheader("Improved Prompt")

    improved_prompt = st.text_area(
        "Detailed prompt",
        value=example["improved"],
        height=180
    )

# Function to generate AI response
def generate_response(prompt):
    client = Groq(api_key=api_key)

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.7
    )

    return response.choices[0].message.content

# Generate and compare button
if st.button(
    "🚀 Generate & Compare Responses",
    type="primary",
    use_container_width=True
):

    if not original_prompt.strip() or not improved_prompt.strip():
        st.error("Please enter both prompts.")

    elif not api_key:
        st.error("Add your Groq API key to the .env file first.")

    else:
        try:
            # Save prompts
            st.session_state["original_prompt"] = original_prompt
            st.session_state["improved_prompt"] = improved_prompt

            # Clear previous responses
            st.session_state["original_response"] = ""
            st.session_state["improved_response"] = ""

            # Generate original response
            with st.spinner("Generating original AI response..."):
                original_response = generate_response(original_prompt)

            st.session_state["original_response"] = original_response

            st.success("Original AI response generated!")

            # Generate improved response
            with st.spinner("Generating improved AI response..."):
                improved_response = generate_response(improved_prompt)

            st.session_state["improved_response"] = improved_response

            st.success("Improved AI response generated!")

        except Exception as e:
            st.error("AI generation failed!")
            st.exception(e)

# Response comparison
if (
    st.session_state["original_response"]
    and st.session_state["improved_response"]
):

    st.header("📊 Response Comparison")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Original AI Response")
        st.write(st.session_state["original_response"])

    with col2:
        st.subheader("Improved AI Response")
        st.write(st.session_state["improved_response"])

    # Improvement analysis
    st.header("💡 Improvement Analysis")

    st.write(
        "The improved prompt provides more context, "
        "clear instructions, and specific output requirements. "
        "This helps the AI generate a more focused and useful response."
    )

    # Download comparison report
    report = f"""
PROMPT IMPROVEMENT CHALLENGE

ORIGINAL PROMPT:
{st.session_state['original_prompt']}

ORIGINAL AI RESPONSE:
{st.session_state['original_response']}

IMPROVED PROMPT:
{st.session_state['improved_prompt']}

IMPROVED AI RESPONSE:
{st.session_state['improved_response']}

IMPROVEMENT ANALYSIS:
The improved prompt provides more context, clear instructions,
and specific output requirements.
"""

    st.download_button(
        label="📥 Download Comparison Report",
        data=report,
        file_name="prompt_comparison.txt",
        mime="text/plain"
    )