"""Literal, bounded relationships between explicitly nominated handoff claims."""
import json

from click.testing import CliRunner
from sensemaking_skills.cli import cli
from sensemaking_skills.reentry_context import selected_committed_claims
from test_literal_knowledge_reentry import git, PACK, ADDRESS, repository


PEER = 'observation:origin'
LATER = 'observation:later'
LESSON = 'lesson:continuity'


def _extend(root):
    pack = root / PACK
    data = json.loads(pack.read_text())
    for identifier in (PEER, LATER):
        data['claims'].append(dict(data['claims'][0], id=identifier, kind='observation',
                                   statement=identifier))
    data['relations'] = [
        dict(id='rel:origin', subject=LESSON, predicate='learned_from', object=PEER,
             evidence_refs=['file:README.md']),
        dict(id='rel:later', subject=LATER, predicate='references', object=LESSON,
             evidence_refs=['file:README.md']),
        dict(id='rel:outside', subject=LESSON, predicate='references', object='goal:outside',
             evidence_refs=['file:README.md']),
    ]
    return pack, data


def _commit(root, pack, data):
    pack.write_text(json.dumps(data), encoding='utf-8')
    git(root, 'add', '.')
    git(root, 'commit', '-qm', 'relations')
    return git(root, 'rev-parse', 'HEAD')


def _rows(root, sha, *ids):
    return {r['claim_id']: r for r in selected_committed_claims(
        root, sha, tuple(PACK+'#'+i for i in ids), include_relations=True)}


def test_cli_selected_links_preserve_literal_pack_and_direction(repository, tmp_path):
    root, _, _, _ = repository
    pack, data = _extend(root)
    sha = _commit(root, pack, data)
    original = git(root, 'rev-parse', f'{sha}:{PACK}')
    data['relations'][0]['predicate'] = 'contradicts'
    substitute = _commit(root, pack, data)
    git(root, 'reset', '--hard', sha)
    git(root, 'replace', sha, substitute)
    git(root, 'replace', original, git(root, '--no-replace-objects', 'rev-parse', f'{substitute}:{PACK}'))
    pack.write_text('{}')
    skill = tmp_path / 'using-sensemaking'
    skill.mkdir()
    (skill/'SKILL.md').write_text('---\nname: using-sensemaking\ndescription: test\n---\n')
    args = ['handoff', '--repo', str(root), '--skill-path', str(skill), '--output', str(tmp_path/'out'), '--json']
    for identifier in (LESSON, PEER, LATER):
        args += ['--resume-claim', PACK+'#'+identifier]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    rows = {r['claim_id']: r for r in payload['continuity']['selected_claims']}
    assert rows[LESSON]['git_blob'] == original
    origin = rows[LESSON]['selected_outgoing_relations']
    assert origin['status'] == 'PROJECTED'
    assert origin['matching_row_count'] == 1
    assert [e['predicate'] for e in origin['relations']] == ['learned_from']
    assert rows[PEER]['selected_outgoing_relations']['relations'] == []
    assert rows[LATER]['selected_outgoing_relations']['relations'][0]['id'] == 'rel:later'
    assert not origin['cross_pack_coverage_established'] and not origin['action_authorized']
    assert json.loads((tmp_path/'out/handoff.json').read_text())['continuity']['selected_claims'] == list(rows.values())
    assert 'Selected same-pack outgoing relations: PROJECTED' in (tmp_path/'out/handoff.md').read_text()
    assert pack.read_text() == '{}'


def test_unavailable_duplicate_and_bounded_rows_are_partial(repository):
    root, _, _, _ = repository
    pack, data = _extend(root)
    data['claims'] = [c for c in data['claims'] if c['id'] != LATER]
    data['relations'] += [dict(data['relations'][0]), dict(data['relations'][0], id='rel:missing', object=LATER)]
    data['relations'] += [dict(data['relations'][0], id=f'rel:extra-{i}') for i in range(20)]
    sha = _commit(root, pack, data)
    view = _rows(root, sha, LESSON, PEER, LATER)[LESSON]['selected_outgoing_relations']
    assert view['status'] == 'PARTIAL'
    assert view['unavailable_peer_ids'] == [LATER]
    assert view['matching_row_count'] == 23 and view['omitted_count'] == 7
    assert len(view['relations']) == 16
    assert all(e['id'].startswith('rel:extra-') for e in view['relations'])
    assert _rows(root, sha, LATER, LESSON)[LATER]['selected_outgoing_relations']['status'] == 'NOT_ASSESSED'
    assert 'selected_outgoing_relations' not in _rows(root, sha, LESSON)[LESSON]
    assert 'selected_outgoing_relations' not in selected_committed_claims(root, sha, (ADDRESS, PACK+'#'+PEER))[0]


def test_byte_bound_invalid_predicate_and_cross_pack_are_explicit(repository):
    root, _, _, _ = repository
    pack, data = _extend(root)
    data['relations'] += [dict(data['relations'][0], id='rel:large', attributes={'note': 'x'*33000}),
                          dict(data['relations'][0], id='rel:unknown', predicate='not_a_predicate')]
    other = root / '.sensemaking/knowledge/other.json'
    other.write_text(json.dumps({'schema_version': 1, 'claims': [dict(data['claims'][0], id='goal:outside', kind='goal')], 'relations': []}))
    sha = _commit(root, pack, data)
    rows = selected_committed_claims(root, sha, (ADDRESS, PACK+'#'+PEER,
        '.sensemaking/knowledge/other.json#goal:outside'), include_relations=True)
    view = rows[0]['selected_outgoing_relations']
    assert view['status'] == 'PARTIAL' and view['matching_row_count'] == 3
    assert view['omitted_count'] == 2 and view['peer_claim_ids'] == [PEER]
    assert [edge['id'] for edge in view['relations']] == ['rel:origin']
    assert 'selected_outgoing_relations' not in rows[2]
    assert not view['cross_pack_coverage_established']
