# Returning to author review

Can a returning developer show how an intervening change could affect the
choices an author sees before accepting a draft? A list of new helpers leaves
the developer to reconstruct that comparison.

At Auteur 9c09930, from the target root with this experiment directory in $EXP
run

    python "$EXP/authoring.py" 96b8ec4 src/auteur/beginner/application.py tests/test_t4_native_route_regressions.py

The inherited search found one lead and zero callers or reuse examples.
Two separate regression tests use the same factory. The command emitted one
paired test comparing the default input with its transformed counterpart
through the new preview. Inspect the two cited tests and factory first.
For an authorized disposable checkout, append the reviewed draft to the
named test module and run pytest on that module with -s -k test_compare_.
Keep printed values local. Check whether a changed ending is actually visible
and appropriate. A difference alone establishes neither. Nondeterministic
factories, incompatible call signatures and unrelated fields can mislead.
This searches modified sibling modules under src and direct factory calls only.

History was read statically. No Auteur code executed or changed. From this
directory run python -B -m unittest test_authoring for an executed synthetic
comparison, unchanged output and unrelated factory controls.
