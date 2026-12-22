"""Offline bearer admission trial, not an identity check or security guarantee.
Assume policy permits transfer by presenting the code, one unique code per
seat, and a sole attendant who can mark and reread the authoritative roster
before allowing one person through. No index, passenger names, ID records
or additional admission logs. Times are illustrative and exclude queueing.
"""
def gate(roster, code):
    seconds = 20  # display code
    seconds += 30  # exact lookup and status check
    if not code or roster.get(code) != 'unused':
        return 'deny', seconds
    seconds += 15  # mark and reread
    roster[code] = 'used'
    if roster.get(code) != 'used':
        return 'hold', seconds
    seconds += 15  # controlled passage
    return 'boarded', seconds

if __name__ == '__main__':
    for scenario, cases in [
        ('normal', [('unknown','Q','deny'), ('holder','X','boarded'), ('repeat','X','deny')]),
        ('copied code first', [('impostor','X','boarded'), ('holder','X','deny')]),
        ('no code', [('holder',None,'deny')])]:
        roster = {'X':'unused'}
        for actor, code, expected in cases:
            result, elapsed = gate(roster, code)
            print(scenario, actor, result, elapsed)
            assert result == expected and elapsed <= 240
