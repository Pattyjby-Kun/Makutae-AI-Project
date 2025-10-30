import wikipediaapi

# ✅ เพิ่ม user_agent (ตามที่ Wikipedia แนะนำ)
wiki = wikipediaapi.Wikipedia(
    language='en',
    user_agent='IOT-AI-Tour-Guide/1.0 (press1556@gmail.com)'
)

def get_info(label):
    page = wiki.page(label)
    if page.exists():
        return page.summary
    else:
        return "No information found for this image."
