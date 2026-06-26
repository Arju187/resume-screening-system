from resume_parser import parse_resume

data = parse_resume("uploads/python-developer.pdf")

print("\nResume Details\n")

print("Email      :", data["email"])
print("Phone      :", data["phone"])
print("Experience :", data["experience"])
print("Skills     :", ", ".join(data["skills"]))