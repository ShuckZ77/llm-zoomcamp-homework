import requests
import minsearch

def load_faq_data():
    docs_url = "https://datatalks.club/faq/json/courses.json"
    response = requests.get(docs_url)
    courses_raw = response.json()

    documents = []
    url_prefix = "https://datatalks.club/faq"

    for course in courses_raw :
        course_url = url_prefix + course["path"]
        course_response = requests.get(course_url)
        course_response.raise_for_status()
        course_data = course_response.json()

        documents.extend(course_data)
    
    return documents

def build_index(documents, text_fields_list = ["section", "question", "answer"], keyword_fields = ["course"]):
    index = minsearch.Index(
        text_fields=text_fields_list,
        keyword_fields=keyword_fields
    )

    index.fit(documents)
    return index