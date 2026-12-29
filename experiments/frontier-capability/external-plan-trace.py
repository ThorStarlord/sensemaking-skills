"""Illustrate documented plan-mode selection durability; not a harness emulator."""


def trace(events):
    committed = False
    pending = None
    for event in events:
        if event == "select_on":
            pending = True
        elif event == "accepted_step" and pending is not None:
            committed, pending = pending, None
        elif event == "restart":
            pending = None
        else:
            if event not in ("accepted_step", "restart"):
                raise ValueError(event)
        print(f"{event:14} committed={committed} pending={pending}")
    return committed


for name, events in [
    ("selection then restart", ["select_on", "restart"]),
    ("selection, accepted step, restart", ["select_on", "accepted_step", "restart"]),
]:
    print("\n" + name)
    trace(events)
