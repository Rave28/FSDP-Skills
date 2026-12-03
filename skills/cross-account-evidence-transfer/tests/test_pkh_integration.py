"""Expose the original PKH contract suite through the existing owner CI test discovery."""
import importlib.util
from pathlib import Path
import sys


def load_tests(loader, tests, pattern):
    scripts = Path(__file__).resolve().parents[1] / 'scripts'
    sys.path.insert(0, str(scripts))
    try:
        spec = importlib.util.spec_from_file_location('pkh_packet_contract_tests', scripts / 'test_pkh.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return loader.loadTestsFromModule(module)
    finally:
        sys.path.remove(str(scripts))
