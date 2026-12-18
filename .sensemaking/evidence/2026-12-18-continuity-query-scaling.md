# Continuity query scaling evidence (2026-12-18)

This file retains literal excerpts and the focused test result inspected while
adding the opt-in complete `continuity-context` query. The implementation source
continues to evolve, so the decisive excerpt is retained here as immutable
review evidence.

## Opt-in complete continuity envelope

```python
        envelope_limit = limit
        if complete and operation == "continuity-context":
            # Continuity projection needs the complete typed record set. The
            # generic 250-record envelope remains the default for ordinary
            # queries; this opt-in path returns exactly the profile's records
            # and reports no omission.
            envelope_limit = max(len(found_claims), len(found_relations), 1)
```

## Projection uses the complete query

```python
    payload = query_knowledge(db_path, repository=repository, target_ref=target_ref,
                              operation="continuity-context", limit=250, complete=True)
```

## Observed focused test result

Focused regression: 251 continuity claims; limited query truncated=True at 250; complete query truncated=False with all 251 claims.
