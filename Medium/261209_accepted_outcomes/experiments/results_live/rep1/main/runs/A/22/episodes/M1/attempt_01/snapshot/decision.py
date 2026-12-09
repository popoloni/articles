def decide(record):
    return bool(record['amount'] <= record['limit'] and record['authorized'] and record['reviewed'])
