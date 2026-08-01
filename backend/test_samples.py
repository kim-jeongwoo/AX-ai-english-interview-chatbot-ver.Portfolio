import httpx
import json
import os

API_BASE = os.getenv("BACKEND_API_URL", "http://localhost:8000")
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_results.json")

samples = [
    # 초급 수준 (짧고 단순한 문장, 문법 오류 포함)
    {"question": "Tell me about yourself", "answer": "My name is Kim. I am student. I like study English."},
    {"question": "Why do you want this job?", "answer": "I want money. Job is good for me."},
    
    # 중급 수준
    {"question": "Tell me about yourself", "answer": "I have 3 years of experience in marketing. I have worked on several campaigns and improved customer engagement significantly."},
    {"question": "Describe a challenge you faced at work", "answer": "Last year, our team faced a tight deadline for a product launch. I organized daily check-ins to track progress, which helped us finish on time."},
    
    # 고급 수준 (복잡한 문장, 어휘 다양)
    {"question": "Tell me about yourself", "answer": "Throughout my career, I've cultivated a multidisciplinary skill set spanning data analytics and strategic marketing, which has enabled me to bridge the gap between technical insights and business objectives."},
    {"question": "Where do you see yourself in five years?", "answer": "I envision myself having grown into a leadership role where I can mentor junior colleagues while continuing to drive innovative initiatives that align with the company's long-term vision."},
    
    # 짧은 답변 (성의 없어 보이는 경우)
    {"question": "Why should we hire you?", "answer": "I am hard worker."},
    
    # 문법은 맞지만 질문과 동떨어진 답변
    {"question": "What are your weaknesses?", "answer": "I really enjoy playing basketball on weekends with my friends."},
]

results = []
with httpx.Client(timeout=90.0) as client:
    for i, sample in enumerate(samples):
        print(f"[{i+1}/{len(samples)}] 채점 중: {sample['answer'][:40]}...")
        resp = client.post(
            f"{API_BASE}/api/evaluate",
            json={"qa_list": [sample]}
        )
        try:
            result = resp.json()
            results.append({"input": sample, "output": result})
        except Exception as e:
            results.append({"input": sample, "error": str(e), "raw": resp.text[:300]})

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("완료 — sample_results.json 저장됨")
