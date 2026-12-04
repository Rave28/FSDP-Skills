"""Publish complete local bytes without overwriting an existing destination.

Trusted local directory, atomic hard links. Not a remote exactly-once protocol
or a directory-fsync/power-loss durability guarantee.
"""
import os
from pathlib import Path
import sys
import tempfile


def publish_new_bytes(path, data):
    if not isinstance(data, bytes):
        raise TypeError('Expected complete bytes before publication')
    target = Path(path)
    staged = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', dir=target.parent,
                                         prefix='.ack-stage-', delete=False) as f:
            staged = Path(f.name)
            if f.write(data) != len(data):
                raise OSError('Short staging write')
            f.flush()
            os.fsync(f.fileno())
        # Unlike replace(), link() cannot clobber a destination that exists.
        os.link(staged, target)
    finally:
        if staged is not None:
            try:
                staged.unlink()
            except FileNotFoundError:
                pass
            except OSError as exc:
                # Cleanup failure does not undo a completed link. Report the
                # orphan explicitly without turning a successful publication
                # into an apparent failure; never delete the final path.
                try:
                    print(f'WARNING: staging cleanup failed: {staged}: {exc}',
                          file=sys.stderr)
                except OSError:
                    pass

