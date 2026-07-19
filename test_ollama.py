import ollama

response = ollama.chat(
    model="phi3:mini",
    messages=[
        {
            "role": "user",
            "content": "What is Bluetooth?"
        }
    ]
)

print(response)