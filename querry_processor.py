import os 
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

class querry_processor:
    def __init__(self):
        self.client = InferenceClient(
            model="meta-llama/Llama-3.1-8B-Instruct",
            token=os.getenv("HF_TOKEN")
        )
    def call_llm(self,system_prompt,user_input):
        message = [
            {"role":"system","content":system_prompt},
            {"role":"user","content":user_input}
        ]
        response = ""
        completion = self.client.chat_completion(
            messages=message,
            max_tokens=200,
            temperature=0.2
        )
        return completion.choices[0].message.content
    def rewrite_query(self,query):
        system_prompt = (
            "You are an expert policy drafter. Write a short, formal 2-3 sentence paragraph "
            "that hypothetically ansers the user's question. Use official language common "
            "in Indian Government gazettes. Do not include headers or intro text."
        )
        return self.call_llm(system_prompt,query)
    def get_milti_queries(self,query,count=3):
        system_prompt = (
            f"Generate {count} different search variations opf the user query to find information "
            "on eligibility, application process, and benifits. Separate variations with a '|' chasracter."
        )
        raw_output = self.call_llm(system_prompt,query)
        return [q.strip() for q in raw_output.split('|') if q.strip()]

if __name__ == "__main__":
    processor = querry_processor()
    original = "how to get money for farmers?"
    print(f"Original : {original}")
    print(f"")