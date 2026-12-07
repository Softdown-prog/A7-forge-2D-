"""Explicit intermediate landmarks and unobservable intervals."""


def validate_anchors(annotations, masks, seeds, point):
    """Return indexed overrides; every override belongs to an existing track."""
    values = annotations.get('anchors', [])
    if not isinstance(values, list) or len(values) > 256:
        raise ValueError('Expected 0..256 intermediate anchors')
    starts = {(s['action'], s['name']):s['index'] for s in seeds}
    result = {}
    for anchor in values:
        if not isinstance(anchor, dict):
            raise ValueError('Invalid intermediate anchor')
        action, name, index, status = (anchor.get(k) for k in ('action','name','index','status'))
        if not isinstance(action,str) or not isinstance(name,str) or type(index) is not int or (action,name) not in starts or (action,index) not in masks or index <= starts[action,name]:
            raise ValueError('Anchor must follow an existing seed in the same action')
        key = (action,name,index)
        if key in result:
            raise ValueError('Duplicate intermediate anchor')
        fields = {'action','name','index','status'}
        if status == 'manual' and set(anchor) == fields | {'point'}:
            p = point(anchor['point'])
            if p not in masks[action,index]:
                raise ValueError('Anchor outside foreground: '+name)
            result[key] = {'index':index,'status':'manual','point':list(p)}
        elif status == 'unobservable' and set(anchor) == fields:
            result[key] = {'index':index,'status':'unobservable'}
        else:
            raise ValueError('Invalid anchor status or fields')
    return result
