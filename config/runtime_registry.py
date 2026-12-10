"""Run-local evidence registry. No customer data is written to disk."""
import os
from config.tenant_loader import active

_records = {}
_features = {}

def remember(kind, ref, *, created=False):
    if active():
        _records.setdefault(kind, {})[ref] = bool(created) or _records.get(kind, {}).get(ref, False)

def feature_seen(name):
    _features[name] = True

def summary():
    return {'record_counts': {k: len(v) for k,v in _records.items()}, 'created_counts': {k: sum(v.values()) for k,v in _records.items()}, 'visible_features': dict(_features)}

def discover_features(page):
    for name in ('Forms','Transactions','Screening'):
        if page.get_by_role('link', name=name, exact=True).count() and page.get_by_role('link', name=name, exact=True).first.is_visible():
            feature_seen(name.lower())
    return dict(_features)


def created_refs(kind):
    return tuple(ref for ref, created in _records.get(kind, {}).items() if created)
