import pathlib

import pytest
from factories import Project

from subedit.infrastructure import language_id_for
from subedit.presentation.harnesses import ShellCommand
from subedit.presentation.shell_readers import CommitReader


def writes_of(directory: pathlib.Path, command: str) -> list[str | None]:
    return [written.read() for written in CommitReader().written_texts(ShellCommand(command, directory))]


@pytest.mark.parametrize(
    'command',
    [
        'git commit -m "Add the parser"',
        'git add . && git commit -F message.txt',
        'git -c core.editor=true commit --amend',
    ],
)
def test_a_commit_command_hands_back_the_message_just_committed(repository: Project, command: str) -> None:
    repository.git('commit', '-q', '--allow-empty', '-m', 'Add the parser')

    assert writes_of(repository.root, command) == ['Add the parser\n\n']


def test_git_dash_c_moves_where_the_commit_ran(repository: Project, tmp_path_factory: pytest.TempPathFactory) -> None:
    repository.git('commit', '-q', '--allow-empty', '-m', 'Add the parser')
    elsewhere = tmp_path_factory.mktemp('elsewhere')

    assert writes_of(elsewhere, f'git -C {repository.root} commit -m x') == ['Add the parser\n\n']


@pytest.mark.parametrize('command', ['git log --grep commit', 'echo commit', 'git commit-tree HEAD^{tree}'])
def test_other_commands_write_nothing(repository: Project, command: str) -> None:
    repository.git('commit', '-q', '--allow-empty', '-m', 'Add the parser')

    assert writes_of(repository.root, command) == []


def test_a_commit_command_that_made_no_commit_writes_nothing(repository: Project) -> None:
    repository.git('checkout', '-q', '-b', 'topic')

    assert writes_of(repository.root, 'git commit -m x') == []


def test_the_message_is_read_as_a_committed_message_of_this_working_tree(repository: Project) -> None:
    repository.git('commit', '-q', '--allow-empty', '-m', 'Add the parser')
    (written,) = CommitReader().written_texts(ShellCommand('git commit', repository.root))

    assert written.path.parent.parent == repository.root.resolve()
    assert language_id_for(written.path) == 'git-committed'
    assert 'git commit --amend --only -F -' in (written.write_back('Add the parser\n') or '')
