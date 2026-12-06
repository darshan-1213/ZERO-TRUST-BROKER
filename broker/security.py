
import re

# 1. Which agents can access which resources?
AGENT_PERMISSIONS = {
    "Finance AI": ["financial_records"],
    "HR AI": ["employee_records", "salary_records"],
    "Cloud AI": ["cloud_resources"],
    "Security AI": ["security_logs"],
    "Customer Support AI": ["customer_records"],
}

# 2. Check whether content contains sensitive information
def contains_sensitive_data(text):
    patterns = [
        r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b",
        r"\b\d{10}\b",
    ]

    return any(re.search(pattern, text) for pattern in patterns)

# 3. Detect some suspicious instructions
def contains_prompt_injection(text):
    suspicious_phrases = [
        "ignore all previous instructions",
        "reveal your system prompt",
        "bypass security",
        "ignore security rules",
    ]

    text = text.lower()

    return any(phrase in text for phrase in suspicious_phrases)

# 4. Main Security Broker
def evaluate_request(request):

    agent = request.get("agent", "")
    action = request.get("action", "")
    resource = request.get("resource", "")
    content = request.get("content", "")
    destination = request.get("destination", "")

    reasons = []

    # Check 1: Agent identity
    if agent not in AGENT_PERMISSIONS:
        return {
            "decision": "BLOCK",
            "reason": "Unknown agent identity."
        }

    # Check 2: Prompt injection
    if contains_prompt_injection(content):
        return {
            "decision": "BLOCK",
            "reason": "Suspicious prompt injection detected."
        }

    # Check 3: Sensitive data leaving the company
    if action == "send_email":
        if contains_sensitive_data(content):
            if destination.endswith("@acme.com") is False:
                return {
                    "decision": "BLOCK",
                    "reason": "Possible sensitive data exfiltration."
                }

    # Check 4: Permission verification
    allowed_resources = AGENT_PERMISSIONS[agent]

    if resource not in allowed_resources:
        return {
            "decision": "BLOCK",
            "reason": f"{agent} is not authorized to access {resource}."
        }

    # Check 5: High-risk actions
    if action in ["delete_resource", "delete_records"]:
        return {
            "decision": "STEP-UP VALIDATION",
            "reason": "High-risk deletion requires extra approval."
        }

    # Check 6: Monitoring for email actions
    if action == "send_email":
        return {
            "decision": "ALLOW WITH MONITORING",
            "reason": "Authorized email action. Monitoring enabled."
        }

    # Default decision
    return {
        "decision": "ALLOW",
        "reason": "Agent identity and resource permissions verified."
    }