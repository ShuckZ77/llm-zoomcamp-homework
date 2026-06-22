INSTRUCTIONS = """
Your task is to answer questions from the course participants
based on the provided context.

Use the context to find relevant information and provide accurate
answers. If the answer is not found in the context,
respond with "I don't know."
"""

PROMPT_TEMPLATE = """
QUESTION: {question}

CONTEXT:
{context}
""".strip()

class RAGBase:
    def __init__(
        self,
        index,
        llm_client,
        instructions=INSTRUCTIONS,
        prompt_template=PROMPT_TEMPLATE,
        course="llm-zoomcamp",
        model="openai/gpt-oss-20b"
    ):
        self.index = index
        self.llm_client = llm_client
        self.instructions = instructions
        self.prompt_template = prompt_template
        self.course = course
        self.model = model

    def search(self, query, boost_dict = None, filter_dict = None, num_results=5):

        if boost_dict is None :
            boost_dict = {"question": 3.0, "section": 0.5}

        if filter_dict is None :
            filter_dict = {"course": self.course}
        
        return self.index.search(
            query,
            boost_dict = boost_dict,
            filter_dict = filter_dict,
            num_results = num_results
        )
    
    def build_context(self, search_results):
        lines = []

        for doc in search_results:
            lines.append(doc["section"])
            lines.append("Q : " + doc["question"])
            lines.append("A : " + doc["answer"])
            lines.append("")
        
        return "\n".join(lines).strip()
    
    def build_prompt(self, query, search_results):
        context = self.build_context(search_results)
        return self.prompt_template.format(
            question = query,
            context = context
        )

    def llm(self, prompt):
        chat_completion = self.llm_client.chat.completions.create(
            messages=[
                {
                    "role": "developer",
                    "content": self.instructions,
                },
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=self.model,
        )
        op = chat_completion.choices[0].message.content
        
        # 2. Access the usage details
        usage_info = chat_completion.usage
        prompt_tokens = usage_info.prompt_tokens
        completion_tokens = usage_info.completion_tokens
        total_tokens = usage_info.total_tokens

        # 3. Access cached tokens if Prompt Caching was active
        cached_tokens = getattr(usage_info, 'prompt_tokens_details', {}).get('cached_tokens', 0)

        print(f"Prompt Tokens: {prompt_tokens} (Cached: {cached_tokens})")
        print(f"Completion Tokens: {completion_tokens}")
        print(f"Total Tokens: {total_tokens}")
        return op
    
    def rag(self, query):
        search_results = self.search(query)
        prompt = self.build_prompt(query, search_results)
        answer = self.llm(prompt)

        return answer



        