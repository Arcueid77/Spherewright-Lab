"""Exactly one detached writer. Inputs are immutable files, never Python packets."""
from pathlib import Path
import sys,json,datetime as dt
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import startup_to_action as gate
from runtime import Runtime
from factory import Factory
from evidence import put

def create_adapter(runtime):
    if runtime.config.get('ownerSavedHomeContinuation') is True:
        sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'v0.7-release-candidate'/'scripts'))
        from owner_saved_home_factory import OwnerSavedHomeFactory
        return OwnerSavedHomeFactory(runtime)
    if runtime.config.get('continuationProfile') == 'rc07-saved-primary':
        sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'v0.7-release-candidate'/'scripts'))
        from primary_save_driver import PrimarySavedFactory
        return PrimarySavedFactory(runtime)
    if runtime.config.get('recoveryProfile') == 'latest-saved-continuation':
        sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'v0.7-release-candidate'/'scripts'))
        from latest_save_driver import LatestSaveFactory
        return LatestSaveFactory(runtime)
    return Factory(runtime)

def main():
    config,config_sha,output=sys.argv[1:]
    runtime=Runtime(config,config_sha,output);adapter=create_adapter(runtime)
    def emit(value):
        with (runtime.output/'timings.private.jsonl').open('a',encoding='utf-8') as f:
            f.write(json.dumps(dict(atUtc=dt.datetime.now(dt.timezone.utc).isoformat(),**value))+'\n');f.flush()
    try:
        report=gate.run(adapter,emit)
        runtime.put('startup-report.private.json',gate.asdict(report))
        if not report.passed and hasattr(adapter,'retain_healthy_world_after_startup_failure'):
            adapter.retain_healthy_world_after_startup_failure(report)
    finally:
        if adapter.c is not None:
            closed=adapter.c.close();closed['priorRpcCount']=adapter.prior_rpc_count
            runtime.put('client-close.private.json',closed)

if __name__=='__main__':main()
