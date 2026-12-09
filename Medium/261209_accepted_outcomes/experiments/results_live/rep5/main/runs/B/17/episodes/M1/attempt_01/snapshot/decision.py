def decide(record):
    return bool(record['amount'] <= record['limit'] and record['fresh'] and record['reviewed'])
