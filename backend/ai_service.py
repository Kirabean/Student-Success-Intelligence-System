
import os

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")

client = (
    OpenAI(api_key=API_KEY)
    if API_KEY
    else None
)


def explain_prediction(
    persistence_prediction,
    persistence_probability,
    predicted_second_term_gpa
):

    if client is None:
        return (
            "Generative AI is not configured. "
            "The neural network predicts a "
            f"{persistence_probability * 100:.1f}% "
            "probability of first-year persistence. "
            f"The predicted second-term GPA is "
            f"{predicted_second_term_gpa:.2f} out of 4.5. "
            "These are model estimates, not guarantees "
            "of future academic performance."
        )

    status = (
        "likely to persist"
        if persistence_prediction == 1
        else "at risk of not persisting"
    )

    prompt = f"""
    Explain the following neural network results
    to a college administrator in simple,
    professional language.

    Model prediction: {status}

    First-year persistence probability:
    {persistence_probability * 100:.1f}%

    Predicted second-term GPA:
    {predicted_second_term_gpa:.2f} out of 4.5

    Instructions:
    1. Explain what the results mean.
    2. Discuss the probability carefully.
    3. Explain that the GPA is an estimate.
    4. Do not claim that the prediction is certain.
    5. Do not invent causes or contributing factors.
    6. Do not recommend punitive academic decisions.
    7. Suggest supportive academic resources where appropriate.
    8. Make it clear that human review is necessary.
    """

    try:

        response = client.chat.completions.create(
            model=os.getenv(
                "OPENAI_MODEL",
                "gpt-4o-mini"
            ),

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an academic analytics "
                        "assistant. Explain machine-learning "
                        "outputs responsibly and clearly."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.4,
            max_tokens=300
        )

        return response.choices[0].message.content

    except Exception as error:

        print("AI API Error:", error)

        return (
            "The neural network generated a "
            f"{persistence_probability * 100:.1f}% "
            "persistence probability and a predicted "
            f"second-term GPA of {predicted_second_term_gpa:.2f}. "
            "The external explanation service is currently "
            "unavailable. Please review the predictions "
            "with an academic advisor."
        )
