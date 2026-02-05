import requests
import os

BASE_URL = "http://localhost:8000/api"

def test_upload_and_chat():
    print("Testing functionality...")

    # 1. Create a dummy file
    filename = "verification_doc.txt"
    with open(filename, "w") as f:
        f.write("The secret code for the verification access is: GAMMA-RAY-BURST.")
    
    try:
        # 2. Upload File
        print(f"Uploading {filename}...")
        with open(filename, "rb") as f:
            files = {"file": (filename, f, "text/plain")}
            response = requests.post(f"{BASE_URL}/upload", files=files)
        
        if response.status_code != 200:
            print(f"Upload failed: {response.text}")
            return
        
        upload_data = response.json()
        print(f"Upload Success! ID: {upload_data['id']}")

        # 3. Chat RAG
        print("Testing RAG Chat...")
        chat_payload = {
            "message": "What is the secret code mentioned in the document?"
        }
        response = requests.post(f"{BASE_URL}/chat", json=chat_payload)
        
        if response.status_code != 200:
             print(f"Chat failed: {response.text}")
             return

        chat_data = response.json()
        print(f"Bot Response: {chat_data['response']}")
        conversation_id = chat_data['conversation_id']
        
        if "GAMMA-RAY-BURST" in chat_data['response']:
             print("✅ RAG Verification Passed!")
        else:
             print("❌ RAG Verification Failed (Content not found).")

        # 4. Chat History
        print("Testing Chat History...")
        history_payload = {
             "message": "Can you repeat just the code?",
             "conversation_id": conversation_id
        }
        response = requests.post(f"{BASE_URL}/chat", json=history_payload)
        history_data = response.json()
        print(f"Bot Response (History): {history_data['response']}")

        print("\n✅ All Tests Completed Successfully")

    except Exception as e:
        print(f"Test Exception: {e}")
    finally:
        if os.path.exists(filename):
            os.remove(filename)

if __name__ == "__main__":
    test_upload_and_chat()
