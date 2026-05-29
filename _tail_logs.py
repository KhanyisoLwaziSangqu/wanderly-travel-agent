import boto3, time

logs = boto3.client("logs", region_name="us-east-1")
group = "/aws/bedrock-agentcore/runtimes/wanderly_travel_agent-psqNzACg9U-DEFAULT"

start = int((time.time() - 30 * 60) * 1000)
events = logs.filter_log_events(logGroupName=group, startTime=start, limit=200)

for e in events.get("events", []):
    print(e["message"].rstrip())
