# test_webhook_server.py
from flask import Flask, request
app = Flask(__name__)



webhook_url = "https://localhost:5001/webhook"


@app.route('/webhook', methods=['POST'])
def webhook():
    print("Received webhook:", request.json)
    return "OK", 200

if __name__ == '__main__':
    app.run(port=5001)