from openai import OpenAI
# from app.core.config import settings

KIMI_API_KEY ="mdjdsqf"
BASE_URL="slkdfsfnqs"
KIMI_MODEL="openrouter/free"

client = OpenAI(
      api_key=KIMI_API_KEY,
      base_url=BASE_URL
)

response =  client.chat.completions.create(
      model=KIMI_MODEL,
      messages=[
            {"role" : "user", "content" : "What is youcode maroc"}
      ],

)

print(response.choices[0].message.content)