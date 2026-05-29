# ============================================================
# Full Stack Integration: Calling Your Deployed Agent
# ============================================================

import json
import uuid
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template_string

load_dotenv()

# ============================================================
# CONFIGURATION - Set via environment variable
# ============================================================
AGENT_RUNTIME_ARN = os.environ.get("AGENT_RUNTIME_ARN", "")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

if not AGENT_RUNTIME_ARN:
    print("\n WARNING: AGENT_RUNTIME_ARN environment variable not set!")
    print("   Set it before running: ")
    print("   Windows: set AGENT_RUNTIME_ARN=your-arn-here")
    print("   Mac/Linux: export AGENT_RUNTIME_ARN=your-arn-here\n")

app = Flask(__name__)

def invoke_wanderly(user_message: str, session_id: str = None) -> str:
    """Call the deployed Wanderly agent."""
    import boto3
    
    client = boto3.client('bedrock-agentcore', region_name=AWS_REGION)
    
    if not session_id:
        session_id = f"session-{uuid.uuid4().hex}"
    
    payload = json.dumps({"prompt": user_message})
    
    try:
        response = client.invoke_agent_runtime(
            agentRuntimeArn=AGENT_RUNTIME_ARN,
            runtimeSessionId=session_id,
            payload=payload
        )
        
        response_body = response['response'].read()
        return response_body.decode('utf-8')
        
    except Exception as e:
        return f"Error calling agent: {str(e)}"


@app.route('/api/chat', methods=['POST'])
def chat():
    """API endpoint for chat messages."""
    data = request.json
    user_message = data.get('message', '')
    session_id = data.get('session_id')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    response = invoke_wanderly(user_message, session_id)
    
    return jsonify({
        'response': response,
        'session_id': session_id or f"session-{uuid.uuid4().hex}"
    })


@app.route('/')
def home():
    """Serve the chat interface."""
    return render_template_string(HTML_TEMPLATE)


# Chat interface HTML (included in the file for simplicity)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Bhadula - AI Travel Assistant</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 50px auto; padding: 20px; }
        .chat-box { border: 1px solid #ddd; height: 400px; overflow-y: auto; padding: 10px; margin-bottom: 10px; }
        .message { margin: 10px 0; padding: 10px; border-radius: 10px; }
        .user { background: #007bff; color: white; text-align: right; }
        .agent { background: #f1f1f1; }
        .input-area { display: flex; gap: 10px; }
        input { flex: 1; padding: 10px; font-size: 16px; }
        button { padding: 10px 20px; background: #007bff; color: white; border: none; cursor: pointer; }
    </style>
</head>
<body>
    <h1>Bhadula</h1>
    <p>Your AI Travel Assistant</p>
    <div class="chat-box" id="chat"></div>
    <div class="input-area">
        <input type="text" id="input" placeholder="Ask about your trip..." onkeypress="if(event.key==='Enter')send()">
        <button onclick="send()">Send</button>
    </div>
    <script>
        let sessionId = null;
        async function send() {
            const input = document.getElementById('input');
            const msg = input.value.trim();
            if (!msg) return;
            
            addMessage(msg, 'user');
            input.value = '';
            
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({message: msg, session_id: sessionId})
            });
            const data = await res.json();
            sessionId = data.session_id;
            addMessage(data.response, 'agent');
        }
        function addMessage(text, type) {
            const chat = document.getElementById('chat');
            chat.innerHTML += '<div class="message ' + type + '">' + text + '</div>';
            chat.scrollTop = chat.scrollHeight;
        }
    </script>
</body>
</html>
"""

if __name__ == '__main__':
    print("\\n" + "="*50)
    print("  Wanderly Full Stack Demo")
    print("="*50)
    print(f"  Agent ARN: {AGENT_RUNTIME_ARN or 'NOT SET'}")
    print("\\n  Open http://localhost:5000 in your browser")
    print("="*50 + "\\n")
    app.run(debug=True, port=5000)