# backend/app/ai_evaluator.py
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# -------- Evaluate Answer --------
async def evaluate_answer(question: str, answer: str) -> int:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are an expert interviewer evaluating candidate answers."},
            {"role": "user", "content": f"Question: {question}\nAnswer: {answer}\nRate the correctness from 0 (worst) to 100 (best). Only return the number."}
        ],
        max_tokens=10,
        temperature=0.3
    )
    score_text = response.choices[0].message.content.strip()
    try:
        score = int(score_text)
    except ValueError:
        score = 0  # fallback if parsing fails
    return score


# -------- Generate Questions --------
async def generate_questions(resume_text: str, job_description: str, num_questions: int = 3) -> list[str]:
    prompt = f"""
    You are an AI interview question generator.
    Candidate Resume: {resume_text}
    Job Description: {job_description}

    Generate {num_questions} unique, challenging, and relevant interview questions.
    Output only the questions, one per line.
    """

    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are an AI assistant that creates interview questions."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=400,
        temperature=0.7
    )

    questions_text = response.choices[0].message.content.strip()
    questions = [q.strip("0123456789. ").strip() for q in questions_text.split("\n") if q.strip()]
    return questions
