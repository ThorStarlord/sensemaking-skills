# Continuity implementation excerpts inspected on 2026-12-17

This file retains literal excerpts of implementation code inspected while
reviewing the continuity capability on 2026-12-17. The implementation source
continues to evolve, so these excerpts are preserved here as immutable review
evidence rather than pinned to an ephemeral construction commit. They are
copied excerpts, not an independent authority or an executable source.

## Projection entrypoint

```python
def project_owner_intent(db_path: Path, *, repository: str, target_ref: str) -> str:
```

## Bounded continuity-context query

```python
                              operation="continuity-context", limit=250)
```

## Truncation refusal

```python
        raise ValueError("owner intent projection requires a complete continuity-context query")
```

## Native render command

```python
    @semantic_group.command(name="continuity-render")
```

## Durability correction: file pins verified at the target commit

```python
    A historical commit pin is checked at its cited commit. An immutable file
    pin is checked against the committed tree at ``target_ref``, so the same
    evidence remains verifiable after squash-merge, branch deletion or in a
    shallow clone that has only the target commit.
```

## Historical source-pin verification before the durability correction

```python
        if pin_source(root, source["revision"], source["path"], source["quote"]) != source:
```
