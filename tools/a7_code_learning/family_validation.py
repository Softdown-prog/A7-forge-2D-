"""Deterministic held-out windows, balanced across families within each group."""
from hashlib import sha256
from ..a7_execution_environment.workspace import canonical, require

POLICY = "family-round-robin-sha256-v1"


def heldout(index, split, group, *, instruction, limit=None, coverage=None):
    """A bounded sample takes one window per family before taking a second."""
    require(split in ("validation","test") and group in index.counts[split],
            "reserved evaluation split/group required")
    column = "subject" if instruction else "lang"
    fields = "ids,mask" if instruction else "ids"
    where = f"split=? AND {column}=?"
    params = (split,group)
    if limit is None:
        query = f"SELECT {fields},family,ordinal FROM windows WHERE {where} ORDER BY ordinal"
        policy = "all-ordinal-v1"
    else:
        require(type(limit) is int and limit > 0,"invalid evaluation budget")
        # Sort only keys, never whole BLOBs. An explicit cap is a hard limit.
        index._db.create_function("a7_rank",1,lambda key:sha256(
            canonical([POLICY,index.seed,split,group,key])).digest(),deterministic=True)
        query = f"""
            WITH chosen AS (
                SELECT ordinal, family,
                       row_number() OVER (PARTITION BY family ORDER BY a7_rank(ordinal),ordinal) AS turn
                FROM windows WHERE {where}
                ORDER BY turn,a7_rank(family),family LIMIT ?
            )
            SELECT {fields},w.family,w.ordinal FROM chosen c JOIN windows w
            ON w.ordinal=c.ordinal AND w.split=? AND w.{column}=?
            ORDER BY c.turn,a7_rank(c.family),c.family"""
        params += (limit*index.batch_size,split,group)
        policy = POLICY
    cursor = index._db.execute(query,params)
    counts = {}
    fingerprint = sha256(canonical([policy,split,group]))
    while rows := cursor.fetchmany(index.batch_size):
        for row in rows:
            family,ordinal = row[-2:]
            counts[family] = counts.get(family,0)+1
            fingerprint.update(canonical([family,ordinal]))
        yield index._pad([r[:2] if instruction else r[0] for r in rows])
    if coverage is not None:
        available = dict(index._db.execute(
            f"SELECT family,count(*) FROM windows WHERE {where} GROUP BY family",(split,group)))
        coverage.update(policy=policy,selected=counts,available=available,
                        missing=sorted(set(available)-set(counts)),sha256=fingerprint.hexdigest())
