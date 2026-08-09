from gemini_service import analyze_document

result = analyze_document(
    "uploads/test_notice.png",
    "image/png"
)

print(result)