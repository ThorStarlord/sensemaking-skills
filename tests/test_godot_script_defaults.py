"""Narrow source-default relationships, not effective Godot values."""
import subprocess

import pytest

from sensemaking_skills.semantic_architecture.godot_script_defaults import (
    build_script_default_context, scan_literal_export_defaults,
)


def test_plain_export_defaults_and_unassessed_variants():
    raw = (b'extends Node\r\n@export var hp: float = 90.0 # initial\r\n'
           b'@export var speed := -2.5e1\r\n@export var ready: bool = true\r\n'
           b'@export var hp = 100\r\n@export var dynamic = DEFAULT\r\n'
           b'@export_range(0, 1) var other := 0.5\r\n\t@export var other := 1\r\n')
    rows = {row['property']: row for row in scan_literal_export_defaults(
        raw, ('hp', 'speed', 'ready', 'dynamic', 'other'))['properties']}
    assert rows['hp']['assessment'] == 'MULTIPLE_PLAIN_EXPORT_DECLARATIONS'
    assert rows['hp']['declaration_lines'] == [2, 5]
    assert rows['hp']['authored_default'] is None
    assert rows['speed']['authored_default'] == '-2.5e1'
    assert rows['ready']['authored_default'] == 'true'
    assert rows['dynamic']['assessment'] == 'UNSUPPORTED_PLAIN_EXPORT_DEFAULT'
    assert rows['other']['assessment'] == 'NO_RECOGNIZED_PLAIN_EXPORT_DECLARATION'
    oversized = scan_literal_export_defaults(b'@export var hp = ' + b'1'*129, ('hp',))
    assert oversized['properties'][0]['assessment'] == 'UNSUPPORTED_PLAIN_EXPORT_DEFAULT'


@pytest.mark.parametrize('raw', [b'"""\n@export var hp = 1\n"""', b'\xff', b'\0', b'\\\n@export var hp = 1'])
def test_unsupported_lexical_context_is_not_assessed(raw):
    result = scan_literal_export_defaults(raw, ('hp',))
    assert result['assessment'] == 'NOT_ASSESSED' and not result['properties']


def test_literal_script_binding_and_unavailable_overlay(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(root), *args]).decode().strip()
    git('init', '-q')
    (root/'actor.gd').write_text('@export var hp: float = 90.0\n')
    git('add', '.')
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'base')
    sha = git('rev-parse', 'HEAD')
    def context(reader, path='actor.gd'):
        return build_script_default_context(root, sha, path, ('hp',), reader, {}, [], [])
    base = context(lambda _: None)
    assert base['base_script_defaults']['properties'][0]['authored_default'] == '90.0'
    assert base['candidate_script_defaults']['assessment'] == 'NOT_ASSESSED'
    assert base['candidate_script_defaults']['source_origin'] == 'NOT_ASSESSED'
    assert context(lambda _: None, 'absent.gd')['base_script_defaults']['reason'] == 'BASE_SCRIPT_NOT_REGULAR'
    with pytest.raises(ValueError, match='disagrees with literal BASE'):
        context(lambda _: b'@export var hp = 10\n')


def test_changed_script_must_match_verified_patch_identity(tmp_path):
    root = tmp_path / 'repo'
    root.mkdir()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(root), *args]).decode().strip()
    git('init', '-q')
    (root/'actor.gd').write_text('@export var hp = 90\n')
    git('add', '.')
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'base')
    sha = git('rev-parse', 'HEAD')
    with pytest.raises(ValueError, match='disagrees with verified patch bytes'):
        build_script_default_context(root, sha, 'actor.gd', ('hp',), lambda _: b'@export var hp = 30\n',
                                     {'actor.gd': {'before_sha256': 'wrong', 'after_sha256': 'wrong'}}, [], [])
