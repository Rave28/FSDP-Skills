"""Declared prompt registry contracts; no storage, native UI or execution."""
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

LANGS = ('ar', 'en', 'fr')
ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
TRIGGERS = ('/prompts', 'prompts', 'prompt library', '\u0628\u0631\u0648\u0645\u0628\u062a\u0627\u062a', 'biblioth\u00e8que de prompts')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':')).encode('utf-8')).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def word(value):
    return isinstance(value, str) and bool(ID.fullmatch(value))


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def is_menu_request(text):
    # Exact standalone aliases only. The caller handles contextual requests.
    return isinstance(text, str) and text.strip().casefold() in TRIGGERS


def validate(registry):
    need(isinstance(registry, dict) and set(registry) == {'schema','registry_id','scope','revision','entries'}, 'registry fields')
    need(type(registry['schema']) is int and registry['schema'] == 1, 'schema')
    need(word(registry['registry_id']) and nonblank(registry['scope']), 'identity or scope')
    need(type(registry['revision']) is int and registry['revision'] > 0, 'revision')
    need(isinstance(registry['entries'], list), 'entries')
    seen = set()
    for e in registry['entries']:
        need(isinstance(e, dict) and set(e) == {'id','category','variants'}, 'entry fields')
        need(word(e['id']) and e['id'] not in seen and word(e['category']), 'entry identity')
        seen.add(e['id'])
        v = e['variants']
        need(isinstance(v, dict) and bool(v) and set(v) <= set(LANGS), 'variants')
        for x in v.values():
            need(isinstance(x, dict) and set(x) == {'title','prompt'} and all(nonblank(a) for a in x.values()), 'variant text')
    return registry


def admitted(registry, scopes):
    validate(registry)
    need(isinstance(scopes, (list, tuple, set)) and registry['scope'] in scopes, 'scope not admitted')


def menu(registry, scopes, locale, category=None):
    admitted(registry, scopes)
    need(locale in LANGS, 'locale')
    need(category is None or word(category), 'category')
    items = []
    for e in registry['entries']:
        if category is not None and e['category'] != category:
            continue
        lang = locale if locale in e['variants'] else ('en' if 'en' in e['variants'] else sorted(e['variants'])[0])
        binding = dict(registry_id=registry['registry_id'], scope=registry['scope'],
                       prompt_id=e['id'], locale=lang, entry_sha256=digest(e))
        items.append(dict(binding=binding, category=e['category'], **e['variants'][lang]))
    return dict(items=items, selection_effect='PREVIEW_ONLY', execution_performed=False)


def resolve(registry, scopes, binding):
    admitted(registry, scopes)
    need(isinstance(binding, dict) and set(binding) == {'registry_id','scope','prompt_id','locale','entry_sha256'}, 'binding fields')
    need(binding['registry_id'] == registry['registry_id'] and binding['scope'] == registry['scope'], 'registry changed')
    need(binding['locale'] in LANGS, 'locale')
    e = next((e for e in registry['entries'] if e['id'] == binding['prompt_id']), None)
    if e is None or digest(e) != binding['entry_sha256'] or binding['locale'] not in e['variants']:
        return dict(status='REFRESH_SELECTION', execution_performed=False)
    return dict(status='REQUEST_READY', prompt=e['variants'][binding['locale']]['prompt'],
                binding=copy.deepcopy(binding), execution_performed=False, authority_granted=False)


def propose_update(registry, scopes, expected_sha256, operation, entry):
    admitted(registry, scopes)
    need(registry['scope'] != 'public' and registry['registry_id'] != 'aid-starters', 'immutable starters')
    need(digest(registry) == expected_sha256, 'stale registry')
    need(operation in ('put','remove'), 'operation')
    target = entry.get('id') if isinstance(entry, dict) else None
    need(word(target), 'entry identity')
    new = copy.deepcopy(registry)
    pos = next((i for i,e in enumerate(new['entries']) if e['id'] == target), None)
    if operation == 'remove':
        need(set(entry) == {'id'} and pos is not None, 'missing entry or invalid removal')
        del new['entries'][pos]
    elif pos is None:
        new['entries'].append(copy.deepcopy(entry))
    else:
        new['entries'][pos] = copy.deepcopy(entry)
    new['revision'] += 1
    validate(new)
    return dict(registry=new, sha256=digest(new), saved=False)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--registry',type=Path,default=Path(__file__).resolve().parents[1]/'references/prompt-starters.json')
    p.add_argument('--scope',default='public',help='explicitly admitted scope (not authorization)')
    p.add_argument('--locale',choices=LANGS,default='en'); p.add_argument('--category')
    a=p.parse_args()
    print(json.dumps(menu(json.loads(a.registry.read_text(encoding='utf-8')),[a.scope],a.locale,a.category),ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()
