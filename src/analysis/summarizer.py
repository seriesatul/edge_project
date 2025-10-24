# src/analysis/summarizer.py

import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

def summarize_text_with_gemini(text_to_summarize, prompt_style):
    """
    Summarizes a block of text using the Google Gemini Pro model.

    Args:
        text_to_summarize (str): The text content to be summarized.
        prompt_style (str): A string describing the desired summary style
                            (e.g., "a one-sentence summary for a business report").

    Returns:
        str: The AI-generated summary, or an error message.
    """
    try:
        # Configure the Gemini API with the key from our .env file
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "Error: GEMINI_API_KEY not found. Please check your .env file."
        genai.configure(api_key=api_key)

        # Select the model we want to use
        model = genai.GenerativeModel('gemini-2.5-flash')

        # The prompt is our instruction to the AI
        prompt = f"Provide {prompt_style} for the following content: \n\n---\n\n{text_to_summarize}"

        # Make the API call to generate the content
        response = model.generate_content(prompt)

        # Return the generated text
        return response.text.strip()

    except Exception as e:
        # Handle potential errors (e.g., network issues, invalid API key)
        print(f"An error occurred during summarization with Gemini: {e}")
        return "Could not summarize content due to an error."


def generate_executive_summary(all_posts):
    """
    Takes all collected post summaries and generates a high-level executive summary.
    """
    print("  -> Generating Executive Summary with AI...")
    
    # Combine all the titles and summaries into one block of text for context
    report_content = ""
    for post in all_posts:
        report_content += f"Title: {post['title']}\nSummary: {post['summary']}\n\n"

    if not report_content.strip():
        return "No new information was found to summarize."

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')

        prompt = f"""
        You are a senior business analyst providing an executive summary.
        Based on the following list of competitor updates, write a single, insightful paragraph
        that highlights the most significant market trends, strategic shifts, or major announcements.
        Do not just list the updates; synthesize them into a coherent overview for a busy executive.

        Here are the updates:
        ---
        {report_content}
        """

        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        print(f"An error occurred during executive summary generation: {e}")
        return "Could not generate executive summary due to an error."


# This block allows us to test this file directly
if __name__ == '__main__':
    # --- Test 1: Summarize a single piece of text ---
    print("--- Testing Single Text Summarizer ---")
    sample_text = """
    QuantumLeap Inc. announced its 'Photon' processor, promising 100x speed increases.
    This breakthrough uses light particles, a method previously thought to be decades away.
    Stocks surged 40% on the news.
    """
    style = "a single, concise sentence for a busy executive"
    summary = summarize_text_with_gemini(sample_text, prompt_style=style)
    print(f"Generated Summary: {summary}")

    # --- Test 2: Generate an Executive Summary from multiple posts ---
    print("\n--- Testing Executive Summary Generator ---")
    dummy_posts = [
        {'title': 'QuantumLeap Launches Photon Chip', 'summary': 'QuantumLeap Inc. released a revolutionary light-based processor that is 100 times faster, causing its stock to soar by 40%.'},
        {'title': 'Fusion Dynamics Achieves Energy Milestone', 'summary': 'Rival company Fusion Dynamics announced a major breakthrough in sustainable energy, potentially disrupting the power grid market.'},
        {'title': 'AI Corp Unveils New Personal Assistant', 'summary': 'AI Corp has launched a new smart assistant, "EchoSphere," directly competing with existing market leaders.'}
    ]
    executive_summary = generate_executive_summary(dummy_posts)
    print(f"Generated Executive Summary:\n{executive_summary}")