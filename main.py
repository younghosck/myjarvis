"""
Mem0 기억하는 챗봇 - 최소 버전
터미널에서 대화하면 Mem0가 대화 내용을 기억합니다.
프로그램을 종료했다 다시 실행해도 이전 맥락을 기억합니다.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from mem0 import Memory

load_dotenv()

# --- 초기화 ---
client = OpenAI()
memory = Memory()  # 기본 설정: 로컬 SQLite + 로컬 임베딩

USER_ID = "youngho"  # 본인 식별자
SYSTEM_PROMPT = "너는 사용자의 개인 AI 어시스턴트야. 이전 대화에서 기억하는 정보가 있으면 자연스럽게 활용해."


def chat(user_input: str) -> str:
    # 1) 관련 기억 검색
    memories = memory.search(user_input, user_id=USER_ID)
    memory_context = "\n".join(f"- {m['memory']}" for m in memories) if memories else "없음"

    # 2) LLM 호출
    response = client.chat.completions.create(
        model="gpt-4o-mini",  # 저렴하고 빠름, 실험용으로 충분
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "system", "content": f"[사용자에 대해 기억하는 것들]\n{memory_context}"},
            {"role": "user", "content": user_input},
        ],
    )
    answer = response.choices[0].message.content

    # 3) 이 대화를 기억에 저장
    memory.add(
        f"사용자: {user_input}\n어시스턴트: {answer}",
        user_id=USER_ID,
    )

    return answer


def main():
    print("=" * 50)
    print("  Mem0 챗봇 (종료: quit / 기억 확인: /memories)")
    print("=" * 50)

    while True:
        user_input = input("\n나 > ").strip()

        if not user_input:
            continue
        if user_input.lower() == "quit":
            print("안녕히!")
            break
        if user_input == "/memories":
            all_memories = memory.get_all(user_id=USER_ID)
            print(f"\n📝 저장된 기억 ({len(all_memories)} 개):")
            for m in all_memories:
                print(f"  - {m['memory']}")
            continue

        answer = chat(user_input)
        print(f"\n봇 > {answer}")


if __name__ == "__main__":
    main()
