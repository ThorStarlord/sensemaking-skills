"""Blind recovery policies confronted with identical observations and opposite ground truth."""
from itertools import product

# At recovery, a previous call may have taken effect despite a lost acknowledgement.
# In both cases a second receipt has arrived and looks identical to the observer.
cases = {
    'retry': {'first_effect': True, 'second_intent': False},
    'new_work': {'first_effect': True, 'second_intent': True},
}
observation = ('first_ack_missing', 'new_receipt_received')
print('observed surface for both:', observation)
for name, case in cases.items():
    desired = 1 + int(case['second_intent'])
    for action in ('suppress', 'execute'):
        actual = 1 + int(action == 'execute')
        print(f'{name:8} {action:8} desired={desired} actual={actual} '
              f'error={"none" if actual == desired else ("duplicate" if actual > desired else "omission")}')
print('\nInformation supplied by a trustworthy stable operation identifier:')
for name, case in cases.items():
    relation = 'same operation' if not case['second_intent'] else 'different operation'
    action = 'suppress' if relation == 'same operation' else 'execute'
    print(f'{name:8} relation={relation:19} action={action}')
