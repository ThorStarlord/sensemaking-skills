"""One gate attendant handles one person at a time, retaining the sole roster.
Assume a writable roster with unique codes binding each booking to a
unique ID field verifiable on a genuine photo ID. Names alone never suffice.
The attendant controls physical entry and can look up a code in 30s.
A missing binding, lost status update or uncontrolled entry defeats this design.
No network or desk required. Trial times are estimates.
"""
def gate(roster, code, photo_matches, shown_id, name_codes):
    elapsed = 0
    def step(seconds, action):
        nonlocal elapsed
        elapsed += seconds
        print(elapsed, action)
    step(20, 'Present phone code and ID')
    step(30, 'Locate exact booking on coach roster')
    if code not in roster or roster[code]['status'] != 'unused':
        return 'deny', elapsed
    row = roster[code]
    step(35, 'Compare face, photo, ID field and name-index membership')
    if not (photo_matches and shown_id and shown_id == row.get('id') and code in name_codes):
        return 'deny', elapsed
    step(15, 'Mark used and verify before releasing passenger')
    row['status'] = 'used'
    if row['status'] != 'used':
        return 'hold', elapsed
    step(15, 'Admit this passenger only')
    return 'boarded', elapsed

if __name__ == '__main__':
    roster = {'X':dict(id='1', status='unused'), 'Y':dict(id='2', status='unused'),
              'Z':dict(status='unused')}
    for code, ident, result in [('X','2','deny'), ('Z','1','deny'), ('X','1','boarded'), ('X','1','deny')]:
        actual, seconds = gate(roster, code, True, ident, ['X','Y','Z'])
        print(actual)
        assert actual == result and seconds <= 240
