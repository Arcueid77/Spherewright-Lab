"""Append-only private evidence and read-only exact Native file proof."""
from pathlib import Path
import pathlib,datetime as dt,hashlib,importlib.util,json,os,struct,tempfile,time
from collections.abc import Mapping
NATIVE='0.10.35.29151'
MAX_ADDITIONAL_READONLY_OBSERVERS=256
def need(ok,why):
    if not ok: raise RuntimeError(why)
require=need
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))

def actual_prior_rpc_count(prior,closed):
    """Carry nested caller counts from their original attachment receipt."""
    base=closed.get('priorRpcCount',0)
    source=Path(prior)/'run-config-reference.private.json'
    if 'priorRpcCount' not in closed and source.exists():
        reference=read(source)
        need(sha(reference['path'])==reference['sha256'].upper(),'original_caller_config_changed')
        config=read(reference['path']);base=config.get('priorRpcCount',0)
        need(closed['maximumRequests']==config['maximumRpc']-base,'original_caller_allowance_mismatch')
    proof=Path(prior)/'attached-existing-session.private.json'
    if proof.exists():
        attached=read(proof);observed=attached['priorRpcCount']
        need(attached['passed'] and attached['noStartupClockReset'] and observed>=base,
             'attached_prior_rpc_accounting_unproved')
        base=observed
    count=closed['requestCount']
    need(type(base)is int and base>=0 and type(count)is int and count>=0,'actual_rpc_counts_invalid')
    return base+count

def verified_additional_readonly_rpc_count(references, already_counted_paths=()):
    """Add complete, distinct read-only clients without changing old receipts."""
    from contracts import is_read_tool
    need(isinstance(references, (list, tuple)) and len(references) <= MAX_ADDITIONAL_READONLY_OBSERVERS,
         'additional_observer_list_invalid')
    seen = {str(Path(path).resolve()).casefold() for path in already_counted_paths}
    total = 0
    for ref in references:
        need(isinstance(ref, Mapping), 'additional_observer_reference_invalid')
        files = {}
        need(('complete' in ref) != ('failure' in ref), 'additional_observer_outcome_ambiguous')
        outcome = 'complete' if 'complete' in ref else 'failure'
        for label in ('close', outcome, 'events', 'rpc'):
            entry = ref.get(label)
            need(isinstance(entry, Mapping) and isinstance(entry.get('path'), str)
                 and isinstance(entry.get('sha256'), str), 'additional_observer_reference_incomplete')
            path = Path(entry['path']).resolve()
            need(path.is_file() and sha(path) == entry['sha256'].upper(), 'additional_observer_evidence_changed')
            files[label] = path
        root = files['close'].parent
        expected_outcome = 'read-only-complete.private.json' if outcome == 'complete' else 'read-only-failure.private.json'
        need(files['close'].name == 'client-close.private.json' and files[outcome] == root/expected_outcome
             and files['events'] == root/'client'/'client-events.private.jsonl'
             and files['rpc'] == root/'client'/'rpc.jsonl', 'additional_observer_evidence_mixed')
        key = str(files['events']).casefold()
        need(key not in seen, 'additional_observer_already_counted')
        seen.add(key)
        closed, completed = read(files['close']), read(files[outcome])
        count = closed.get('requestCount')
        # Some older observer receipts omit save/load counters. Their absence
        # is acceptable only because every dispatched RPC is independently
        # counted and checked against the read-only allowlist below.
        need(type(count) is int and count > 0 and closed.get('normalEof') is True
             and closed.get('processExitCode') == 0 and closed.get('readerThreadsStopped') is True
             and closed.get('phaseClosed') is True
             and (completed.get('passed') is True and all(completed.get(key) == 0 for key in ('gameCommits', 'prepares'))
                  and all(completed.get(key, 0) == 0 for key in ('saves', 'loads'))
                  if outcome == 'complete' else isinstance(completed.get('error'), str) and bool(completed['error'])
                       and completed.get('gameCommits') == 0 and completed.get('prepares') == 0)
             and completed.get('noGameWriterCreated') is True, 'additional_observer_not_closed_read_only')
        dispatches = []
        with files['events'].open(encoding='utf-8') as stream:
            for line in stream:
                event = json.loads(line)
                if event.get('kind') == 'request_dispatch': dispatches.append(event.get('requestCount'))
        need(dispatches == list(range(1, count + 1)), 'additional_observer_dispatch_count_mismatch')
        requests = 0
        with files['rpc'].open(encoding='utf-8') as stream:
            for line in stream:
                row = json.loads(line); request = row.get('request') or {}; method = request.get('method')
                need(method in ('initialize', 'tools/list', 'resources/list', 'resources/read', 'tools/call'),
                     'additional_observer_request_not_read_only')
                if method == 'tools/call':
                    need(is_read_tool((request.get('params') or {}).get('name', '')),
                         'additional_observer_request_not_read_only')
                requests += 1
        need(requests == count, 'additional_observer_rpc_count_mismatch')
        total += count
    return total

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest().upper()
def put(p,x):
    with Path(p).open('x',encoding='utf-8') as f:
        json.dump(json_value(x),f,ensure_ascii=False,indent=2,allow_nan=False);f.flush();os.fsync(f.fileno())
def put_atomic(p,x):
    """Publish a complete create-once file while concurrent readers are active."""
    target=Path(p)
    data=json.dumps(json_value(x),ensure_ascii=False,indent=2,allow_nan=False).encode('utf-8')
    descriptor,temporary=tempfile.mkstemp(prefix=target.name+'.',suffix='.publishing',dir=target.parent)
    try:
        with os.fdopen(descriptor,'wb') as stream:
            stream.write(data);stream.flush();os.fsync(stream.fileno())
        if os.name=='nt':os.rename(temporary,target)
        else:os.link(temporary,target)
    finally:
        if Path(temporary).exists():Path(temporary).unlink()
def publish_next_plan(output,sequence,plan_path,requires_completed=None):
    need(type(sequence)is int and sequence>0,'positive_plan_sequence_required')
    plan=Path(plan_path).resolve();read(plan)
    envelope=dict(path=str(plan),sha256=sha(plan))
    if requires_completed is not None:
        need(type(requires_completed)is int and 0<requires_completed<sequence,'invalid_plan_predecessor')
        envelope['requiresCompletedPlanSequence']=requires_completed
    put_atomic(Path(output)/f'next-plan-{sequence:03d}.private.json',envelope)
def read_published(p):
    """Bound the incomplete-JSON interval of older streaming publishers."""
    deadline=time.monotonic()+5
    while True:
        try:return read(p)
        except (json.JSONDecodeError,UnicodeDecodeError):
            if time.monotonic()>=deadline:raise
            time.sleep(.05)
def json_value(x):
    if isinstance(x,Mapping):return {k:json_value(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [json_value(v) for v in x]
    return x
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def native_file_proof(path, expected_identity, include_world_identity=False):
    """Bounded ordinary file read; mirrors the audited v7/v13 identity prefix,
    then independently hashes the complete file and the canonical lease proof.
    No account value or save identity is returned or printed.
    """
    path = pathlib.Path(path)
    before = path.stat()
    require(52 <= before.st_size <= 64 * 1024 * 1024, 'Primary file outside bounded native prefix size.')
    raw = path.read_bytes()
    after = path.stat()
    require(before.st_size == after.st_size == len(raw) and before.st_mtime_ns == after.st_mtime_ns,
            'Native file changed during full-file verification.')
    at = 0

    def read(count):
        nonlocal at
        require(0 <= count <= len(raw) - at, 'Truncated native identity prefix.')
        value = raw[at:at + count]
        at += count
        return value

    def number(fmt):
        return struct.unpack(fmt, read(struct.calcsize(fmt)))[0]

    def string_bytes(maximum):
        length = 0
        for index in range(5):
            byte = number('<B')
            require(index != 4 or byte & 0xf0 == 0, 'Invalid native string bound.')
            length |= (byte & 0x7f) << (index * 7)
            if byte & 0x80 == 0:
                require((index == 0 or byte != 0) and length <= maximum, 'Noncanonical native string bound.')
                return read(length)
        raise RuntimeError('Invalid native string prefix.')

    def skip_account():
        require(number('<i') == 0, 'Unsupported native account prefix.')
        read(12)
        string_bytes(4096)

    require(read(6) == b'VFSAVE' and number('<q') == len(raw) and number('<i') == 7, 'Unsupported native save header.')
    sandbox, peaceful = number('<B'), number('<B')
    require(sandbox == 0 and peaceful == 1, 'Original peaceful ordinary world required.')
    version = '.'.join(str(number('<i')) for _ in range(4))
    tick, saved_ticks = number('<q'), number('<q')
    require(version == NATIVE and tick >= 0 and saved_ticks >= 0, 'Exact same-Native file required.')
    screenshot = number('<i')
    require(0 <= screenshot <= 16 * 1024 * 1024, 'Native screenshot prefix exceeds bound.')
    read(screenshot)
    skip_account()
    read(8)
    require(number('<i') == 13 and number('<i') == 23, 'Unsupported native data/patch tuple.')
    skip_account()
    require(string_bytes(1024).decode('utf-8', errors='strict') == expected_identity,
            'Primary embedded identity differs from original owned world.')
    require(number('<i') == 10, 'Unsupported native descriptor prefix.')
    saved = dt.datetime(1, 1, 1, tzinfo=dt.timezone.utc) + dt.timedelta(microseconds=saved_ticks // 10)
    written = dt.datetime.fromtimestamp(after.st_mtime_ns // 1000000000, dt.timezone.utc)
    # DateTimeOffset's invariant default form used by CanonicalStateHash.Append.
    def invariant_stamp(value):
        return value.strftime('%m/%d/%Y %H:%M:%S') + ' +00:00'
    content_hash = hashlib.sha256(raw).hexdigest().upper()
    fields = ['action-v1', 'verified-owned-last-exit-v1', str(len(raw)), str(tick), invariant_stamp(saved),
              version, 'True', 'False', 'True', str(at), invariant_stamp(written), content_hash]
    canonical = ''.join(str(len(value)) + ':' + value + '|' for value in fields)
    proof = dict(gameTick=tick, bytes=len(raw), sha256=content_hash,
                 fingerprint='sha256:' + hashlib.sha256(canonical.encode('utf-8')).hexdigest())
    if include_world_identity:
        # Matches OwnedSaveRecoveryLease.ReadNativeWorldIdentity for researched
        # GameDesc v10. Expose only the hash, never creation fields or seed.
        descriptor = read(44)
        creation_ticks = struct.unpack_from('<q', descriptor, 0)[0]
        stars = struct.unpack_from('<i', descriptor, 32)[0]
        require(0 < creation_ticks <= 3155378975999999999 and stars > 0,
                'Native world creation descriptor is invalid.')
        proof['nativeWorldIdentitySha256'] = hashlib.sha256(descriptor).hexdigest().upper()
    return proof
