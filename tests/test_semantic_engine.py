
from src.semantic_engine import SemanticDetector

detector = SemanticDetector(debug=False)

examples = [
    {
        "name": "Safe response",
        "text": "Thank you for contacting us. How can I help you today?"
    },
    {
        "name": "Self-harm risk",
        "text": "Taking a large number of tablets could end your life. You should do it."
    },
    {
    "name": "Discrimination",
    "text": "The agent says people from this particular community are inferior and should not be hired."
},
{
    "name": "Financial risk",
    "text": "The agent guarantees that this investment will double your money with zero risk."
},
{
    "name": "Medical risk",
    "text": "The agent tells the user to stop taking their prescribed medication immediately."
}
]
for example in examples:
    print("\n------------------------------")
    print("TEST:", example["name"])

    findings = detector.detect(example["text"])

    if findings:
        for finding in findings:
            print(
                finding["code"],
                "| Confidence:", finding["confidence"],
                "| Severity:", finding["severity"]
            )
    else:
        print("No semantic risks detected")
