"""Caller regressions: actual DTO shape, unaccepted refusals and original-action ownership."""
from pathlib import Path
import copy
import sys,unittest,tempfile,json,subprocess
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parent/'live'))
from contracts import ordinary_owned_resume_echo,powered_consumers_share_network,paused_failed_cut,validate_steps,resume_admission_echo,validate_native_calls,strict_native_player_idle,fully_observed_dry_surface,observed_short_crossing_dry_landing,native_warper_auto_supply_enabled,observed_item_count
from contracts import home_quarantine_saved_after_recovery
from driver import Live,ToolRefused,AcceptedActionFailure,NativePreacceptanceRefusal
from factory import Factory,resolve_refs,move_arguments_for_observed_mode,remaining_material_for_action
from runtime import freeze,Runtime

class LiveDriverTests(unittest.TestCase):
 def test_explicit_home_discard_requires_the_exact_durable_tick_and_observed_loss(self):
  mode='resume_home_primary_after_discard'
  config=dict(recoveryMode=mode,homePrimaryDiscardHandoff={'bound':True},sourceRole='primary',
    planetId=104,sourceTick=120,discardObservedGameTick=150,expectedNativeVersion='same')
  plan=dict(prepared=True,recoveryMode=mode,expectedPlanetId=104,sourceGameVersion='same',targetGameVersion='same',
    exactEmbeddedIdentityVerified=True,recoveryEvidenceVersion=1,candidateGameTick=120,minimumGameTick=120,
    discardedUnstoredProgressGameTicks=30,userConfirmationRequired=True,commitAllowedNow=False,
    commitBlockers=[dict(code='USER_CONFIRMATION_REQUIRED')],opensSavedWorldOnly=False,newChargingProhibited=True,
    remotePrimaryRecoveryAuthorizationUsed=False,confirmationDigest='synthetic-plan')
  self.assertTrue(ordinary_owned_resume_echo(config,plan))
  for mismatch in (dict(candidateGameTick=119),dict(discardedUnstoredProgressGameTicks=31),dict(opensSavedWorldOnly=True)):
   self.assertFalse(ordinary_owned_resume_echo(config,dict(plan,**mismatch)))

 def test_home_quarantine_can_use_paired_current_saves_only_after_exact_native_pause(self):
  old=dict(recoveryProfile='ordinary-owned-home',recoveryMode='default',sourceRole='primary',planetId=104,
    expectedNativeVersion='test-native',sourceTick=100,spentGameTicks=400,originalActionsReconciled=False,
    originalUnknownActionsNeverReplayed=['earlier'],returnReserveGameTicks=10,cleanupReserveGameTicks=5,
    nativeAssemblySha256='native')
  new=dict(old,sourceRole='lastExit',quarantinedDefaultLastExit=True,sourceTick=125,spentGameTicks=425,
    originalQuarantineMinimumTick=110,originalUnknownActionsNeverReplayed=['earlier','quarantined'])
  loaded=dict(sessionId='same-world',gameLoaded=True,ownedBySpherewright=True,writesAllowed=True,
    gameTick=101,localPlanetId=104,gameVersion='test-native')
  action=dict(sessionId='same-world',actionId='quarantined',terminal=True,state='outcome_unknown',
    succeeded=False,completedAtGameTick=110)
  cut=dict(session=dict(loaded,writesAllowed=False,gameTick=125,writeQuarantineActionId='quarantined',
    writeBlockers=[dict(code='WRITE_SUBSYSTEM_QUARANTINED')]),player=dict(sessionId='same-world',
    capturedAtGameTick=125,nativeLocalControlEnergy=dict(blockers=['native_paused_not_execution_ready'])))
  menu=dict(sessionId='same-world',actionId='preserved-menu',actionKind='return-to-main-menu',terminal=True,
    succeeded=True,state='completed',completedAtGameTick=125,mainMenuReturnReadback=dict(normalSaveConfirmed=True,
    completeSaveVerified=True,nativeEndRequested=True,mainMenuVerified=True,savedGameTick=125))
  stopped=dict(passed=True,gameStopped=True)
  backup=dict(complete=True,verified=True,latest=dict(primary=dict(gameTick=125),lastExit=dict(gameTick=125)))
  self.assertTrue(home_quarantine_saved_after_recovery(new,old,loaded,action,cut,menu,stopped,backup))
  for no_proof in (dict(cut,player=dict(cut['player'],nativeLocalControlEnergy={})),
       dict(cut,session=dict(cut['session'],writeQuarantineActionId='different'))):
   self.assertFalse(home_quarantine_saved_after_recovery(new,old,loaded,action,no_proof,menu,stopped,backup))
  older_last_exit=dict(backup,latest=dict(primary=dict(gameTick=125),lastExit=dict(gameTick=124)))
  self.assertFalse(home_quarantine_saved_after_recovery(new,old,loaded,action,cut,menu,stopped,older_last_exit))

 def test_native_action_material_policy_retains_unresolved_reservations(self):
  old=dict(materialCeilings={'2107':29})
  self.assertEqual(1,remaining_material_for_action(old,{2107:28},{},2107,2))
  granted=dict(old,constructionMaterialPolicy='native_action_budget')
  self.assertEqual(2,remaining_material_for_action(granted,{2107:28},{},2107,2))
  with self.assertRaisesRegex(RuntimeError,'unsettled_material_reservation'):
   remaining_material_for_action(granted,{2107:28},{'unknown':dict(itemId=2011,count=1)},2107,2)
  with self.assertRaisesRegex(RuntimeError,'unknown_material_policy'):
   remaining_material_for_action(dict(old,constructionMaterialPolicy='other'),{}, {},2107,1)

 def test_cleanly_closed_caller_preserves_only_its_exact_quarantined_unknown(self):
  from preserve_quarantined import closed_caller_for_preservation
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);closed=dict(normalEof=True,processExitCode=0,readerThreadsStopped=True,requestCount=8)
   (root/'client-close.private.json').write_text(json.dumps(closed))
   (root/'move-accepted.private.json').write_text(json.dumps(dict(actionId='original')))
   terminal=root/'terminal-original.private.json';terminal.write_text(json.dumps(dict(terminal=True,state='completed')))
   self.assertEqual(closed,closed_caller_for_preservation(root))
   terminal.write_text(json.dumps(dict(terminal=True,state='outcome_unknown')))
   with self.assertRaisesRegex(RuntimeError,'accepted_action_not_terminally_known'):closed_caller_for_preservation(root)
   with self.assertRaisesRegex(RuntimeError,'accepted_action_not_terminally_known'):closed_caller_for_preservation(root,'different')
   self.assertEqual(closed,closed_caller_for_preservation(root,'original'))
   terminal.unlink()
   with self.assertRaisesRegex(RuntimeError,'accepted_action_terminal_missing'):closed_caller_for_preservation(root)
   (root/'client-close.private.json').write_text(json.dumps(dict(closed,normalEof=False)))
   with self.assertRaisesRegex(RuntimeError,'original_caller_not_cleanly_closed'):closed_caller_for_preservation(root)

 def test_drift_move_uses_fresh_walk_when_player_has_already_landed(self):
  args=dict(targetX=1,allowPassiveDrift=True)
  self.assertEqual(dict(targetX=1),move_arguments_for_observed_mode(args,dict(movementState='Walk',isFlying=False)))
  self.assertEqual(args,move_arguments_for_observed_mode(args,dict(movementState='Drift',isFlying=False)))
  self.assertEqual(args,move_arguments_for_observed_mode(args,dict(movementState='Fly',isFlying=True)))
  self.assertEqual(args,move_arguments_for_observed_mode(args,None))
  self.assertEqual(dict(targetX=1),move_arguments_for_observed_mode(dict(targetX=1),dict(movementState='Walk',isFlying=False)))

 def test_failed_loaded_resume_preservation_binds_exact_original_session(self):
  from preserve_quarantined import original_session_for_preservation
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);path=root/'terminal-original.private.json'
   receipt=dict(actionId='original',actionKind='resume-owned-game',terminal=True,state='action_failed',succeeded=False,sessionId='same')
   path.write_text(json.dumps(receipt));self.assertEqual(receipt,original_session_for_preservation(root,'original'))
   for key,value in [('state','outcome_unknown'),('actionKind','move'),('succeeded',True),('sessionId','')]:
    changed=dict(receipt);changed[key]=value;path.write_text(json.dumps(changed))
    with self.subTest(key=key),self.assertRaisesRegex(RuntimeError,'failed_resume_session_unproved'):
     original_session_for_preservation(root,'original')
 def test_energy_wait_polls_at_the_declared_bounded_interval_and_keeps_idle_proof(self):
  from unittest.mock import patch
  player=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text())['player']
  first=dict(player,coreEnergy=100);second=dict(player,coreEnergy=200)
  a=Factory.__new__(Factory);a.ctx=dict(planetId=402);a.state=lambda:None;observed=iter([first,second]);a.player=lambda:next(observed)
  recorded=[];a.runtime=SimpleNamespace(put=lambda name,value:recorded.append((name,value)))
  step=dict(kind='wait-player-still',role='charge',maximumSeconds=60,pollSeconds=15,minimumCoreEnergy=200)
  validate_steps([step])
  with patch('factory.time.monotonic',side_effect=[0,0,0,1]),patch('factory.time.sleep') as sleep:
   self.assertIs(second,a.step(step))
  sleep.assert_called_once_with(15);self.assertEqual('charge-physical-still.private.json',recorded[0][0])
  for change in (dict(pollSeconds=0),dict(pollSeconds=31),dict(maximumSeconds=0),dict(minimumCoreEnergy=float('nan'))):
   with self.assertRaisesRegex(ValueError,'bounded_player_observation_required'):validate_steps([dict(step,**change)])

 def test_generator_stock_uses_buffered_items_and_never_loaded_heat_or_power(self):
  generator=dict(componentKind='power-generator',itemId=2211,
   buffers=[dict(itemId=1802,count=6750,countUnit='joules_per_tick',unitsPerItem=0)],
   fuelPowerState=dict(state='observed',bufferedFuelItemId=1802,bufferedFuelCount=5,
    loadedFuelEnergyJoules=500000000,generatedEnergyPerTick=6750))
  self.assertEqual(5,observed_item_count(generator,1802))
  self.assertEqual(0,observed_item_count(generator,1801))
  generator['fuelPowerState']['bufferedFuelCount']=0
  self.assertEqual(0,observed_item_count(generator,1802))
  generator['fuelPowerState']['state']='unavailable'
  with self.assertRaisesRegex(ValueError,'generator_fuel_stock_unobserved'):observed_item_count(generator,1802)

 def test_default_quarantined_last_exit_rejects_a_primary_source_before_backup_reads(self):
  from unittest.mock import patch
  runtime=Runtime.__new__(Runtime)
  runtime.config=dict(recoveryProfile='ordinary-owned-home',recoveryMode='default',
   quarantinedDefaultLastExit=True,sourceRole='primary',backupManifest='synthetic-backup')
  with patch('runtime.read',side_effect=RuntimeError('backup_read_reached')):
   with self.assertRaisesRegex(RuntimeError,'quarantined_default_source_role_mismatch'):
    runtime.verify_backup()
   runtime.config['quarantinedDefaultLastExit']=False
   with self.assertRaisesRegex(RuntimeError,'backup_read_reached'):
    runtime.verify_backup()
   runtime.config.update(quarantinedDefaultLastExit=True,sourceRole='lastExit')
   with self.assertRaisesRegex(RuntimeError,'backup_read_reached'):
    runtime.verify_backup()

 def test_device_belt_rejects_unsupported_source_binding_before_native_calls(self):
  for source in (7,'built-tail',None):
   with self.subTest(source=source):
    with self.assertRaisesRegex(ValueError,'native_bound_belt_to_device_unsupported'):
     validate_steps([dict(kind='build-belt-to-device',role='input',source=source,destination=9,
       starts=[dict(x=0,y=200,z=0)],maximumNewBelts=12)])

 def test_install_alias_uses_observed_directory_identity(self):
  from install_preflight import same_installation_directory
  from unittest.mock import patch
  with tempfile.TemporaryDirectory() as directory:
   first=Path(directory)/'registered';second=Path(directory)/'package-alias'
   first.mkdir();second.mkdir()
   with patch.object(Path,'samefile',return_value=True) as identity:
    self.assertTrue(same_installation_directory(second,first))
    identity.assert_called_once_with(first)

 def test_install_alias_rejects_distinct_or_missing_directories(self):
  from install_preflight import same_installation_directory
  with tempfile.TemporaryDirectory() as directory:
   first=Path(directory)/'registered';second=Path(directory)/'different'
   first.mkdir();second.mkdir()
   self.assertFalse(same_installation_directory(second,first))
   self.assertFalse(same_installation_directory(Path(directory)/'missing',first))

 def test_install_canonical_path_retains_first_install_admission(self):
  from install_preflight import same_installation_directory
  with tempfile.TemporaryDirectory() as directory:
   destination=Path(directory)/'new-destination'
   self.assertTrue(same_installation_directory(destination,destination))

 def test_dismantle_operation_uses_the_existing_public_prepare_commit_and_original_result(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104)
  arguments=dict(objectId=12,expectedEndpointStateHash='endpoint',expectedPlayerStateHash='player')
  adapter.schemas={
   'spherewright_prepare_dismantle':dict(properties={k:{} for k in [*adapter.ctx,*arguments]},required=list(arguments)),
   'spherewright_commit_dismantle':dict(properties={k:{} for k in [*adapter.ctx,'planToken','idempotencyKey']},required=['planToken','idempotencyKey'])}
  adapter.runtime=SimpleNamespace(put=lambda *_:None);calls=[]
  adapter.call=lambda tool,args:dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='native-token')
  adapter.commit=lambda role,tool,args:calls.append((tool,args)) or 'original-dismantle'
  adapter.successful_original=lambda handle:dict(actionId=handle,terminal=True,succeeded=True,actionKind='dismantle')
  result=adapter.native_operation_once(dict(role='recover-miner',prepareTool='spherewright_prepare_dismantle',arguments=arguments))
  self.assertEqual('spherewright_commit_dismantle',calls[0][0]);self.assertEqual('native-token',calls[0][1]['planToken'])
  self.assertEqual('original-dismantle',result['actionId'])
 def test_sorter_build_preserves_basic_default_and_passes_selected_native_grade(self):
  for selected_item in (None,2012,2013):
   with self.subTest(selected_item=selected_item):
    adapter=Factory.__new__(Factory)
    adapter.ctx=dict(planetId=104)
    adapter.state=lambda:None
    adapter.entity=lambda entity:dict(objectId=entity,endpointStateHash=f'endpoint-{entity}',
      position=dict(x=entity,y=200,z=0))
    calls=[]
    adapter.build=lambda role,arguments,maximum:calls.append((role,arguments,maximum)) or 'native-result'
    step=dict(kind='build-sorter',role='selected-sorter',source=7,destination=8,filterItemId=0)
    if selected_item is not None:
     step['itemId']=selected_item
    validate_steps([step])
    self.assertEqual('native-result',adapter.step(step))
    self.assertEqual(('selected-sorter',1),(calls[0][0],calls[0][2]))
    self.assertEqual(dict(buildingItemId=selected_item or 2011,sourceObjectId=7,destinationObjectId=8,
      expectedSourceStateHash='endpoint-7',expectedDestinationStateHash='endpoint-8',
      initialSorterFilterItemId=0),calls[0][1])

 def test_resource_build_uses_fresh_public_node_hash_and_existing_paid_build_ledger(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104)
  adapter.state=lambda:None;calls=[];builds=[]
  adapter.call=lambda tool,args:calls.append((tool,args)) or dict(stateHash='fresh-resource-hash')
  adapter.build=lambda role,args,limit:builds.append((role,args,limit)) or 'completed-native-miner'
  step=dict(kind='build-resource',role='new-mine',itemId=2301,nodeId=55)
  validate_steps([step]);self.assertEqual('completed-native-miner',adapter.step(step))
  self.assertEqual('spherewright_inspect_resource_node',calls[0][0]);self.assertEqual(55,calls[0][1]['nodeId'])
  self.assertEqual(dict(buildingItemId=2301,resourceNodeId=55,expectedResourceStateHash='fresh-resource-hash'),builds[0][1])
  self.assertEqual(1,builds[0][2])
  for invalid in (0,-1,True):
   with self.assertRaises(ValueError):validate_steps([dict(step,nodeId=invalid)])
 def test_dump_resolves_a_newly_built_entity_reference_before_the_native_read(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104)
  adapter.refs=dict(new_store=[42]);adapter.state=lambda:None
  adapter.schemas={'spherewright_inspect_factory_entity':dict(
   properties=dict(sessionId={},planetId={},objectId={}),required=['sessionId','planetId','objectId'])}
  calls=[];evidence={}
  adapter.call=lambda tool,args:calls.append((tool,args)) or dict(objectId=args['objectId'])
  adapter.runtime=SimpleNamespace(put=lambda name,value:evidence.update({name:value}))
  adapter.step(dict(kind='dump',role='new-store',queries=[dict(name='entity',
   tool='spherewright_inspect_factory_entity',arguments=dict(objectId=dict(ref='refs.new_store.0')))]))
  self.assertEqual(42,calls[0][1]['objectId'])
  self.assertEqual('synthetic-session',calls[0][1]['sessionId'])
  self.assertEqual(42,evidence['new-store-entity.private.json']['objectId'])
 def test_water_to_land_first_move_selects_a_fresh_observed_candidate_without_committing_others(self):
  from unittest.mock import patch
  config = dict(firstOperation=dict(kind='move', allowPassiveDrift=True, selectObservedDryLanding=True,
      candidateTargets=[dict(x=1, y=200, z=0), dict(x=2, y=200, z=0)]))
  live = Live(None)
  live.runtime = type('Evidence', (), dict(config=freeze(config), put=lambda *_: None))()
  live.ctx = dict(sessionId='synthetic-session', planetId=101)
  live.player = lambda: dict(stateHash='synthetic-player',movementState='Drift')
  calls = []
  def capture(tool, arguments):
   calls.append((tool, arguments))
   return dict(prepared=True, commitAllowedNow=True, commitBlockers=[], planToken='synthetic-' + str(len(calls)))
  live.call = capture
  with patch('driver.fully_observed_dry_surface', side_effect=[False, True]), \
       patch('driver.observed_short_crossing_dry_landing', return_value=False):
   selected = live.prepare_first_work({}, float('inf'))
  self.assertEqual('synthetic-2', selected['prepared']['planToken'])
  self.assertEqual(2, len(calls))
  self.assertTrue(all(tool == 'spherewright_prepare_move' and arguments['allowPassiveDrift'] is True
      for tool, arguments in calls))

 def test_navigation_unknown_stays_isolated_after_native_exit_preserves_its_released_arrival(self):
  from contracts import quarantined_navigation_original_accounted as valid
  config = dict(recoveryProfile='ordinary-owned-home', recoveryMode='default', sourceRole='lastExit',
      planetId=101, sourceTick=500, closedJourneyHome=dict(phase='completed', homePlanetId=101, completedSaveGameTick=400))
  reference = dict(actionId='synthetic-native-navigation', planBindingHash='synthetic-plan')
  native = dict(evidenceVersion=1, planBindingHash='synthetic-plan', **{key: True for key in
      ('nativeNavigationStarted', 'nativeFlyObserved', 'nativeArrivalObserved', 'nativeNavigationReleased')})
  receipt = dict(actionId=reference['actionId'], sessionId='synthetic-session', actionKind='move',
      terminal=True, state='outcome_unknown', succeeded=False, completedAtGameTick=450,
      nativeSurfaceNavigationReadback=native, itemDeltas=[])
  session = dict(sessionId='synthetic-session', gameLoaded=True, ownedBySpherewright=True,
      writesAllowed=False, writeQuarantineActionId=reference['actionId'], gameTick=460)
  preservation = dict(passed=True, originalUnknownRetained=True, noReplay=True, noForceKill=True, currentLastExit=480)
  self.assertTrue(valid(config, reference, receipt, session, preservation))
  for key in ('nativeNavigationStarted', 'nativeFlyObserved', 'nativeArrivalObserved', 'nativeNavigationReleased'):
   changed = dict(receipt, nativeSurfaceNavigationReadback=dict(native, **{key: False}))
   self.assertFalse(valid(config, reference, changed, session, preservation))
  self.assertFalse(valid(config, reference, dict(receipt, state='completed'), session, preservation))
  self.assertFalse(valid(config, reference, receipt, dict(session, writeQuarantineActionId='other'), preservation))
  self.assertFalse(valid(config, reference, receipt, session, dict(preservation, currentLastExit=459)))
  self.assertEqual('outcome_unknown', receipt['state'])

 def test_first_native_navigation_forwards_the_funded_mode_and_requires_its_original_readback(self):
  config = dict(firstOperation=dict(kind='move', useNativeNavigation=True,
      arrivalTolerance=4, target=dict(x=140, y=200, z=0)))
  live = Live(None)
  live.runtime = type('Evidence', (), dict(config=config, put=lambda *_: None))()
  live.ctx = dict(sessionId='synthetic-session', planetId=101)
  before = dict(stateHash='synthetic-player', position=dict(x=0, y=200, z=0))
  idle = dict(position=dict(x=140, y=200, z=0), movementState='Walk', speed=0,
      nativePhysics=dict(groundContact=dict(checkSphereHit=True), currentOrderPresent=False,
          queuedOrderCount=0, **{key: dict(x=0, y=0, z=0) for key in
          ('velocity', 'walkRtsVelocity', 'driftRtsVelocity', 'walkManualVelocity', 'driftManualVelocity')}))
  prepared = dict(prepared=True, commitAllowedNow=True, commitBlockers=[],
      expectedStateHash='synthetic-plan', planToken='synthetic-token')
  calls = []
  live.player = lambda: before
  def capture(tool, arguments):
   calls.append((tool, arguments))
   return prepared
  live.call = capture
  work = live.prepare_first_work({}, float('inf'))
  self.assertEqual('spherewright_prepare_move', calls[0][0])
  self.assertIs(True, calls[0][1]['useNativeNavigation'])
  self.assertEqual(4, calls[0][1]['arrivalTolerance'])
  live.player = lambda: idle
  native = dict(evidenceVersion=1, planBindingHash='synthetic-plan', finalDistanceMetres=15,
      finalSurfaceDistanceMetres=2, movementState='Drift', groundedStopVerified=False,
      **{key: True for key in ('nativeNavigationStarted', 'nativeFlyObserved',
          'nativeArrivalObserved', 'nativeNavigationReleased')})
  result = dict(succeeded=True, actionId='synthetic-original', nativeSurfaceNavigationReadback=native)
  idle['movementState'] = 'Drift'
  idle['speed'] = .07
  idle['nativePhysics']['groundContact']['checkSphereHit'] = False
  self.assertTrue(live.verify_progress(work, result))
  for key in ('nativeNavigationStarted', 'nativeFlyObserved', 'nativeArrivalObserved',
      'nativeNavigationReleased'):
   with self.subTest(missing=key):
    incomplete = dict(native)
    incomplete.pop(key)
    self.assertFalse(live.verify_progress(work, dict(result, nativeSurfaceNavigationReadback=incomplete)))
  for change in (dict(planBindingHash='other-plan'), dict(finalSurfaceDistanceMetres=5),
      dict(movementState='Sail'), dict(evidenceVersion=2)):
   self.assertFalse(live.verify_progress(work, dict(result, nativeSurfaceNavigationReadback=dict(native, **change))))

 def test_expired_primary_backup_keeps_the_latest_owned_source_guard(self):
  from evidence import put,sha
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);original=root/'owned-save';backup=root/'protected-copy'
   original.write_bytes(b'synthetic-owned-save');backup.write_bytes(original.read_bytes())
   proofs=dict(primary=dict(gameTick=200),lastExit=dict(gameTick=200))
   manifest=root/'manifest.json';put(manifest,dict(complete=True,verified=True,nativeSaveRoles=['primary','lastExit','preflight','checkpoint'],
       latest=proofs,rows=[dict(originalPath=str(original),backupPath=str(backup),bytes=original.stat().st_size,sha256=sha(original))]))
   runtime=Runtime.__new__(Runtime);runtime.config=dict(backupManifest=str(manifest),sourceRole='primary',sourceTick=200,
       recoveryProfile='ordinary-owned-home',recoveryMode='reauthorize_expired_primary')
   runtime.protected_paths=lambda:{original.resolve()};runtime.native_proofs=lambda:proofs
   self.assertTrue(runtime.verify_backup()['verified'])
   runtime.config['sourceRole']='lastExit'
   with self.assertRaisesRegex(RuntimeError,'ordinary_home_source_mode_mismatch'):runtime.verify_backup()
   runtime.config.update(sourceRole='primary',sourceTick=199)
   with self.assertRaisesRegex(RuntimeError,'latest_no_loss_source_not_covered'):runtime.verify_backup()

 def test_expired_primary_retains_the_closed_home_unknown_accounting_context(self):
  from contracts import owned_saved_recovery_context
  config=dict(recoveryProfile='ordinary-owned-home',recoveryMode='reauthorize_expired_primary',sourceRole='primary',
      planetId=101,sourceTick=200,closedJourneyHome=dict(phase='completed',homePlanetId=101,completedSaveGameTick=190))
  self.assertTrue(owned_saved_recovery_context(config))
  self.assertFalse(owned_saved_recovery_context(dict(config,sourceRole='lastExit')))
  self.assertFalse(owned_saved_recovery_context(dict(config,closedJourneyHome=dict(phase='active',homePlanetId=101,completedSaveGameTick=190))))

 def test_revision_stamps_accept_explicit_ascension_version_and_legacy_default(self):
  from unittest.mock import patch
  for version,explicit in [('0.5.0',False),('0.6.0',True)]:
   with self.subTest(version=version):
    runtime=Runtime.__new__(Runtime)
    runtime.config=dict(sourceSha='synthetic-source',revisionStamps='synthetic-stamps',
        pluginDestination='synthetic-plugin',dspRoot='synthetic-game',nativeAssemblySha256='A'*64)
    if explicit:runtime.config['productVersion']=version
    names=['Spherewright.Bridge.Core','Spherewright.Contracts','Spherewright.Plugin']
    stamp=lambda name:dict(assemblyName=name,moduleVersionId='11111111-1111-4111-8111-111111111111',
        informationalVersion=version+'+synthetic-source',sha256='A'*64)
    stamps=dict(passed=True,sourceSha='synthetic-source',modules=[stamp(name)for name in names],native=stamp('Assembly-CSharp'))
    with patch('runtime.read',return_value=stamps),patch('runtime.sha',return_value='A'*64):
     self.assertIs(runtime.verify_revision_stamps(),stamps)
     stamps['modules'][0]['informationalVersion']='0.4.0+synthetic-source'
     with self.assertRaisesRegex(RuntimeError,'revision_stamp_module_bytes_changed_before_launch'):
      runtime.verify_revision_stamps()

 def test_layout_mcp_path_must_match_the_exact_qualified_payload(self):
  from evidence import put,sha
  with tempfile.TemporaryDirectory()as directory:
   root=Path(directory);plugin=root/'plugin';mcp=root/'mcp';plugin.mkdir();mcp.mkdir()
   executable=mcp/'Spherewright.Mcp.exe';executable.write_bytes(b'synthetic-host')
   index=root/'cohort.private.json';put(index,dict(sourceSha='synthetic-source',files=[dict(role='mcp',relativePath=executable.name,bytes=executable.stat().st_size,sha256=sha(executable))]))
   runtime=Runtime.__new__(Runtime);runtime.config=dict(sourceSha='synthetic-source',cohortIndex=str(index),cohortIndexSha256=sha(index),pluginDestination=str(plugin),mcpDestination=str(mcp),mcpExecutable=str(executable))
   self.assertEqual(runtime.mcp_executable(),executable.resolve())
   rogue=root/'unqualified.exe';rogue.write_bytes(b'synthetic-host');runtime.config['mcpExecutable']=str(rogue)
   with self.assertRaisesRegex(RuntimeError,'not_in_qualified_layout'):runtime.mcp_executable()

 def test_read_only_entry_uses_the_runtime_qualified_host_in_each_layout(self):
  import read_only
  from evidence import put,sha
  from unittest.mock import Mock,patch
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);plan=root/'read-plan.json'
   put(plan,dict(queries=[dict(name='player',tool='spherewright_get_player_state')]))
   for layout in ('plugin','mcp'):
    with self.subTest(layout=layout):
     selected=root/layout/'Spherewright.Mcp.exe'
     runtime=SimpleNamespace(output=root/'output',cohort=Mock(),mcp_executable=Mock(return_value=selected))
     arguments=['read_only.py','synthetic-config','synthetic-hash',str(plan),sha(plan),str(root/'output')]
     with patch.object(sys,'argv',arguments),patch.object(read_only,'Runtime',return_value=runtime),\
       patch.object(read_only,'Live',return_value=SimpleNamespace()),\
       patch.object(read_only,'Client',side_effect=RuntimeError('synthetic-client-boundary')) as client:
      with self.assertRaisesRegex(RuntimeError,'synthetic-client-boundary'):read_only.main()
     runtime.cohort.assert_called_once_with()
     runtime.mcp_executable.assert_called_once_with()
     self.assertEqual(selected,client.call_args.args[0])

 def test_first_move_waits_for_order_release_only_inside_its_original_deadline(self):
  from unittest.mock import patch
  a=Live(None);a.runtime=type('Evidence',(),dict(config=dict(firstOperation=dict(kind='move')),put=lambda *_:None))()
  a.first_before=dict(sessionId='same',planetId=7,position=dict(x=0,y=200,z=0));a.first_work_deadline=2
  idle=dict(sessionId='same',planetId=7,isAlive=True,isOnPlanet=True,position=dict(x=2,y=200,z=0),movementState='Drift',speed=.3,nativePhysics=dict(groundContact=dict(checkSphereHit=False),currentOrderPresent=False,queuedOrderCount=0))
  active=copy.deepcopy(idle);active['nativePhysics']['currentOrderPresent']=True
  result=dict(terminal=True,state='completed',actionKind='move',succeeded=True,actionId='synthetic-original',sessionId='same',planetId=7)
  states=iter([active,idle]);a.player=lambda:next(states)
  with patch('driver.time.monotonic',return_value=1),patch('driver.time.sleep')as wait:
   self.assertTrue(a.verify_progress({},result))
   wait.assert_called_once()
  a.first_work_deadline=0;a.player=lambda:idle
  with patch('driver.time.monotonic',return_value=1):
   self.assertFalse(a.verify_progress({},result))

 def test_device_wait_requires_the_selected_complete_native_layer_and_exact_types(self):
  from contracts import observed_stack_device_matches as matches
  e=dict(objectId=7,stack=dict(complete=True,state='observed',selectedObjectId=7,layers=[
   dict(objectId=8,deviceState=dict(remainingSprays=99)),dict(objectId=7,deviceState=dict(remainingSprays=12,proliferatorItemId=1141))]))
  self.assertTrue(matches(e,dict(remainingSprays=12,proliferatorItemId=1141)))
  self.assertFalse(matches(e,dict(remainingSprays=99)))
  self.assertFalse(matches(e,dict(missing=0)))
  self.assertFalse(matches(e,{}))
  self.assertFalse(matches(e,dict(remainingSprays=True)))
  for field,value in [('complete',False),('state','partial'),('selectedObjectId',8)]:
   changed=copy.deepcopy(e);changed['stack'][field]=value
   self.assertFalse(matches(changed,dict(remainingSprays=12)))

 def test_device_wait_rejects_unbounded_or_ambiguous_conditions(self):
  step=dict(kind='wait-stack-device',role='native-wait',entity=7,expected=dict(remainingSprays=12),maximumSeconds=300)
  validate_steps([step])
  for change in [dict(expected={}),dict(expected=dict(counter=None)),dict(maximumSeconds=901),dict(maximumSeconds=float('nan'))]:
   with self.assertRaises(ValueError):validate_steps([dict(step,**change)])

 def test_frozen_paid_belts_do_not_reclassify_or_refund_the_original_unknown(self):
  from contracts import isolated_paid_belt_build_accounted as valid
  c=dict(recoveryProfile='ordinary-owned-home',recoveryMode='default',sourceRole='primary',planetId=104,
   sourceTick=1000,closedJourneyHome=dict(phase='completed',homePlanetId=104,completedSaveGameTick=900))
  receipt=dict(actionId='old-unknown',actionKind='build',terminal=True,state='outcome_unknown',completedAtGameTick=950,
   itemDeltas=[dict(itemId=2001,beforeCount=12,afterCount=10,delta=-2)])
  plan=dict(plannedPath=[dict(x=0,y=200,z=0),dict(x=1,y=200,z=0)])
  observation=dict(originalActionId='old-unknown',writeQuarantineActionId='old-unknown',capturedAtGameTick=960,packageCount=10,
   entities=[dict(objectId=7,itemId=2001,position=dict(x=0,y=200,z=0)),dict(objectId=8,itemId=2001,position=dict(x=1,y=200,z=0))])
  preservation=dict(passed=True,originalUnknownRetained=True,noReplay=True,normalExitOnly=True)
  self.assertTrue(valid(c,receipt,plan,observation,preservation))
  self.assertFalse(valid(c,dict(receipt,state='completed'),plan,observation,preservation))
  self.assertFalse(valid(c,receipt,plan,dict(observation,packageCount=12),preservation))
  bad=copy.deepcopy(observation);bad['entities'][1]['objectId']=7
  self.assertFalse(valid(c,receipt,plan,bad,preservation))
  bad=copy.deepcopy(observation);bad['entities'][1]['position']['x']=2
  self.assertFalse(valid(c,receipt,plan,bad,preservation))

 def test_raised_belt_extension_binds_the_actual_source_position(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(planetId=104);adapter.state=lambda:None
  adapter.object_id=lambda ref:7;adapter.layout=lambda point:point
  adapter.entity=lambda ref:dict(endpointStateHash='synthetic-endpoint',position=dict(x=1,y=202,z=3))
  calls=[];adapter.build=lambda role,args,maximum:calls.append(args)
  adapter.step(dict(kind='build-belt',role='raised',source=7,ends=[dict(x=4,y=202,z=6)],
   maximumNewBelts=8,beltPathMode='native_elevated_grid',beltStartAltitudeLevel=1,beltEndAltitudeLevel=1))
  self.assertEqual(calls[0]['preferredPositionY'],202)
  self.assertEqual(calls[0]['sourceObjectId'],7)
  self.assertEqual(calls[0]['beltEndAltitudeLevel'],1)

 def test_paid_distributor_readback_preserves_layers_and_binds_one_attachment(self):
  adapter,calls,_=self.stack_adapter(model=371)
  adapter.used={2107:0};adapter.runtime.config['materialCeilings']={'2107':1}
  before=dict(inventory=[dict(itemId=2107,count=1)])
  plan=dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic-attachment-plan',itemBudget=[dict(itemId=2107,count=1)],
   plannedStackConstruction=dict(inputFromSlot=13,inputToSlot=0,anchorObjectId=7,existingObjectIds=[7]))
  adapter.prepare_build=lambda args:(plan,before)
  adapter.successful_original=lambda action:dict(actionId=action,targetObjectIds=[8],itemDeltas=[dict(itemId=2107,delta=-1)],
   stackConstructionReadback=dict(complete=True,state='observed',topObjectId=7,layers=[dict(objectId=7)],
    attachments=[dict(parentObjectId=7,entity=dict(objectId=8))]))
  adapter.entity=lambda entity:dict(objectId=entity,itemId=2107,modelIndex=371)
  adapter.player=lambda:dict(inventory=[],constructionDrones=dict(working=0,idle=3,total=3,pendingBuildTargets=0,pendingRepairTargets=0))
  adapter.build('attachment',dict(buildingItemId=2107,stackOnObjectId=7,preferredModelIndex=371),1)
  self.assertEqual(adapter.used[2107],1)
  self.assertEqual(adapter.refs['attachment'],[8])

 def test_enabled_research_can_naturally_fill_its_buffer_after_the_successful_setting(self):
  adapter=Live.__new__(Live)
  adapter.runtime=type('Runtime',(),dict(config=dict(firstOperation=dict(mode='enable-mecha-research-auto-supply')),
   put=lambda *args:None))()
  adapter.first_before=dict(autoManageResearchItems=False,mechaResearchItemBuffer=[])
  adapter.player=lambda:dict(autoManageResearchItems=True,mechaResearchItemBuffer=[dict(itemId=6001,pointCount=3599)])
  self.assertTrue(adapter.verify_progress({},dict(succeeded=True,actionId='synthetic-original')))
  self.assertFalse(adapter.verify_progress({},dict(succeeded=False,actionId='synthetic-original')))

 def test_normal_save_close_remains_available_after_work_budget_ends(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(planetId=104)
  def ended():raise RuntimeError('finite_stage_work_reserve_reached')
  adapter.state=ended;calls=[];adapter.cleanup_known_state=lambda:calls.append('normal-save-close')
  adapter.step(dict(kind='save-close',role='protect'))
  self.assertEqual(calls,['normal-save-close'])
  with self.assertRaisesRegex(RuntimeError,'finite_stage_work_reserve_reached'):
   adapter.step(dict(kind='read',role='ordinary-read',tool='spherewright_get_player_state'))

 def test_idle_inbox_preserves_the_world_when_work_budget_ends(self):
  import time
  adapter=Factory.__new__(Factory);adapter.c=type('Client',(),dict(deadline=time.monotonic()+120))()
  events=[];adapter.runtime=type('Runtime',(),dict(put=lambda self,name,value:events.append(name)))()
  def ended():raise RuntimeError('finite_stage_work_reserve_reached')
  adapter.state=ended;adapter.cleanup_known_state=lambda:events.append('normal-save-close')
  adapter.await_next_plan()
  self.assertEqual(events,['idle-work-budget-ended.private.json','normal-save-close'])
  def unhealthy():raise RuntimeError('owned_world_health_changed')
  adapter.state=unhealthy
  with self.assertRaisesRegex(RuntimeError,'owned_world_health_changed'):adapter.await_next_plan()
  self.assertEqual(events,['idle-work-budget-ended.private.json','normal-save-close'])

 def test_idle_read_timeout_keeps_same_writer_and_waits_for_a_fresh_state(self):
  import time,json
  from unittest.mock import patch
  from evidence import sha
  from driver import ToolRefused
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);plan=root/'plan.json';plan.write_text(json.dumps(dict(steps=[])),encoding='utf-8')
   (root/'next-plan-001.private.json').write_text(json.dumps(dict(path=str(plan),sha256=sha(plan))),encoding='utf-8')
   a=Factory.__new__(Factory);a.c=type('Client',(),dict(deadline=time.monotonic()+120))();a.active=None;a.pid=123;a.process=lambda:dict(Id=123);events=[]
   a.runtime=type('Runtime',(),dict(output=root,put=lambda self,name,value:events.append(name)))()
   def state():
    events.append('read')
    if events.count('read')==1:raise ToolRefused('spherewright_get_session_state',dict(code='REQUEST_TIMEOUT',retryable=True))
   def execute(*_):events.append('execute');a.c=None
   a.state=state;a.execute_plan=execute
   with patch('factory.time.sleep',return_value=None):a.await_next_plan()
   self.assertEqual(['read','idle-read-retry-0001.private.json','read','execute'],events)
   a.c=type('Client',(),dict(deadline=time.monotonic()+120))();a.process=lambda:None;events.clear()
   with patch('factory.time.sleep',return_value=None):
    with self.assertRaisesRegex(RuntimeError,'original_game_process_changed_during_idle_read'):a.await_next_plan()
   self.assertEqual(['read'],events)

 def test_closed_home_recovery_retains_frozen_unknowns_in_a_separate_saved_context(self):
  from contracts import owned_saved_recovery_context
  config=dict(recoveryProfile='ordinary-owned-home',recoveryMode='default',sourceRole='primary',planetId=104,
   sourceTick=950,closedJourneyHome=dict(phase='completed',homePlanetId=104,completedSaveGameTick=940))
  self.assertTrue(owned_saved_recovery_context(config))
  for field,value in [('phase','remote_landed'),('homePlanetId',402),('completedSaveGameTick',960),('completedSaveGameTick',None)]:
   bad=copy.deepcopy(config);bad['closedJourneyHome'][field]=value;self.assertFalse(owned_saved_recovery_context(bad))
  self.assertFalse(owned_saved_recovery_context(dict(config,recoveryProfile='default')))

 def test_consumed_remote_identity_only_enters_explicit_fresh_saved_file_profile(self):
  from saved_space import saved_identity_token
  config=dict(recoveryProfile='fresh-remote-file-access',recoveryMode='authorize_remote_primary_recovery',
   sourceRole='lastExit',sourceTick=900,isolatedInterruptedOwnedResumes=[dict(isolated=True)],
   consumedSavedIdentityToken='synthetic-consumed-identity')
  self.assertEqual(saved_identity_token(config,{}),'synthetic-consumed-identity')
  self.assertEqual(saved_identity_token(config,dict(restartResumeAvailable=True,restartResumeToken='current-native')),'current-native')
  for key,value in [('recoveryProfile','default'),('recoveryMode','default'),('sourceRole','primary'),
    ('sourceTick',None),('isolatedInterruptedOwnedResumes',[]),('consumedSavedIdentityToken',None)]:
   self.assertIsNone(saved_identity_token(dict(config,**{key:value}),{}))

 def test_fresh_remote_prepare_uses_only_the_identity_hint_and_requires_new_authorization_echo(self):
  import time
  adapter=Live.__new__(Live)
  config=dict(recoveryProfile='fresh-remote-file-access',recoveryMode='authorize_remote_primary_recovery',
   sourceRole='lastExit',sourceTick=900,isolatedInterruptedOwnedResumes=[dict(isolated=True)],
   consumedSavedIdentityToken='synthetic-consumed-identity',recoveryWindowSeconds=60,
   additionalVoyagerGameTicks=100,originalJourneyMaximumGameTicks=108000,planetId=402)
  adapter.runtime=type('Runtime',(),dict(config=config,put=lambda *args:None))()
  plan=dict(prepared=True,planToken='synthetic-plan',confirmationDigest='synthetic-digest',userConfirmationRequired=True,commitAllowedNow=False,
   commitBlockers=[dict(code='USER_CONFIRMATION_REQUIRED')],remotePrimaryRecoveryAuthorizationUsed=True,
   discardedUnstoredProgressGameTicks=0,completedSavedLandingAdmissionUsed=False,
   originalFailedFlightActionId=None,savedLandingAccountingAnchorGameTick=None,failedLandingRecoveryAuthorizationUsed=False,
   expectedPlanetId=402,candidateGameTick=900,minimumGameTick=900,additionalVoyagerGameTicks=100,
   originalJourneyMaximumGameTicks=108000,effectiveJourneyMaximumGameTicks=108100)
  calls=[]
  adapter.call=lambda tool,args:calls.append((tool,args)) or plan
  self.assertIs(adapter.prepare_resume(dict(session={}),time.monotonic()+5),plan)
  self.assertEqual(calls[0][0],'spherewright_prepare_resume_owned_game')
  self.assertEqual(calls[0][1]['resumeToken'],'synthetic-consumed-identity')
  self.assertEqual(calls[0][1]['minimumRecoveryGameTick'],900)
  self.assertEqual(len(calls),1)

 def test_tokenless_walking_preview_never_enters_commit_path(self):
  adapter = Factory.__new__(Factory)
  adapter.ctx = dict(sessionId='synthetic-session', planetId=104)
  adapter.refs = {}
  adapter.runtime = type('Runtime', (), dict(put=lambda self, name, value: None))()
  adapter.schemas = {'spherewright_prepare_move': dict(properties=dict(sessionId={}, planetId={}, previewWalkingRoute={}), required=[])}
  calls = []
  adapter.call = lambda name, arguments: calls.append(name) or dict(prepared=True, commitAllowedNow=False, planToken='',
   walkingRoutePreview=dict(evidenceVersion=1, executable=False, geometry=dict(sessionId='synthetic-session', planetId=104)))
  def forbidden(*args): raise AssertionError('read-only preview cannot commit')
  adapter.commit = forbidden
  step = dict(role='walking-preview', prepareTool='spherewright_prepare_move', arguments=dict(previewWalkingRoute=True))
  result = adapter.native_operation_once(step, commit_requested=False)
  self.assertFalse(result['commitAllowedNow'])
  self.assertEqual(calls, ['spherewright_prepare_move'])
  with self.assertRaisesRegex(RuntimeError, 'requires_prepare_only'):
   adapter.native_operation_once(step, commit_requested=True)
  self.assertEqual(calls, ['spherewright_prepare_move'])
  adapter.call = lambda *args: dict(prepared=True, commitAllowedNow=True, planToken='legacy-token')
  with self.assertRaisesRegex(RuntimeError, 'tokenless_walking_preview_echo_required'):
   adapter.native_operation_once(step, commit_requested=False)

 def test_tokenless_belt_endpoint_preview_preserves_binding_and_never_commits(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104);adapter.refs={}
  written=[];adapter.runtime=type('Runtime',(),dict(put=lambda self,name,value:written.append((name,value))))()
  arguments=dict(expectedPlayerStateHash='player-hash',beltEndpointPreview=dict(sorterItemId=2011,filterItemId=1305,
   source=dict(existingObjectId=31,expectedEndpointStateHash='endpoint-hash')))
  adapter.schemas={'spherewright_prepare_build':dict(properties={k:{} for k in [*adapter.ctx,*arguments]},required=[])}
  response=dict(prepared=False,commitAllowedNow=False,planToken='',actionKind='build',buildKind='belt_endpoint_preview',
   expectedStateHash='player-hash',sourceObjectId=None,destinationObjectId=None,
   beltEndpointPreview=dict(phase='read_only_belt_endpoint_preview',executable=False,sessionId='synthetic-session',planetId=104,
    assessmentHash='assessment',nativeCheckPerformed=True,nativeCheckPassed=True,blockers=[],
    attachments=[dict(role='source',existingObjectId=31,endpointStateHash='endpoint-hash')]))
  calls=[];adapter.call=lambda name,args:calls.append(name) or response
  adapter.commit=lambda *args: self.fail('read-only belt preview cannot commit')
  step=dict(role='belt-preview',prepareTool='spherewright_prepare_build',arguments=arguments)
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  self.assertEqual(calls,['spherewright_prepare_build']);self.assertEqual(len(written),2)
  with self.assertRaisesRegex(RuntimeError,'operation_family_not_allowed'):
   adapter.native_operation_once(step,commit_requested=True)
  self.assertEqual(calls,['spherewright_prepare_build'])
  response['beltEndpointPreview'].update(nativeCheckPassed=False,blockers=['native_connection_rejected'])
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  response['beltEndpointPreview']['attachments'][0]['endpointStateHash']='wrong-endpoint'
  with self.assertRaisesRegex(RuntimeError,'tokenless_belt_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)
  response['beltEndpointPreview']['attachments'][0]['endpointStateHash']='endpoint-hash';response['planToken']='unexpected-token'
  with self.assertRaisesRegex(RuntimeError,'tokenless_belt_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)

 def test_tokenless_belt_route_preview_binds_geometry_and_never_commits(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104);adapter.refs={}
  adapter.runtime=type('Runtime',(),dict(put=lambda *_:None))()
  arguments=dict(expectedPlayerStateHash='player-hash',beltRoutePreview=dict(expectedFactoryGeometryHash='geometry-hash',segments=[{}],
   source=dict(existingObjectId=31,expectedEndpointStateHash='source-hash'),
   destination=dict(existingObjectId=32,expectedEndpointStateHash='destination-hash')))
  adapter.schemas={'spherewright_prepare_build':dict(properties={k:{} for k in [*adapter.ctx,*arguments]},required=[])}
  endpoints=dict(phase='read_only_belt_endpoint_preview',executable=False,sessionId='synthetic-session',planetId=104,
   assessmentHash='assessment',nativeCheckPerformed=True,nativeCheckPassed=True,blockers=[],
   attachments=[dict(role='source',existingObjectId=31,endpointStateHash='source-hash'),
    dict(role='destination',existingObjectId=32,endpointStateHash='destination-hash')])
  response=dict(prepared=False,commitAllowedNow=False,planToken='',actionKind='build',buildKind='belt_route_preview',
   expectedStateHash='player-hash',sourceObjectId=None,destinationObjectId=None,
   beltRoutePreview=dict(phase='read_only_bounded_belt_route_preview_v2',executable=False,factoryGeometryHash='geometry-hash',
    nativePathCheckPerformed=True,nativePathCheckPassed=True,jointNativeCheckPerformed=True,jointNativeCheckPassed=True,
    segments=[{}],points=[{},{}],endpoints=endpoints))
  adapter.call=lambda *_:response;adapter.commit=lambda *args:self.fail('read-only route preview cannot commit')
  step=dict(role='route-preview',prepareTool='spherewright_prepare_build',arguments=arguments)
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  response['beltRoutePreview'].update(nativePathCheckPassed=False,jointNativeCheckPerformed=False,jointNativeCheckPassed=False)
  endpoints.update(nativeCheckPerformed=False,nativeCheckPassed=False,blockers=['native_path_rejected'],attachments=[])
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  response['beltRoutePreview']['factoryGeometryHash']='other-geometry'
  with self.assertRaisesRegex(RuntimeError,'tokenless_belt_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)
  response['beltRoutePreview']['factoryGeometryHash']='geometry-hash';endpoints['sessionId']='other-session'
  with self.assertRaisesRegex(RuntimeError,'tokenless_belt_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)

 def test_tokenless_wind_preview_preserves_target_binding_and_never_commits(self):
  adapter=Factory.__new__(Factory)
  adapter.ctx=dict(sessionId='synthetic-session',planetId=104)
  adapter.refs={}
  adapter.runtime=type('Runtime',(),dict(put=lambda self,name,value:None))()
  adapter.schemas={'spherewright_prepare_dismantle':dict(properties=dict(sessionId={},planetId={},objectId={},previewOnly={}),required=[])}
  calls=[]
  response=dict(prepared=True,commitAllowedNow=False,planToken='',targetObjectId=31,
   windTurbineDismantle=dict(evidenceVersion=1,previewOnly=True,targetEntityId=31,complete=True,blockers=[],
    powerTopologyHash='sha256:'+'a'*64,powerNodeId=4,generatorId=5))
  adapter.call=lambda name,arguments:calls.append(name) or response
  def forbidden(*args):raise AssertionError('wind preview cannot commit')
  adapter.commit=forbidden
  step=dict(role='wind-preview',prepareTool='spherewright_prepare_dismantle',arguments=dict(objectId=31,previewOnly=True))
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  with self.assertRaisesRegex(RuntimeError,'wind_preview_requires_prepare_only'):
   adapter.native_operation_once(step,commit_requested=True)
  self.assertEqual(calls,['spherewright_prepare_dismantle'])
  response['windTurbineDismantle']['targetEntityId']=32
  with self.assertRaisesRegex(RuntimeError,'tokenless_wind_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)
  response['windTurbineDismantle'].update(targetEntityId=31,complete=False,blockers=['unavailable'])
  self.assertIs(adapter.native_operation_once(step,commit_requested=False),response)
  response['planToken']='legacy-token'
  with self.assertRaisesRegex(RuntimeError,'tokenless_wind_preview_echo_required'):
   adapter.native_operation_once(step,commit_requested=False)

 def test_wind_commit_requires_the_observed_power_impact(self):
  adapter=Factory.__new__(Factory);adapter.ctx=dict(sessionId='synthetic-session',planetId=104);adapter.refs={}
  arguments=dict(objectId=31,expectedEndpointStateHash='endpoint',expectedPlayerStateHash='player')
  adapter.schemas={
   'spherewright_prepare_dismantle':dict(properties={k:{} for k in [*adapter.ctx,*arguments]},required=list(arguments)),
   'spherewright_commit_dismantle':dict(properties={k:{} for k in [*adapter.ctx,'planToken','idempotencyKey']},required=['planToken','idempotencyKey'])}
  adapter.runtime=SimpleNamespace(put=lambda *_:None);calls=[];power_hash='sha256:'+'a'*64
  preview=dict(evidenceVersion=1,complete=True,previewOnly=False,targetEntityId=31,powerTopologyHash=power_hash,
   blockers=[],nativeDismantleAvailable=True,playerSettled=True,targetWithinReach=True,inventoryRoomAvailable=True)
  adapter.call=lambda *_:dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='native-token',
   targetObjectId=31,windTurbineDismantle=preview)
  adapter.commit=lambda role,tool,args:calls.append((tool,args)) or 'original-wind'
  adapter.successful_original=lambda handle:dict(actionId=handle,terminal=True,succeeded=True,actionKind='dismantle')
  step=dict(kind='operation',role='recover-wind',prepareTool='spherewright_prepare_dismantle',
   arguments=arguments,expectedWindPowerTopologyHash=power_hash)
  validate_steps([step]);self.assertEqual('original-wind',adapter.native_operation_once(step)['actionId'])
  self.assertEqual(1,len(calls));calls.clear();preview['powerTopologyHash']='sha256:'+'b'*64
  with self.assertRaisesRegex(RuntimeError,'wind_prepared_impact_changed_no_commit'):
   adapter.native_operation_once(step)
  self.assertEqual([],calls)
  with self.assertRaisesRegex(ValueError,'wind_impact_binding_invalid'):
   validate_steps([dict(step,expectedWindPowerTopologyHash='invalid')])

 def test_stack_step_uses_fresh_hash_and_charges_exactly_one_original_item(self):
  adapter, calls, _ = self.stack_adapter()
  adapter.step(dict(kind='build-stack', role='stack-one', itemId=2101, anchor='base', modelIndex=51))
  self.assertEqual(adapter.used[2101], 2)
  self.assertEqual(len(calls), 1)
  self.assertEqual(calls[0]['stackOnObjectId'], 7)
  self.assertEqual(calls[0]['expectedStackStateHash'], 'sha256:current-stack')
  self.assertEqual(calls[0]['preferredModelIndex'], 51)
  self.assertEqual(adapter.material_holds, {})
  with self.assertRaisesRegex(RuntimeError, 'material_ceiling_exhausted'):
   adapter.step(dict(kind='build-stack', role='stack-two', itemId=2101, anchor='base', modelIndex=51))
  self.assertEqual(len(calls), 1)

 def test_stack_model_postcheck_failure_retains_actual_material_charge(self):
  adapter, calls, _ = self.stack_adapter(model=52)
  with self.assertRaisesRegex(RuntimeError, 'completed_native_model_needs_original_reconciliation'):
   adapter.step(dict(kind='build-stack', role='stack-one', itemId=2101, anchor='base', modelIndex=51))
  self.assertEqual(adapter.used[2101], 2)
  self.assertEqual(len(calls), 1)

 def test_incomplete_stack_stops_before_native_prepare(self):
  adapter, calls, anchor = self.stack_adapter()
  anchor['stack']['complete'] = False
  with self.assertRaisesRegex(RuntimeError, 'fresh_complete_stack_anchor_required'):
   adapter.step(dict(kind='build-stack', role='stack-one', itemId=2101, anchor='base', modelIndex=51))
  self.assertEqual(calls, [])
  self.assertEqual(adapter.used[2101], 1)

 @staticmethod
 def stack_adapter(model=51):
  adapter = Factory.__new__(Factory)
  adapter.ctx = dict(sessionId='synthetic-session', planetId=104)
  adapter.refs = {'base': [7]}
  adapter.used = {2101: 1}
  adapter.material_holds = {}
  adapter.active = None
  adapter.state = lambda: None
  config = dict(materialCeilings={'2101': 2}, ordinaryConstructionPlanetIds=[104], planetId=402,
   maximumFundingWaitSeconds=1)
  adapter.runtime = type('Runtime', (), dict(config=config, put=lambda self, name, value: None))()
  anchor = dict(objectId=7, itemId=2101, stack=dict(state='observed', complete=True,
   stateHash='sha256:current-stack', topObjectId=7, layers=[dict(objectId=7)]))
  adapter.entity = lambda entity: anchor if entity == 7 else dict(objectId=8, itemId=2101, modelIndex=model)
  calls = []
  def prepare(arguments):
   calls.append(copy.deepcopy(arguments))
   return dict(prepared=True, commitAllowedNow=True, commitBlockers=[], itemBudget=[dict(itemId=2101, count=1)],
    planToken='synthetic-plan'), dict(inventory=[dict(itemId=2101, count=2)])
  adapter.prepare_build = prepare
  adapter.commit = lambda role, tool, arguments: 'synthetic-original'
  adapter.successful_original = lambda action: dict(actionId=action, targetObjectIds=[8],
   itemDeltas=[dict(itemId=2101, delta=-1)], stackConstructionReadback=dict(state='observed', complete=True,
    topObjectId=8, layers=[dict(objectId=7), dict(objectId=8)]))
  adapter.player = lambda: dict(inventory=[dict(itemId=2101, count=1)], constructionDrones=dict(
   working=0, idle=3, total=3, pendingBuildTargets=0, pendingRepairTargets=0))
  return adapter, calls, anchor

 def test_unpublished_startup_process_path_waits_inside_original_deadline_without_identity_or_write(self):
  import driver
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.runtime=type('Runtime',(),dict(output=Path('/nonexistent-startup-probe')))();a.process=lambda:dict(Id=7,Path=None)
  with patch.object(driver.time,'monotonic',side_effect=[0,2]),patch.object(driver.time,'sleep') as slept:
   with self.assertRaises(driver.G.DeadlineExceeded):a.wait_ready_proved(None,1)
   slept.assert_called_once_with(.25)
 def test_frozen_harvest_zero_effect_is_separate_from_physical_idle_and_never_replayed(self):
  from contracts import quarantined_harvest_no_effect_accounted as valid
  config=dict(recoveryMode='authorize_remote_primary_recovery',sourceRole='lastExit',sourceTick=902)
  ref=dict(actionId='old-unknown',nodeId=7,itemId=1001)
  r=dict(actionId='old-unknown',actionKind='harvest',terminal=True,state='outcome_unknown',targetObjectId=7,
   requestedCount=6,beforeTargetAmount=500,completedAtGameTick=900,sessionId='old-session')
  cut=dict(originalActionId='old-unknown',nodeId=7,itemId=1001,noReplay=True,noResume=True,
   beforeNodeAmount=500,afterNodeAmount=500,beforePackageCount=0,afterPackageCount=0,nodeDecrease=0,packageIncrease=0,observedGameTick=901)
  session=dict(sessionId='old-session',gameLoaded=True,ownedBySpherewright=True,writesAllowed=False,writeQuarantineActionId='old-unknown',gameTick=901)
  preserve=dict(passed=True,originalUnknownRetained=True,noReplay=True,noResume=True,currentLastExit=902)
  self.assertTrue(valid(config,ref,r,cut,session,preserve))
  for target,key,value in [('cut','afterNodeAmount',499),('cut','afterPackageCount',1),('cut','nodeDecrease',1),
   ('session','writesAllowed',True),('session','gameTick',902),('preserve','currentLastExit',900),('receipt','state','action_failed')]:
   rc,cc,sc,pc=map(copy.deepcopy,(r,cut,session,preserve));{'receipt':rc,'cut':cc,'session':sc,'preserve':pc}[target][key]=value
   self.assertFalse(valid(config,ref,rc,cc,sc,pc))
 def test_unknown_physical_stop_only_allows_independent_saved_source_after_exact_paid_create_accounting(self):
  from contracts import quarantined_paid_original_accounted
  c=dict(recoveryMode='authorize_remote_primary_recovery',sourceRole='lastExit',sourceTick=900)
  reference=dict(actionId='original-unknown',paidObjectCount=2,itemId=2001)
  receipt=dict(actionId='original-unknown',terminal=True,state='outcome_unknown',
   constructionControl=dict(executionKind='structured_native',dispatchDisabled=True,wholeBatchDebitSharedByObjectReceipts=True),
   blueprintObjects=[dict(prebuildId=i,inventoryBefore=12,inventoryAfter=10,beforeInventoryHash='before',afterInventoryHash='after') for i in (1,2)],
   itemDeltas=[dict(itemId=2001,delta=-2)],nativeFirstFailure=dict(capturedAtGameTick=900))
  saved=dict(passed=True,originalUnknownRetained=True,noReplay=True,noResume=True,currentLastExit=900)
  self.assertTrue(quarantined_paid_original_accounted(c,reference,receipt,saved))
  successor=dict(c,sourceTick=950)
  self.assertTrue(quarantined_paid_original_accounted(successor,reference,receipt,saved))
  discarded=dict(recoveryMode='resume_home_primary_after_discard',recoveryProfile='ordinary-owned-home',
   sourceRole='primary',sourceTick=950,planetId=104,originalActionsReconciled=False,
   homePrimaryDiscardHandoff=dict(originalUnknown='new-quarantined-action'),
   closedJourneyHome=dict(phase='completed',homePlanetId=104,completedSaveGameTick=920))
  self.assertTrue(quarantined_paid_original_accounted(discarded,reference,receipt,saved))
  for wrong in (dict(sourceRole='lastExit'),dict(homePrimaryDiscardHandoff={}),
    dict(originalActionsReconciled=True),dict(sourceTick=899),dict(planetId=105)):
   self.assertFalse(quarantined_paid_original_accounted(dict(discarded,**wrong),reference,receipt,saved))
  self.assertFalse(quarantined_paid_original_accounted(c,reference,receipt,dict(saved,currentLastExit=901)))
  for target,key,value in [('config','sourceRole','primary'),('saved','currentLastExit',899),('receipt','itemDeltas',[]),
    ('control','dispatchDisabled',False)]:
   config=copy.deepcopy(c);r=copy.deepcopy(receipt);p=copy.deepcopy(saved)
   {'config':config,'saved':p,'receipt':r,'control':r['constructionControl']}[target][key]=value
   self.assertFalse(quarantined_paid_original_accounted(config,reference,r,p))
 def test_generic_blueprint_operation_only_accepts_exact_paid_readmission_echo(self):
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='synthetic',planetId=402);a.refs={};records={};calls=[]
  a.runtime=type('Runtime',(),dict(put=lambda _,name,value:records.__setitem__(name,value)))()
  fields={'sessionId':{},'planetId':{},'resumeBuildId':{},'expectedStateHash':{},'expectedPlayerStateHash':{},'allowNewPaidConstructionWindow':{}}
  a.schemas={'spherewright_prepare_blueprint_build':dict(properties=fields,required=list(fields)),
   'spherewright_commit_blueprint_build':dict(properties=dict(sessionId={},planetId={},planToken={},idempotencyKey={}))}
  build='11111111-1111-4111-8111-111111111111'
  step=dict(role='resume-paid',prepareTool='spherewright_prepare_blueprint_build',arguments=dict(resumeBuildId=build,
   expectedStateHash='fresh-progress',expectedPlayerStateHash='fresh-player',allowNewPaidConstructionWindow=True))
  def call(tool,args):
   calls.append(tool);return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='fresh-paid',
    plannedPaidConstructionReadmission=True,blueprintBuild=dict(buildId=build))
  a.call=call;a.commit=lambda *_:'same-paid-only'
  a.successful_original=lambda _:dict(blueprintBuildId=build,itemDeltas=[],constructionControl=dict(physicalIdleVerified=True))
  self.assertEqual(build,a.native_operation_once(step)['blueprintBuildId']);self.assertEqual(['spherewright_prepare_blueprint_build'],calls)
  wrong=copy.deepcopy(step);wrong['arguments']['resumeBuildId']=''
  with self.assertRaisesRegex(RuntimeError,'paid_resume_only'):a.native_operation_once(wrong)
  a.call=lambda *_:dict(prepared=True,commitAllowedNow=True,commitBlockers=[],plannedPaidConstructionReadmission=False)
  with self.assertRaisesRegex(RuntimeError,'native_echo_missing'):a.native_operation_once(step)
 def test_generator_first_work_preserves_native_source_family_echo_and_same_tick_debit(self):
  records={};calls=[];a=Factory.__new__(Factory);a.ctx=dict(sessionId='synthetic-owned',planetId=402);a.active=None
  config=dict(firstOperation=dict(kind='generator-fuel',entityId=20,itemId=1802,count=8),initialSteps=[])
  a.runtime=type('Runtime',(),dict(config=config,put=lambda _,name,value:records.__setitem__(name,value)))()
  a.player=lambda:dict(stateHash='player',inventory=[dict(itemId=1802,count=85)])
  a.entity=lambda _:dict(stateHash='generator',fuelPowerState=dict(loadedFuelItemId=1802,loadedFuelEnergyJoules=0))
  def call(tool,args):
   calls.append((tool,args));return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='bound-fuel',
    generatorColdStartFuel=dict(evidenceVersion=1,entityId=20,itemId=1802,count=8,emptyUnlitGenerator=True,nativeOperation='PlanetFactory.InsertInto'))
  a.call=call;work=a.prepare_first_work({},0)
  self.assertEqual('transfer',work['action_kind']);self.assertEqual('spherewright_commit_transfer',work['tool'])
  self.assertEqual('player-to-generator-fuel',calls[0][1]['direction']);self.assertEqual('generator',calls[0][1]['expectedStorageStateHash'])
  result=dict(actionId='original-generator-fuel',actionKind='transfer',terminal=True,succeeded=True,beforeTargetAmount=0,afterTargetAmount=8,
   itemDeltas=[dict(itemId=1802,delta=-8)])
  self.assertTrue(a.verify_progress(work,result));a.execute_plan=lambda *_:None;a.await_next_plan=lambda:None
  a.continue_prepared_work(result);self.assertTrue(records['first-generator-fuel-native-conservation.private.json']['passed'])
  result['afterTargetAmount']=9;self.assertFalse(a.verify_progress(work,result))
 def test_research_resume_crosses_startup_with_original_native_preservation_receipt(self):
  import startup_to_action as gate
  records={};calls=[];a=Factory.__new__(Factory);a.ctx=dict(sessionId='owned',planetId=104);a.active=None
  config=dict(firstOperation=dict(kind='resume-research',techId=1523),initialSteps=[])
  a.runtime=type('Runtime',(),dict(config=config,put=lambda _,name,value:records.__setitem__(name,value)))()
  a.offline_preflight=lambda:{k:True for k in gate.READINESS_FLAGS};a.launch_once=lambda _:1
  a.wait_ready=lambda *_:{};a.prepare_resume=lambda *_:'fresh-resume';a.commit_resume_once=lambda _:'original-resume'
  a.verify_loaded=lambda *_:{}
  before=dict(currentTechId=0,techQueue=[1523],selectionStateHash='fresh-selection')
  native=dict(capturedAtGameTick=123,beforeQueue=[1523],afterQueue=[1523],previousCurrentTechId=0,
   currentTechId=1523,researchProgressPreserved=True,inventoryPreserved=True)
  terminal=dict(actionId='original-research',actionKind='select-research',terminal=True,state='completed',
   succeeded=True,completedAtGameTick=123,researchQueueReadback=native)
  a.wait_original=lambda handle:dict(actionId=handle,terminal=True,state='completed',succeeded=True) if handle=='original-resume' else terminal
  def call(tool,args):
   calls.append((tool,args))
   if tool=='spherewright_get_progression_state':return before
   self.assertEqual('spherewright_prepare_select_research',tool)
   self.assertEqual(dict(a.ctx,techId=1523,expectedSelectionStateHash='fresh-selection',researchPaused=False),args)
   return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='fresh-research',
    researchQueueReadbackVersion=1,plannedResearchPaused=False)
  a.call=call;a.commit=lambda role,tool,args:calls.append((tool,args)) or 'original-research'
  a.execute_plan=lambda *_:records.__setitem__('continuation',True);a.await_next_plan=lambda:None
  a.cleanup_known_state=lambda:self.fail('successful research resume cannot trigger cleanup')
  result=gate.run(a,lambda _:None)
  self.assertTrue(result.passed,result.failure);self.assertEqual('original-research',result.first_action_id)
  self.assertTrue(records['actual-progress.private.json']['verified']);self.assertTrue(records['continuation'])
  self.assertEqual(1,sum(tool=='spherewright_commit_select_research' for tool,_ in calls))
  native['inventoryPreserved']=False
  self.assertFalse(a.verify_progress({},terminal))
 def test_first_research_resume_refuses_changed_queue_and_missing_native_echo(self):
  a=Live(None);a.runtime=type('Runtime',(),dict(config=dict(firstOperation=dict(kind='resume-research',techId=1523)),put=lambda *_:None))()
  a.ctx=dict(sessionId='owned',planetId=104);calls=[]
  a.call=lambda tool,args:calls.append(tool) or dict(currentTechId=0,techQueue=[1522],selectionStateHash='fresh')
  with self.assertRaisesRegex(RuntimeError,'first_research_paused_queue_changed'):a.prepare_first_work({},0)
  self.assertEqual(['spherewright_get_progression_state'],calls)
  def call(tool,args):
   if tool=='spherewright_get_progression_state':return dict(currentTechId=0,techQueue=[1523],selectionStateHash='fresh')
   return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],researchQueueReadbackVersion=0,plannedResearchPaused=False)
  a.call=call
  with self.assertRaisesRegex(RuntimeError,'first_research_resume_native_echo_unproved'):a.prepare_first_work({},0)
 def test_normal_refuel_crosses_real_startup_dispatch_readback_and_factory_continuation(self):
  import startup_to_action as gate
  records={};a=Factory.__new__(Factory);a.ctx=dict(sessionId='synthetic-owned',planetId=402);a.active=None
  config=dict(firstOperation=dict(kind='refuel',itemId=1802,count=20,useNativeExactCount=True),initialSteps=[])
  a.runtime=type('Runtime',(),dict(config=config,put=lambda _,name,value:records.__setitem__(name,value)))()
  a.offline_preflight=lambda:{k:True for k in gate.READINESS_FLAGS};a.launch_once=lambda _:1
  a.wait_ready=lambda *_:{};a.prepare_resume=lambda *_:'fresh-resume';a.commit_resume_once=lambda _:'original-resume'
  a.verify_loaded=lambda *_:{};a.player=lambda:dict(stateHash='fresh',inventory=[dict(itemId=1802,count=100)])
  terminal=dict(actionId='original-fuel',actionKind='refuel',terminal=True,state='completed',succeeded=True,
   beforeTargetAmount=75,afterTargetAmount=90,itemDeltas=[dict(itemId=1802,delta=-15)])
  a.wait_original=lambda handle:dict(actionId=handle,terminal=True,state='completed',succeeded=True) if handle=='original-resume' else terminal
  def call(tool,args):
   if tool=='spherewright_prepare_refuel':
    if args['count']==20:raise ToolRefused(tool,dict(code='INVALID_REQUEST',retryable=True,
     message="DSP's native one-stack fuel transfer will move exactly 15 item(s) into grid 2; the requested count was 20."))
    self.assertEqual(15,args['count']);return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='bound-fuel-plan')
   self.assertEqual('spherewright_commit_refuel',tool);return dict(actionId='original-fuel',accepted=True)
  a.call=call;a.execute_plan=lambda *_:records.__setitem__('prepared-work-executed',True)
  a.await_next_plan=lambda:None;a.cleanup_known_state=lambda:self.fail('successful native work cannot trigger cleanup')
  result=gate.run(a,lambda _:None)
  self.assertTrue(result.passed,result.failure);self.assertEqual('original-fuel',result.first_action_id)
  self.assertTrue(records['prepared-work-executed']);self.assertTrue(records['actual-progress.private.json']['verified'])
  self.assertEqual(15,records['first-refuel-native-conservation.private.json']['exactPackageDebit'])
 def test_captured_native_partial_fuel_capacity_fresh_prepares_and_proves_the_exact_original_transfer(self):
  import time
  records={};a=Factory.__new__(Factory);a.ctx=dict(sessionId='synthetic-owned',planetId=402);a.active=None
  config=dict(firstOperation=dict(kind='refuel',itemId=1802,count=20,useNativeExactCount=True),initialSteps=[])
  a.runtime=type('Runtime',(),dict(config=config,put=lambda _,name,value:records.__setitem__(name,value)))()
  observations=iter([dict(stateHash='first',inventory=[dict(itemId=1802,count=100)]),
   dict(stateHash='fresh',inventory=[dict(itemId=1802,count=100)]),
   dict(stateHash='after',inventory=[dict(itemId=1802,count=88)],fuelStorage=[dict(itemId=1802,count=89)])])
  a.player=lambda:next(observations);calls=[]
  def call(tool,args):
   calls.append((tool,args))
   if len(calls)==1:raise ToolRefused(tool,dict(code='INVALID_REQUEST',retryable=True,
    message="DSP's native one-stack fuel transfer will move exactly 12 item(s) into grid 2; the requested count was 20."))
   return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='fresh-count-bound-plan')
  a.call=call;work=a.prepare_first_work({},time.monotonic()+30)
  self.assertEqual([(20,'first'),(12,'fresh')],[(x[1]['count'],x[1]['expectedPlayerStateHash']) for x in calls])
  result=dict(actionId='original-only',actionKind='refuel',terminal=True,succeeded=True,beforeTargetAmount=78,afterTargetAmount=90,
   itemDeltas=[dict(itemId=1802,delta=-12)])
  self.assertTrue(a.verify_progress(work,result))
  self.assertEqual(12,records['actual-progress.private.json']['exactNativeTransferCount'])
  a.execute_plan=lambda *_:None;a.await_next_plan=lambda:None;a.continue_prepared_work(result)
  self.assertEqual(12,records['first-refuel-native-conservation.private.json']['exactPackageDebit'])
 def test_native_refuel_disclosure_cannot_increase_the_immutable_fuel_ceiling(self):
  import time
  a=Live(None);a.runtime=type('Config',(),dict(config=dict(firstOperation=dict(kind='refuel',itemId=1802,count=20,useNativeExactCount=True))))()
  a.ctx={};a.active=None;a.player=lambda:dict(stateHash='fresh')
  def refused(tool,args):raise ToolRefused(tool,dict(code='INVALID_REQUEST',retryable=True,
   message="DSP's native one-stack fuel transfer will move exactly 30 item(s) into grid 3; the requested count was 20."))
  a.call=refused
  with self.assertRaises(ToolRefused):a.prepare_first_work({},time.monotonic()+30)
 def test_legacy_closed_caller_inherits_its_hash_bound_actual_rpc_baseline(self):
  from evidence import actual_prior_rpc_count,sha
  with tempfile.TemporaryDirectory() as folder:
   prior=Path(folder);config=prior/'inputs.private.json'
   config.write_text(json.dumps(dict(priorRpcCount=49092,maximumRpc=200000)),encoding='utf-8')
   (prior/'run-config-reference.private.json').write_text(json.dumps(dict(path=str(config),sha256=sha(config))),encoding='utf-8')
   closed=dict(requestCount=98,maximumRequests=150908)
   self.assertEqual(49190,actual_prior_rpc_count(prior,closed))
   config.write_text(json.dumps(dict(priorRpcCount=0,maximumRpc=200000)),encoding='utf-8')
   with self.assertRaisesRegex(RuntimeError,'original_caller_config_changed'):actual_prior_rpc_count(prior,closed)
 def test_legacy_closed_caller_rejects_a_different_original_finite_allowance(self):
  from evidence import actual_prior_rpc_count,sha
  with tempfile.TemporaryDirectory() as folder:
   prior=Path(folder);config=prior/'inputs.private.json'
   config.write_text(json.dumps(dict(priorRpcCount=49092,maximumRpc=200000)),encoding='utf-8')
   (prior/'run-config-reference.private.json').write_text(json.dumps(dict(path=str(config),sha256=sha(config))),encoding='utf-8')
   with self.assertRaisesRegex(RuntimeError,'original_caller_allowance_mismatch'):
    actual_prior_rpc_count(prior,dict(requestCount=98,maximumRequests=200000))
 def test_first_refuel_is_a_fresh_prepare_not_an_automatic_resubmit(self):
  a=Live(None);a.runtime=type('Config',(),dict(config=dict(firstOperation=dict(kind='refuel',itemId=1802,count=20))))()
  a.ctx=dict(sessionId='synthetic-owned',planetId=1);a.player=lambda:dict(stateHash='fresh-player')
  calls=[]
  def call(tool,args):
   calls.append((tool,args));return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='not-committed')
  a.call=call;work=a.prepare_first_work({},0)
  self.assertEqual('spherewright_commit_refuel',work['tool'])
  self.assertEqual([('spherewright_prepare_refuel',dict(a.ctx,itemId=1802,count=20,expectedPlayerStateHash='fresh-player'))],calls)
 def test_packet_preflight_and_execution_share_duplicate_receipt_admission_before_effects(self):
  steps=[dict(kind='wait-buffer',role='product',entity=7,itemId=1127,minimumCount=20,maximumSeconds=60),
   dict(kind='dump',role='product',queries=[])]
  # Structural validation alone admitted this real caller error; packet
  # preflight must use precisely the production admission before publishing.
  validate_steps(steps)
  a=Factory.__new__(Factory);a.schemas={};a.runtime=None
  a.step=lambda *_:self.fail('rejected packet cannot reach a world step')
  with self.assertRaisesRegex(RuntimeError,'immutable_plan_duplicate_roles'):a.validate_plan(steps)
  with self.assertRaisesRegex(RuntimeError,'immutable_plan_duplicate_roles'):a.execute_plan(steps,'packet')
 def test_partial_plan_handoff_requires_its_last_settled_world_step_and_an_explicit_wait(self):
  from handoff_blocked_buffer import blocked_suffix
  steps=[dict(kind='operation',role='chips'),dict(kind='dump',role='chip-proof'),
   dict(kind='wait-buffer',role='product',entity=7,itemId=1127,minimumCount=20),
   dict(kind='operation',role='take-back'),dict(kind='operation',role='silo')]
  wait,suffix=blocked_suffix(steps,'product','chips')
  self.assertEqual(20,wait['minimumCount']);self.assertEqual(['take-back','silo'],suffix)
  with self.assertRaisesRegex(RuntimeError,'exact_last_settled_prefix'):blocked_suffix(steps,'product','older-action')
  invalid=copy.deepcopy(steps);invalid[2]['kind']='operation'
  with self.assertRaisesRegex(RuntimeError,'explicit_positive_native_buffer'):blocked_suffix(invalid,'product','chips')
  invalid=copy.deepcopy(steps);invalid[2]['entity']='unresolved-reference'
  with self.assertRaisesRegex(RuntimeError,'explicit_positive_native_buffer'):blocked_suffix(invalid,'product','chips')
 def test_blocked_handoff_accepts_exact_completed_configuration_prefix(self):
  from handoff_blocked_buffer import blocked_suffix
  steps=[dict(kind='operation',role='earlier'),dict(kind='configure',role='select',entity=132,mode='sorter-filter',filterItemId=1501),
   dict(kind='wait-buffer',role='prisms',entity=43,itemId=1111,minimumCount=30),dict(kind='operation',role='extract')]
  wait,suffix=blocked_suffix(steps,'prisms','select')
  self.assertEqual(43,wait['entity']);self.assertEqual(['extract'],suffix)
  with self.assertRaisesRegex(RuntimeError,'exact_last_settled_prefix'):blocked_suffix(steps,'prisms','earlier')
 def test_blocked_first_step_can_follow_the_last_completed_plan_write(self):
  from handoff_blocked_buffer import blocked_suffix
  previous=[dict(kind='build-sorter',role='feed'),dict(kind='operation',role='save'),dict(kind='dump',role='cut')]
  wait=dict(kind='wait-buffer',role='stock',entity=7,itemId=1106,minimumCount=30)
  current=[wait,dict(kind='operation',role='transfer')]
  self.assertEqual((wait,['transfer']),blocked_suffix(current,'stock','save',previous))
  with self.assertRaisesRegex(RuntimeError,'exact_last_settled_prefix_required'):
   blocked_suffix(current,'stock','feed',previous)
  with self.assertRaisesRegex(RuntimeError,'exact_last_settled_prefix_required'):
   blocked_suffix(current,'stock','save')
 def test_blocked_handoff_accepts_only_a_settled_accounted_sorter_prefix(self):
  from handoff_blocked_buffer import blocked_suffix,settled_sorter_prefix
  step=dict(kind='build-sorter',role='sorter',source=4,destination=5,filterItemId=1123)
  wait=dict(kind='wait-buffer',role='product',entity=5,itemId=1123,minimumCount=2)
  self.assertEqual((wait,[]),blocked_suffix([step,wait],'product','sorter'))
  receipt=dict(actionId='original',actionKind='build',terminal=True,succeeded=True,state='completed',targetObjectIds=[9],
   constructionControl=dict(executionKind='structured_native',physicalIdleVerified=True,exactBindingVerified=True),
   itemDeltas=[dict(itemId=2011,delta=-1)])
  account=dict(originalActionId='original',actualConsumedBudget=dict(itemId=2011,count=1),materialReservations={})
  self.assertTrue(settled_sorter_prefix(step,receipt,account))
  for container,key,value in [(receipt,'state','outcome_unknown'),(receipt,'targetObjectIds',[]),
   (receipt['constructionControl'],'physicalIdleVerified',False),(account,'originalActionId','other'),
   (account,'materialReservations',{'pending':1}),(account['actualConsumedBudget'],'count',2)]:
   with self.subTest(key=key):
    old=container[key];container[key]=value;self.assertFalse(settled_sorter_prefix(step,receipt,account));container[key]=old
 def test_old_module_stamp_refuses_offline_before_game_or_file_loading(self):
  with tempfile.TemporaryDirectory() as folder:
   p=Path(folder)/'stamps.json';p.write_text(json.dumps(dict(passed=True,sourceSha='old')))
   r=Runtime.__new__(Runtime);r.config=dict(sourceSha='new',revisionStamps=str(p))
   with self.assertRaisesRegex(RuntimeError,'revision_stamp_source_changed_before_launch'):r.verify_revision_stamps()

 def test_failed_pre_recovery_audit_stops_wait_and_preserves_without_another_launch(self):
  import time,startup_to_action as gate
  with tempfile.TemporaryDirectory() as folder:
   (Path(folder)/'startup-readiness-abort.private.json').write_text('{}')
   a=Live(None);a.runtime=type('Evidence',(),dict(output=Path(folder)))()
   a.process=lambda:self.fail('aborted readiness cannot continue launching or recovering')
   with self.assertRaises(gate.StartupReadinessFailure):a.wait_ready(None,time.monotonic()+10)
   self.assertTrue(a.failure_requires_preservation(gate.StartupReadinessFailure()))
   a.loaded=True;self.assertFalse(a.failure_requires_preservation(gate.StartupReadinessFailure()))

 def test_pre_recovery_failure_never_automatically_saves_an_unexpected_loaded_world(self):
  a=Live(None);a.runtime=type('Evidence',(),dict(config={}))();a.preserve_unloaded_startup_only=True
  a.call=lambda *_:dict(gameLoaded=True,ownedBySpherewright=True,writesAllowed=True)
  with self.assertRaisesRegex(RuntimeError,'cannot_save_or_exit_an_already_loaded_world'):a.cleanup_known_state()

 def test_captured_route_hash_is_route_specific_and_not_generic_state_hash(self):
  route=json.loads((Path(__file__).parent/'fixtures/captured-voyager-route-disabled-auto-supply.json').read_text())
  self.assertFalse(route['budgetSufficient']);self.assertEqual(2,route['availableWarpers']);self.assertEqual(3,route['requiredWarpers'])
  self.assertEqual(route['routeStateHash'],resolve_refs(dict(ref='route.routeStateHash'),dict(route=route)))
  with self.assertRaises(KeyError):resolve_refs(dict(ref='route.stateHash'),dict(route=route))

 def test_warper_setting_requires_complete_exact_zero_transfer_readback(self):
  detail=dict(enabledBefore=False,enabledAfter=True,readbackComplete=True,packageContentsPreserved=True,conservationVerified=True,
   packageCountBefore=40,packageCountAfter=40,packageIncBefore=0,packageIncAfter=0,
   chamberCountBefore=2,chamberCountAfter=2,chamberIncBefore=0,chamberIncAfter=0)
  result=dict(terminal=True,succeeded=True,actionKind='configure-building',mechaWarperAutoSupplyReadback=detail)
  self.assertTrue(native_warper_auto_supply_enabled(result))
  for field,value in [('enabledAfter',None),('enabledBefore',True),('chamberCountAfter',20),('packageCountAfter',20),('packageContentsPreserved',False),('conservationVerified',False)]:
   changed=copy.deepcopy(result);changed['mechaWarperAutoSupplyReadback'][field]=value
   self.assertFalse(native_warper_auto_supply_enabled(changed),field)
  result['terminal']=False;self.assertFalse(native_warper_auto_supply_enabled(result))

 def test_warper_first_operation_uses_player_and_requires_nullable_cohort_echo(self):
  a=Live.__new__(Live);a.ctx=dict(sessionId='synthetic',planetId=104)
  a.runtime=type('Evidence',(),dict(config=dict(firstOperation=dict(entityId=0,recipeId=0,mode='enable-mecha-warper-auto-supply'))))()
  a.player=lambda:dict(stateHash='fresh-player-hash');a.entity=lambda _:self.fail('player setting cannot inspect entity0')
  args=[];plan=dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic')
  a.call=lambda name,value:args.append(value) or plan
  with self.assertRaisesRegex(RuntimeError,'cohort_echo_missing_no_commit'):a.prepare_first_work({},0)
  plan['plannedMechaWarperAutoSupplyEnabled']=True;a.prepare_first_work({},0)
  self.assertEqual('fresh-player-hash',args[-1]['expectedFactoryStateHash'])

 def test_normal_close_keeps_prior_caller_rpc_spending(self):
  a=Live.__new__(Live);a.active=None;a.cleanup_entered=False;a.prior_rpc_count=30;records={}
  a.runtime=type('Evidence',(),dict(config={},put=lambda _,name,value:records.update({name:value})))()
  a.call=lambda *_:dict(gameLoaded=False)
  a.c=type('Client',(),dict(close=lambda _:dict(requestCount=7,normalEof=True,processExitCode=0)))()
  a.normal_close_current_process=lambda:None;a.cleanup_known_state()
  self.assertEqual(30,records['client-close.private.json']['priorRpcCount']);self.assertEqual(7,records['client-close.private.json']['requestCount'])
  self.assertIsNone(a.c)

 def test_only_authoritative_menu_prepare_refusal_allows_fresh_cleanup(self):
  a=Live.__new__(Live);a.active=None;a.cleanup_entered=False;a.ctx=None
  session=dict(gameLoaded=True,ownedBySpherewright=True,writesAllowed=True,sessionId='owned',localPlanetId=104,revision=1)
  calls=[]
  def refused(tool,args):
   calls.append(tool)
   if tool=='spherewright_get_session_state':return session
   raise ToolRefused(tool,dict(code='STALE_STATE',message='not grounded'))
  a.call=refused
  for _ in range(2):
   with self.assertRaises(ToolRefused):a.cleanup_known_state()
   self.assertFalse(a.cleanup_entered);self.assertIsNone(a.active)
  self.assertEqual(2,calls.count('spherewright_prepare_return_to_main_menu'))

  def unknown(tool,args):
   if tool=='spherewright_get_session_state':return session
   raise TimeoutError('prepare transport outcome unavailable')
  a.call=unknown
  with self.assertRaises(TimeoutError):a.cleanup_known_state()
  self.assertTrue(a.cleanup_entered)
  with self.assertRaisesRegex(RuntimeError,'original_cleanup_or_action_unsettled'):a.cleanup_known_state()

 def test_menu_commit_uncertainty_never_reopens_cleanup(self):
  a=Live.__new__(Live);a.active=None;a.cleanup_entered=False;a.ctx=None
  session=dict(gameLoaded=True,ownedBySpherewright=True,writesAllowed=True,sessionId='owned',localPlanetId=104,revision=1)
  a.call=lambda tool,args:session if tool=='spherewright_get_session_state' else dict(planToken='synthetic')
  def uncertain(*args):
   a.active='unresolved_submission:normal-save-menu'
   raise TimeoutError('commit outcome unavailable')
  a.commit=uncertain
  with self.assertRaises(TimeoutError):a.cleanup_known_state()
  self.assertTrue(a.cleanup_entered)
  with self.assertRaisesRegex(RuntimeError,'original_cleanup_or_action_unsettled'):a.cleanup_known_state()

 def test_caller_handoff_is_not_reported_as_a_normal_save(self):
  a=Factory.__new__(Factory);a.c=object();a.cleanup_entered=True;a.refs={};a.used={};a.material_holds={};records={}
  a.runtime=SimpleNamespace(put=lambda name,value:records.update({name:value}))
  a.validate_plan=lambda _:None
  a.step=lambda _:setattr(a,'c',None)
  a.execute_plan([dict(kind='handoff-caller',role='handoff')],'observed')
  self.assertTrue(records['observed-complete.private.json']['callerHandoffOnly'])
  self.assertFalse(records['observed-complete.private.json']['normalSavedAndClosed'])

 def test_dump_allows_explicit_blueprint_export_but_never_a_game_write(self):
  query=dict(name='native',tool='spherewright_export_blueprint',arguments=dict(entities=[]))
  validate_steps([dict(kind='dump',role='export',queries=[query])])
  for bad in ('spherewright_commit_blueprint_build','spherewright_prepare_save',None):
   with self.subTest(tool=bad),self.assertRaisesRegex(ValueError,'immutable_dump_read_queries_required'):
    validate_steps([dict(kind='dump',role='bad',queries=[dict(query,tool=bad)])])
  with self.assertRaisesRegex(ValueError,'immutable_dependency_read_tool_required'):
   validate_steps([dict(kind='operation',role='bad',prepareTool='spherewright_prepare_save',arguments={},
    reads=[dict(name='bad',tool='spherewright_commit_save')])])

 def test_candidate_blueprint_executor_is_bound_before_any_action(self):
  from unittest.mock import patch
  config=dict(existingEntities={},continuationProfile='rc07-home-after-primary')
  a=Factory(SimpleNamespace(config=config));bound=a.blueprint_execute
  self.assertTrue(callable(bound))
  with patch('blueprint_executor.execute',side_effect=AssertionError('late code replacement')):
   self.assertIs(a.blueprint_execute,bound)
  old=Factory(SimpleNamespace(config=dict(existingEntities={})))
  self.assertIsNone(old.blueprint_execute)

 def test_only_explicit_unaccepted_stale_reprepares_with_new_evidence_role(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;seen=[];health=[];receipts=[]
  a.runtime=type('Evidence',(),dict(put=lambda _,name,value:receipts.append((name,value))))()
  a.state=lambda:health.append(True)
  def once(step,commit_requested):
   seen.append(step['role'])
   if len(seen)==1:
    captured=json.loads((Path(__file__).parent/'fixtures/captured-unaccepted-transfer-stale.json').read_text())
    raise NativePreacceptanceRefusal(captured['tool'],captured['error'])
   return dict(terminal=True,state='succeeded',actionId='new-original')
  a.native_operation_once=once
  with patch('factory.time.sleep') as sleep:r=a.native_operation(dict(role='dose',freshStaleMaximumSeconds=5))
  self.assertEqual(['dose','dose-fresh-01'],seen);self.assertEqual([True],health)
  sleep.assert_called_once_with(2)
  self.assertFalse(receipts[0][1]['actionAccepted']);self.assertEqual('new-original',r['actionId'])

 def test_native_low_speed_commit_refusal_clears_only_its_unaccepted_submission(self):
  detail=dict(code='ACTION_REJECTED',retryable=True,message='native_navigation_recent_low_speed_inspection_required')
  a=Live.__new__(Live);a.active=None;a.runtime=type('Evidence',(),dict(put=lambda *_:None))()
  def call(tool,args):raise ToolRefused(tool,detail)
  a.call=call
  with self.assertRaises(NativePreacceptanceRefusal):a.commit('nav','spherewright_commit_move',{})
  self.assertIsNone(a.active)
  detail['message']='native_navigation_other_failure'
  with self.assertRaises(ToolRefused):a.commit('other','spherewright_commit_move',{})
  self.assertEqual('unresolved_submission:other',a.active)

 def test_remote_action_family_refusal_does_not_retry_as_changing_stale_state(self):
  a=Factory.__new__(Factory);a.active=None;seen=[]
  def once(step,commit_requested):
   seen.append(step['role'])
   raise NativePreacceptanceRefusal('spherewright_commit_handcraft',dict(code='STALE_STATE',retryable=True,
    message='The remote reserve admits finite move/harvest, exact normal factory/station configuration, ordinary package/storage or fleet transfer, native refuel and save only; construction needs its separately proved native drone lease.'))
  a.native_operation_once=once
  with self.assertRaises(NativePreacceptanceRefusal):
   a.native_operation(dict(role='craft',prepareTool='spherewright_prepare_handcraft',freshStaleMaximumSeconds=30))
  self.assertEqual(['craft'],seen)

 def test_navigation_reprepares_after_its_classified_low_speed_commit_refusal(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;seen=[];receipts=[]
  a.runtime=type('Evidence',(),dict(put=lambda _,name,value:receipts.append((name,value))))();a.state=lambda:None
  def once(step,commit_requested):
   seen.append(step['role'])
   if len(seen)==1:
    raise NativePreacceptanceRefusal('spherewright_commit_move',dict(code='ACTION_REJECTED',retryable=True,
     message='native_navigation_recent_low_speed_inspection_required'))
   return dict(terminal=True,actionId='one-accepted-navigation')
  a.native_operation_once=once
  with patch('factory.time.sleep'):
   result=a.native_operation(dict(role='nav',prepareTool='spherewright_prepare_move',
    arguments=dict(useNativeNavigation=True),freshStaleMaximumSeconds=60))
  self.assertEqual(['nav','nav-fresh-01'],seen)
  self.assertFalse(receipts[0][1]['actionAccepted']);self.assertEqual('one-accepted-navigation',result['actionId'])

 def test_native_navigation_reobserves_only_its_unaccepted_low_speed_refusal(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;seen=[];receipts=[]
  a.runtime=type('Evidence',(),dict(put=lambda _,name,value:receipts.append((name,value))))()
  a.state=lambda:None
  def once(step,commit_requested):
   seen.append(step['role'])
   if len(seen)==1:
    raise ToolRefused('spherewright_prepare_move',dict(code='ACTION_REJECTED',retryable=True,
     message='native_navigation_recent_low_speed_inspection_required'))
   return dict(terminal=True,actionId='one-native-move')
  a.native_operation_once=once
  step=dict(role='nav',prepareTool='spherewright_prepare_move',arguments=dict(useNativeNavigation=True),freshStaleMaximumSeconds=60)
  with patch('factory.time.sleep') as sleep:result=a.native_operation(step)
  self.assertEqual(['nav','nav-fresh-01'],seen);sleep.assert_called_once_with(2)
  self.assertEqual('nav-unaccepted-motion.private.json',receipts[0][0])
  self.assertFalse(receipts[0][1]['actionAccepted']);self.assertEqual('one-native-move',result['actionId'])

 def test_native_motion_reobservation_keeps_exact_scope_and_original_handle(self):
  base=dict(code='ACTION_REJECTED',retryable=True,message='native_navigation_recent_low_speed_inspection_required')
  cases=[('spherewright_commit_move',base,True,None,60),
   ('spherewright_prepare_move',dict(base,message='native_navigation_idle_binding_required'),True,None,60),
   ('spherewright_prepare_move',dict(base,retryable=False),True,None,60),
   ('spherewright_prepare_move',base,False,None,60),
   ('spherewright_prepare_move',base,True,'accepted-original',60),
   ('spherewright_prepare_move',base,True,None,0)]
  for tool,detail,native,active,seconds in cases:
   with self.subTest(tool=tool,detail=detail,native=native,active=active,seconds=seconds):
    a=Factory.__new__(Factory);a.active=active;seen=[]
    def once(*_):seen.append(True);raise ToolRefused(tool,detail)
    a.native_operation_once=once
    with self.assertRaises(ToolRefused):
     a.native_operation(dict(role='nav',prepareTool='spherewright_prepare_move',
      arguments=dict(useNativeNavigation=native),freshStaleMaximumSeconds=seconds))
    self.assertEqual([True],seen)

 def test_native_motion_reobservation_stops_at_the_existing_attempt_limit(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;seen=[];receipts=[]
  a.runtime=type('Evidence',(),dict(put=lambda _,name,value:receipts.append((name,value))))()
  a.state=lambda:None
  def once(step,commit_requested):
   seen.append(step['role'])
   raise ToolRefused('spherewright_prepare_move',dict(code='ACTION_REJECTED',retryable=True,
    message='native_navigation_recent_low_speed_inspection_required'))
  a.native_operation_once=once
  with patch('factory.time.sleep'),patch('factory.time.monotonic',return_value=0):
   with self.assertRaises(ToolRefused):
    a.native_operation(dict(role='nav',prepareTool='spherewright_prepare_move',
     arguments=dict(useNativeNavigation=True),freshStaleMaximumSeconds=60))
  self.assertEqual(16,len(seen));self.assertEqual('nav-fresh-15',seen[-1]);self.assertEqual(16,len(receipts))

 def test_native_motion_reobservation_keeps_the_original_time_deadline(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;seen=[]
  a.runtime=type('Evidence',(),dict(put=lambda *_:None))();a.state=lambda:None
  def once(*_):
   seen.append(True)
   raise ToolRefused('spherewright_prepare_move',dict(code='ACTION_REJECTED',retryable=True,
    message='native_navigation_recent_low_speed_inspection_required'))
  a.native_operation_once=once
  with patch('factory.time.sleep'),patch('factory.time.monotonic',side_effect=[0,0,0,5]):
   with self.assertRaises(ToolRefused):
    a.native_operation(dict(role='nav',prepareTool='spherewright_prepare_move',
     arguments=dict(useNativeNavigation=True),freshStaleMaximumSeconds=5))
  self.assertEqual([True],seen)

 def test_captured_transfer_refusal_has_no_accepted_handle(self):
  captured=json.loads((Path(__file__).parent/'fixtures/captured-unaccepted-transfer-stale.json').read_text())
  a=Live.__new__(Live);a.active=None;a.runtime=type('Evidence',(),dict(put=lambda *_:None))()
  def call(*_):raise ToolRefused(captured['tool'],captured['error'])
  a.call=call
  with self.assertRaises(NativePreacceptanceRefusal) as result:a.commit('original',captured['tool'],dict(planToken='synthetic',idempotencyKey='synthetic'))
  self.assertIsNone(a.active);self.assertEqual('STALE_STATE',result.exception.error['code'])

 def test_unknown_or_accepted_failure_never_reprepares(self):
  for error,active in [(ToolRefused('commit',dict(code='REQUEST_TIMEOUT')),'unresolved_submission:dose'),
    (NativePreacceptanceRefusal('commit',dict(code='STALE_STATE')),'original-accepted'),
    (AcceptedActionFailure('terminal failed',dict(actionId='original',terminal=True)),None)]:
   a=Factory.__new__(Factory);a.active=active;calls=[]
   def once(*_):calls.append(True);raise error
   a.native_operation_once=once
   with self.assertRaises(type(error)):a.native_operation(dict(role='dose',freshStaleMaximumSeconds=5))
   self.assertEqual([True],calls)

 def test_build_reobserves_player_after_unaccepted_player_state_change(self):
  from unittest.mock import patch
  a=Factory.__new__(Factory);a.active=None;a.ctx=dict(sessionId='session',planetId=104)
  a.runtime=SimpleNamespace(config=dict(maximumFundingWaitSeconds=30));a.state=lambda:None
  players=iter([dict(stateHash='old'),dict(stateHash='fresh')]);a.player=lambda:next(players)
  calls=[];prepared=dict(prepared=True)
  def call(tool,args):
   calls.append((tool,dict(args)))
   if len(calls)==1:raise ToolRefused(tool,dict(code='STALE_STATE',retryable=True,
    message='Player inventory, construction queue, or position changed after inspection.'))
   return prepared
  a.call=call
  with patch('factory.time.sleep'):
   result,player=a.prepare_build(dict(buildingItemId=2011,expectedSourceStateHash='source'))
  self.assertIs(result,prepared);self.assertEqual('fresh',player['stateHash'])
  self.assertEqual(['old','fresh'],[args['expectedPlayerStateHash'] for _,args in calls])
  self.assertTrue(all(tool=='spherewright_prepare_build' and args['expectedSourceStateHash']=='source' for tool,args in calls))

 def test_build_does_not_reprepare_other_refusals_or_an_active_action(self):
  cases=[(dict(code='STALE_STATE',retryable=True,message='Source endpoint changed.'),None),
   (dict(code='STALE_STATE',retryable=False,message='Player inventory, construction queue, or position changed after inspection.'),None),
   (dict(code='STALE_STATE',retryable=True,message='Player inventory, construction queue, or position changed after inspection.'),'accepted')]
  for error,active in cases:
   with self.subTest(error=error,active=active):
    a=Factory.__new__(Factory);a.active=active;a.ctx={};a.runtime=SimpleNamespace(config=dict(maximumFundingWaitSeconds=30))
    a.state=lambda:None;a.player=lambda:dict(stateHash='state');calls=[]
    def call(tool,args):calls.append(tool);raise ToolRefused(tool,error)
    a.call=call
    with self.assertRaises(ToolRefused):a.prepare_build(dict(buildingItemId=2011))
    self.assertEqual(['spherewright_prepare_build'],calls)

 def test_belt_between_uses_both_fresh_endpoint_hashes(self):
  a=Factory.__new__(Factory);a.ctx=dict(planetId=104);a.refs={'source':[7],'destination':[8]};a.state=lambda:None
  a.entity=lambda i:dict(objectId=i,endpointStateHash='endpoint-'+str(i));seen=[]
  a.build=lambda role,args,maximum:seen.append((role,args,maximum)) or 'built'
  step=dict(kind='build-belt-between',role='join',source='source',destination='destination',maximumNewBelts=4)
  validate_steps([step]);self.assertEqual('built',a.step(step))
  self.assertEqual(('join',dict(buildingItemId=2001,sourceObjectId=7,expectedSourceStateHash='endpoint-7',
   destinationObjectId=8,expectedDestinationStateHash='endpoint-8',beltPathMode='native_grid'),4),seen[0])
  with self.assertRaisesRegex(ValueError,'immutable_belt_endpoints_invalid'):
   validate_steps([dict(step,source=7,destination=7)])

 def test_dependent_plan_requires_actual_complete_receipt(self):
  with tempfile.TemporaryDirectory() as folder:
   a=Factory.__new__(Factory);a.runtime=type('Evidence',(),dict(output=Path(folder)))()
   (Path(folder)/'continuation-003-failure.private.json').write_text('{}')
   with self.assertRaisesRegex(RuntimeError,'plan_predecessor_did_not_complete'):
    a.require_completed_predecessor(4,dict(requiresCompletedPlanSequence=3))
   (Path(folder)/'continuation-003-complete.private.json').write_text('{}')
   a.require_completed_predecessor(4,dict(requiresCompletedPlanSequence=3))
   with self.assertRaisesRegex(RuntimeError,'invalid_plan_predecessor'):
    a.require_completed_predecessor(4,dict(requiresCompletedPlanSequence=4))

 def test_long_evidence_path_rejects_complete_packet_before_any_game_step(self):
  with tempfile.TemporaryDirectory() as folder:
   a=Factory.__new__(Factory);a.schemas={'spherewright_get_session_state':dict(properties={},required=[])}
   a.runtime=type('Evidence',(),dict(output=Path(folder)))();seen=[];a.step=lambda s:seen.append(s)
   steps=[dict(kind='read',role='short',tool='spherewright_get_session_state'),dict(kind='read',role='x'*260,tool='spherewright_get_session_state')]
   with self.assertRaisesRegex(RuntimeError,'immutable_plan_evidence_path_too_long'):a.execute_plan(steps,'new')
   self.assertEqual([],seen)

 def test_actual_returning_to_sending_race_waits_then_fresh_prepares_without_clearing_cargo(self):
  from unittest.mock import patch
  a=Live.__new__(Live);a.ctx=dict(sessionId='same',planetId=104);a.active=None;a.state=lambda:None
  a.runtime=type('Evidence',(),dict(config={},put=lambda *_:None))()
  base=dict(itemId=2011,pickTargetObjectId=1,insertTargetObjectId=2,filterItemId=None)
  samples=iter([dict(base,inserterStage='Returning',buffers=[],configurationStateHash='returning'),
   dict(base,inserterStage='Sending',buffers=[dict(itemId=1106,count=1)],configurationStateHash='sending'),
   dict(base,inserterStage='Inserting',buffers=[dict(itemId=1106,count=1)],configurationStateHash='inserting')])
  a.entity=lambda _:next(samples);calls=[]
  def prepare(name,args):
   calls.append(args)
   if len(calls)==1:raise ToolRefused(name,dict(code='ACTION_REJECTED'))
   return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='native-fresh')
  a.call=prepare
  with patch('driver.time.sleep'):q=a.prepare_sorter_filter_when_ready('volatile',7,1201)
  self.assertEqual('native-fresh',q['planToken']);self.assertEqual(['returning','inserting'],[c['expectedFactoryStateHash']for c in calls])

 def test_research_configuration_binds_fresh_current_tech_separately_from_recipe(self):
  a=Live.__new__(Live);a.ctx=dict(sessionId='same',planetId=104)
  a.runtime=type('Evidence',(),dict(put=lambda *_:None))();a.entity=lambda _:dict(stateHash='native-full-hash')
  args_seen=[]
  def call(name,args):
   if name=='spherewright_get_progression_state':return dict(currentTechId=1303)
   args_seen.append(args)
   if args.get('mode')=='research' and args.get('techId')!=1303:raise ToolRefused(name,dict(code='INVALID_TECHNOLOGY'))
   return dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic')
  a.call=call;a.commit=lambda *_:'original';a.successful_original=lambda _:dict(succeeded=True)
  a.configure('fresh-research',7,0,'research')
  self.assertEqual(1303,args_seen[0]['techId']);self.assertEqual(0,args_seen[0]['recipeId'])

 def test_production_short_crossing_checks_fresh_terminal_evidence_before_commit(self):
  sample=json.loads((Path(__file__).parent/'fixtures/captured-observed-short-crossing.json').read_text())
  player=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text())['player'];player['coreEnergy']=1600000000
  end=sample['surfacePreview']['samples'][-1]['position'];args=dict(arrivalTolerance=1.5,expectedPlayerStateHash='synthetic',**{'target'+k.upper():end[k]*1.001 for k in'xyz'})
  q=dict(sample,prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic')
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=104);a.refs={}
  a.schemas=json.loads((Path(__file__).parent/'fixtures/captured-sdk-plan-schemas.json').read_text())
  a.runtime=type('Evidence',(),dict(config=dict(ordinaryConstructionPlanetIds=[104]),put=lambda *_:None))()
  a.call=lambda name,_:player if name=='spherewright_get_player_state' else q
  a.commit=lambda *_:self.fail('invalid fresh landing evidence cannot accept a Move')
  step=dict(kind='prepare-only',role='reviewed',prepareTool='spherewright_prepare_move',arguments=args,
    reads=[dict(name='p',tool='spherewright_get_player_state')],requireObservedShortCrossingDryLanding=True)
  self.assertIs(q,a.native_operation(step,commit_requested=False))
  q['surfacePreview']['samples'][-1]['shoreRisk']='detected'
  with self.assertRaisesRegex(RuntimeError,'fresh_short_crossing_dry_landing_unproved_no_commit'):a.native_operation(step)

 def test_real_short_crossing_requires_complete_observation_and_sufficient_dry_terminal_suffix(self):
  sample=json.loads((Path(__file__).parent/'fixtures/captured-observed-short-crossing.json').read_text())
  player=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text())['player'];player['coreEnergy']=1600000000
  end=sample['surfacePreview']['samples'][-1]['position'];args=dict(arrivalTolerance=1.5,**{'target'+k.upper():end[k]*1.001 for k in 'xyz'})
  self.assertFalse(fully_observed_dry_surface(sample))
  self.assertTrue(observed_short_crossing_dry_landing(sample,args,player))
  for bad in [dict(args,arrivalTolerance=.5),dict(args,targetX=400)]:self.assertFalse(observed_short_crossing_dry_landing(sample,bad,player))
  self.assertFalse(observed_short_crossing_dry_landing(sample,args,dict(player,coreEnergy=1279999999)))
  for field,value in [('state','partial'),('unknownSampleCount',1),('arcLengthMetres',64)]:
   bad=copy.deepcopy(sample);bad['surfacePreview'][field]=value;self.assertFalse(observed_short_crossing_dry_landing(bad,args,player))
  for field,value in [('groundHit',False),('waterHit',False),('groundBelowWaterMetres',None),('groundBelowWaterMetres',.1)]:
   bad=copy.deepcopy(sample);bad['surfacePreview']['samples'][-1][field]=value;self.assertFalse(observed_short_crossing_dry_landing(bad,args,player))
  move=dict(kind='operation',role='crossing',prepareTool='spherewright_prepare_move',arguments=args,requireObservedShortCrossingDryLanding=True)
  with self.assertRaisesRegex(ValueError,'short_crossing_requires_immediate_strict_stop'):validate_steps([move])
  validate_steps([move,dict(kind='wait-player-still',role='native-stop',maximumSeconds=45,minimumCoreEnergy=1280000000)])

 def test_existing_evidence_role_rejects_whole_plan_before_any_game_step(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);(root/'used-p-before.private.json').write_text('{}')
   a=Factory.__new__(Factory);a.schemas={'spherewright_get_session_state':dict(properties={},required=[])}
   a.runtime=type('Evidence',(),dict(output=root))();called=[];a.step=lambda s:called.append(s)
   steps=[dict(kind='read',role='fresh',tool='spherewright_get_session_state'),dict(kind='read',role='used',tool='spherewright_get_session_state')]
   with self.assertRaisesRegex(RuntimeError,'immutable_plan_role_previously_used:used'):a.execute_plan(steps,'next')
   self.assertEqual([],called)
   self.assertEqual('{}',(root/'used-p-before.private.json').read_text())

 def test_captured_dry_preview_can_still_end_in_a_real_stalled_move(self):
  sample=json.loads((Path(__file__).parent/'fixtures/captured-dry-preview-stalled-walk.json').read_text())
  self.assertTrue(fully_observed_dry_surface(sample))
  self.assertFalse(sample['originalOutcome']['succeeded'])
  self.assertTrue(sample['originalOutcome']['doNotRetrySameTarget'])
  for field,value in [('state','partial'),('unknownSampleCount',1),('shoreRisk','detected'),('arcLengthMetres',65)]:
   bad=copy.deepcopy(sample);bad['surfacePreview'][field]=value
   self.assertFalse(fully_observed_dry_surface(bad))
  for field,value in [('groundHit',False),('waterHit',None),('groundBelowWaterMetres',None),('groundBelowWaterMetres',0)]:
   bad=copy.deepcopy(sample);bad['surfacePreview']['samples'][0][field]=value
   self.assertFalse(fully_observed_dry_surface(bad))
  dry=copy.deepcopy(sample)
  for row in dry['surfacePreview']['samples']:row.update(waterHit=False,groundBelowWaterMetres=None)
  self.assertTrue(fully_observed_dry_surface(dry))
  sparse=copy.deepcopy(dry);sparse['surfacePreview']['samples']=sparse['surfacePreview']['samples'][::10]
  self.assertFalse(fully_observed_dry_surface(sparse))

 def test_remote_move_uses_native_admission_without_mandatory_dry_preview(self):
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=402)
  a.runtime=SimpleNamespace(config=dict(ordinaryConstructionPlanetIds=[104]),put=lambda *_:None)
  a.schemas={name:dict(properties={k:{} for k in keys},required=[]) for name,keys in {
   'spherewright_prepare_move':('sessionId','planetId','targetX','targetY','targetZ','expectedPlayerStateHash'),
   'spherewright_commit_move':('sessionId','planetId','planToken','idempotencyKey')}.items()}
  dry=json.loads((Path(__file__).parent/'fixtures/captured-dry-preview-stalled-walk.json').read_text())
  q=dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='prepared',surfacePreview=copy.deepcopy(dry['surfacePreview']))
  a.call=lambda *_:q;commits=[]
  a.commit=lambda *x:commits.append(x) or 'original';a.successful_original=lambda _:dict(succeeded=True)
  step=dict(role='remote',prepareTool='spherewright_prepare_move',arguments=dict(targetX=1,targetY=2,targetZ=3,expectedPlayerStateHash='fresh'))
  observed=copy.deepcopy(q['surfacePreview'])
  q['surfacePreview']=dict(state='unavailable',reasonCode='surface_span_outside_bounded_preview',samples=[])
  a.native_operation_once(step);self.assertEqual(1,len(commits))
  self.assertIs(q,a.native_operation_once(step,commit_requested=False))
  q['surfacePreview']=copy.deepcopy(observed);q['surfacePreview']['samples']=q['surfacePreview']['samples'][::10]
  a.native_operation_once(step);self.assertEqual(2,len(commits))
  a.runtime.config=dict(authorizedPlanetIds=[104,402])
  q['surfacePreview']=observed;q['commitAllowedNow']=False
  with self.assertRaisesRegex(RuntimeError,'native_operation_not_prepared'):a.native_operation_once(step)
  self.assertEqual(2,len(commits))

 def test_opted_in_production_move_rejects_unknown_terrain_before_commit(self):
  sample=json.loads((Path(__file__).parent/'fixtures/captured-dry-preview-stalled-walk.json').read_text())
  q=dict(sample,prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic')
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=7);a.refs={}
  a.schemas=json.loads((Path(__file__).parent/'fixtures/captured-sdk-plan-schemas.json').read_text())
  events=[];a.runtime=type('Evidence',(),dict(put=lambda _,name,value:events.append(name)))()
  a.call=lambda *_:q;a.commit=lambda *_:self.fail('terrain rejection must never accept an action')
  step=dict(kind='prepare-only',role='actual-advisory',prepareTool='spherewright_prepare_move',requireFullyObservedDrySurface=True,
    arguments=dict(targetX=1.,targetY=200.,targetZ=1.,expectedPlayerStateHash='synthetic'))
  self.assertIs(q,a.native_operation(step,commit_requested=False))
  q['surfacePreview']['samples'][0]['waterHit']=None
  with self.assertRaisesRegex(RuntimeError,'fresh_move_dry_surface_advisory_unproved_no_commit'):
   a.native_operation(step,commit_requested=True)

 def test_native_elevated_free_span_forwards_observed_layers_without_changing_material_writer(self):
  a=Factory.__new__(Factory);a.state=lambda:None;a.layout=lambda p:p
  a.ctx=dict(sessionId='synthetic',planetId=101)
  calls=[];a.build=lambda role,args,maximum:calls.append((role,args,maximum))
  a.step(dict(kind='build-free-belt',role='native-observed',maximumNewBelts=13,candidates=[dict(
    start=dict(x=1.,y=200.,z=1.),end=dict(x=2.,y=200.,z=2.),beltPathMode='native_elevated_grid',
    beltStartAltitudeLevel=1,beltEndAltitudeLevel=1)]))
  self.assertEqual(1,len(calls));self.assertEqual(13,calls[0][2]);self.assertEqual('native_elevated_grid',calls[0][1]['beltPathMode'])
  self.assertEqual((1,1),(calls[0][1]['beltStartAltitudeLevel'],calls[0][1]['beltEndAltitudeLevel']))

 def test_ordinary_home_resume_uses_native_null_candidate_and_no_confirmation_profile(self):
  c=dict(recoveryMode='default',sourceRole='primary',planetId=101,sourceTick=200,ticketMinimumGameTick=198,expectedNativeVersion='synthetic-version')
  p=dict(recoveryMode='default',expectedPlanetId=101,sourceGameVersion='synthetic-version',targetGameVersion='synthetic-version',
    userConfirmationRequired=False,commitAllowedNow=True,commitBlockers=[],additionalVoyagerGameTicks=0,
    originalJourneyMaximumGameTicks=None,effectiveJourneyMaximumGameTicks=None,
    candidateGameTick=None,minimumGameTick=198,exactEmbeddedIdentityVerified=False,recoveryEvidenceVersion=0,
    **{k:False for k in ('remotePrimaryRecoveryAuthorizationUsed','failedLandingRecoveryAuthorizationUsed',
      'completedSavedLandingAdmissionUsed','opensSavedWorldOnly','previousAutomationRemainsStopped','newChargingProhibited')})
  self.assertTrue(ordinary_owned_resume_echo(c,p))
  for key,value in [('candidateGameTick',0),('minimumGameTick',197),('userConfirmationRequired',True),
      ('sourceGameVersion','other-version'),('opensSavedWorldOnly',True),('originalJourneyMaximumGameTicks',0)]:
   with self.subTest(key=key):self.assertFalse(ordinary_owned_resume_echo(c,dict(p,**{key:value})))
  quarantined=dict(c,sourceRole='lastExit',quarantinedDefaultLastExit=True,isolatedPaidBeltBuilds=[{}],
   sourcePrimaryGameTick=190,originalQuarantineMinimumTick=195)
  self.assertTrue(ordinary_owned_resume_echo(quarantined,p))
  self.assertTrue(ordinary_owned_resume_echo(dict(quarantined,isolatedPaidBeltBuilds=[],quarantinedNavigationOriginals=[{}]),p))
  self.assertFalse(ordinary_owned_resume_echo(quarantined,dict(p,minimumGameTick=194)))
  self.assertFalse(ordinary_owned_resume_echo(quarantined,dict(p,minimumGameTick=201)))
  self.assertFalse(ordinary_owned_resume_echo(dict(quarantined,isolatedPaidBeltBuilds=[]),p))
  verified=dict(c,recoveryMode='verified_newer_lastexit',sourceRole='lastExit')
  p.update(recoveryMode='verified_newer_lastexit',candidateGameTick=200,minimumGameTick=200,
    exactEmbeddedIdentityVerified=True,recoveryEvidenceVersion=1)
  self.assertTrue(ordinary_owned_resume_echo(verified,p))
  p['candidateGameTick']=199;self.assertFalse(ordinary_owned_resume_echo(verified,p))

 def test_ordinary_primary_accepts_a_native_ticket_advanced_within_the_complete_saved_source(self):
  config = dict(recoveryMode='default', sourceRole='primary', planetId=101, sourceTick=200,
      ticketMinimumGameTick=198, expectedNativeVersion='synthetic-version')
  plan = dict(recoveryMode='default', expectedPlanetId=101, sourceGameVersion='synthetic-version',
      targetGameVersion='synthetic-version', userConfirmationRequired=False, commitAllowedNow=True,
      commitBlockers=[], additionalVoyagerGameTicks=0, originalJourneyMaximumGameTicks=None,
      effectiveJourneyMaximumGameTicks=None, candidateGameTick=None, minimumGameTick=200,
      exactEmbeddedIdentityVerified=False, recoveryEvidenceVersion=0,
      **{key: False for key in ('remotePrimaryRecoveryAuthorizationUsed', 'failedLandingRecoveryAuthorizationUsed',
          'completedSavedLandingAdmissionUsed', 'opensSavedWorldOnly', 'previousAutomationRemainsStopped', 'newChargingProhibited')})
  for minimum in (198, 199, 200):
   self.assertTrue(ordinary_owned_resume_echo(config, dict(plan, minimumGameTick=minimum)))
  for minimum in (197, 201, None, True):
   self.assertFalse(ordinary_owned_resume_echo(config, dict(plan, minimumGameTick=minimum)))
  self.assertEqual(198, config['ticketMinimumGameTick'])

 def test_expired_ordinary_primary_requires_its_exact_native_confirmed_candidate(self):
  c=dict(recoveryMode='reauthorize_expired_primary',sourceRole='primary',planetId=101,
      sourceTick=200,expectedNativeVersion='synthetic-version')
  p=dict(recoveryMode=c['recoveryMode'],expectedPlanetId=101,sourceGameVersion='synthetic-version',
      targetGameVersion='synthetic-version',userConfirmationRequired=True,commitAllowedNow=False,
      commitBlockers=[dict(code='USER_CONFIRMATION_REQUIRED')],additionalVoyagerGameTicks=0,
      originalJourneyMaximumGameTicks=None,effectiveJourneyMaximumGameTicks=None,
      candidateGameTick=200,minimumGameTick=200,exactEmbeddedIdentityVerified=True,
      recoveryEvidenceVersion=2,confirmationDigest='synthetic-native-digest',
      **{k:False for k in ('remotePrimaryRecoveryAuthorizationUsed','failedLandingRecoveryAuthorizationUsed',
       'completedSavedLandingAdmissionUsed','opensSavedWorldOnly','previousAutomationRemainsStopped','newChargingProhibited')})
  self.assertTrue(ordinary_owned_resume_echo(c,p))
  for key,value in [('candidateGameTick',199),('minimumGameTick',199),('confirmationDigest',''),
      ('recoveryEvidenceVersion',1),('userConfirmationRequired',False),('commitAllowedNow',True),
      ('sourceGameVersion','other-version'),('opensSavedWorldOnly',True)]:
   with self.subTest(key=key):self.assertFalse(ordinary_owned_resume_echo(c,dict(p,**{key:value})))
  self.assertFalse(ordinary_owned_resume_echo(dict(c,sourceRole='lastExit'),p))

 def test_ordinary_home_build_uses_its_real_result_branch_and_never_refunds_a_postcheck_failure(self):
  for delta,valid in [(-2,True),(-1,False)]:
   a=Factory.__new__(Factory);a.ctx=dict(planetId=104);a.used={};a.refs={}
   a.runtime=type('Evidence',(),dict(config=dict(planetId=104,ordinaryConstructionPlanetIds=[104],materialCeilings={'2001':4},maximumFundingWaitSeconds=1),put=lambda *_:None))()
   a.prepare_build=lambda _: (dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='synthetic',itemBudget=[dict(itemId=2001,count=2)]),dict(inventory=[dict(itemId=2001,count=3)]))
   a.commit=lambda *_:'original';a.successful_original=lambda _:dict(actionId='original',targetObjectIds=[100,101],itemDeltas=[dict(itemId=2001,delta=delta)])
   a.state=lambda:None;a.player=lambda:dict(inventory=[dict(itemId=2001,count=1)],constructionDrones=dict(working=0,idle=3,total=3,pendingBuildTargets=0,pendingRepairTargets=0))
   a.entity=lambda i:dict(objectId=i,itemId=2001)
   if valid:
    a.build('home-feed',dict(buildingItemId=2001),2);self.assertEqual([100,101],a.refs['home-feed'])
   else:
    with self.assertRaisesRegex(RuntimeError,'ordinary_build_original_debit_or_entities_unproved'):a.build('home-feed',dict(buildingItemId=2001),2)
   self.assertEqual(2,a.used[2001])
 def test_current_native_checkpoint_follows_owned_ticket_without_dropping_historical_roles(self):
  with tempfile.TemporaryDirectory() as folder:
   root=Path(folder);durable=root/'durable';durable.mkdir();primary=root/'Spherewright_owned.dsv';primary.write_bytes(b'synthetic')
   current=root/'Spherewright_PreFlight_synthetic-new.dsv';current.write_bytes(b'synthetic');old=root/'Spherewright_PreFlight_synthetic-old.dsv';old.write_bytes(b'synthetic')
   lock=root/'lock.json';lock.write_text(json.dumps(dict(native=dict(version='synthetic-native'))))
   ticket=durable/'flight-checkpoint.json';ticket.write_text(json.dumps(dict(ownedSaveName=primary.stem,gameVersion='synthetic-native',checkpointSaveName=current.stem)))
   r=Runtime.__new__(Runtime);r.config=dict(savePaths=dict(primary=str(primary),currentCheckpoint=str(old)),durableRoots=[str(durable)],labSourceLock=str(lock))
   self.assertEqual(current.resolve(),r.native_paths()['currentCheckpoint']);self.assertEqual(str(old),r.config['savePaths']['currentCheckpoint'])
   ticket.write_text(json.dumps(dict(ownedSaveName='foreign-owned',gameVersion='synthetic-native',checkpointSaveName=current.stem)))
   with self.assertRaisesRegex(RuntimeError,'current_checkpoint_identity_changed'):r.native_paths()
 def test_first_real_move_accepts_released_drift_but_requires_terminal_proof(self):
  a=Live(None);a.runtime=type('Evidence',(),dict(config=dict(firstOperation=dict(kind='move')),put=lambda *_:None))()
  a.first_before=dict(sessionId='same',planetId=7,position=dict(x=0,y=200,z=0))
  p=dict(sessionId='same',planetId=7,isAlive=True,isOnPlanet=True,position=dict(x=2,y=200,z=0),movementState='Drift',speed=.2,nativePhysics=dict(groundContact=dict(checkSphereHit=False),currentOrderPresent=False,queuedOrderCount=0))
  a.player=lambda:p;result=dict(terminal=True,state='completed',actionKind='move',succeeded=True,actionId='original',sessionId='same',planetId=7)
  self.assertTrue(a.verify_progress({},result))
  for change in (dict(terminal=False),dict(state='failed'),dict(actionKind='build'),dict(succeeded=False),dict(sessionId='other'),dict(planetId=8)):
   with self.subTest(change=change):self.assertFalse(a.verify_progress({},dict(result,**change)))
  for field,value in [('sessionId','other'),('planetId',8),('isAlive',False),('isOnPlanet',False)]:
   original=p[field];p[field]=value
   with self.subTest(field=field):self.assertFalse(a.verify_progress({},result))
   p[field]=original
  p['nativePhysics']['currentOrderPresent']=True;self.assertFalse(a.verify_progress({},result))
  p['nativePhysics']['currentOrderPresent']=False;p['nativePhysics']['queuedOrderCount']=1;self.assertFalse(a.verify_progress({},result))
 def test_actual_global_read_does_not_receive_planet_context_and_explicit_unknowns_reject(self):
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=7)
  a.schemas={'spherewright_get_session_state':dict(properties={},required=[]),'spherewright_get_gameplay_journal':dict(properties=dict(sessionId={}),required=['sessionId'])}
  self.assertEqual({},a.read_args('spherewright_get_session_state',{}))
  self.assertEqual(dict(sessionId='same'),a.read_args('spherewright_get_gameplay_journal',{}))
  with self.assertRaises(RuntimeError):a.read_args('spherewright_get_session_state',dict(planetId=7))
 def test_captured_invalid_dump_shape_rejects_the_entire_plan_before_any_game_step(self):
  a=Factory.__new__(Factory);called=[];a.step=lambda s:called.append(s)
  with self.assertRaisesRegex(ValueError,'immutable_plan_shape_invalid:dump'):
   a.execute_plan([dict(kind='build-object',role='already-planned',itemId=2101,positions=[]),dict(kind='dump',role='captured-caller-error',entities=[])],'test')
  self.assertEqual([],called)
  validate_steps([dict(kind='dump',role='fixed',queries=[dict(name='player',tool='spherewright_get_player_state')])])
  with self.assertRaisesRegex(ValueError,'immutable_plan_shape_invalid:prove-network'):
   validate_steps([dict(kind='prove-network',role='captured-second-error',entities=['consumer'])])
 def test_actual_failed_session_and_player_shapes_prove_pause_without_invented_fields(self):
  s=dict(sessionId='same',gameTick=3,gameLoaded=True,ownedBySpherewright=True,writesAllowed=False,writeQuarantineActionId='original')
  p=dict(position=dict(x=1,y=2,z=3),coreEnergy=1600000000,nativeLocalControlEnergy=dict(blockers=['native_paused_not_execution_ready']))
  self.assertTrue(paused_failed_cut(s,s,p,p,'original'))
  self.assertFalse(paused_failed_cut(s,dict(s,gameTick=4),p,p,'original'))
  self.assertFalse(paused_failed_cut(s,s,p,dict(p,coreEnergy=1599999999),'original'))
  self.assertFalse(paused_failed_cut(s,s,p,dict(p,nativeLocalControlEnergy=dict(blockers=[])),'original'))
  self.assertFalse(paused_failed_cut(s,s,p,p,'other'))
 def test_actual_failed_landing_admission_is_distinct_from_completed_saved_landing_and_pins_original(self):
  c=dict(recoveryMode='authorize_failed_landing_last_exit',failedLandingActionId='original',sourceTick=3,additionalVoyagerGameTicks=0)
  p=dict(failedLandingRecoveryAuthorizationUsed=True,remotePrimaryRecoveryAuthorizationUsed=False,completedSavedLandingAdmissionUsed=False,
    priorActionTerminalFailureAttested=True,priorActionTerminalCompletionAttested=False,originalFailedFlightActionId='original',savedLandingAccountingAnchorGameTick=3,additionalVoyagerGameTicks=0,discardedUnstoredProgressGameTicks=None,exactEmbeddedIdentityVerified=True)
  self.assertTrue(resume_admission_echo(c,p))
  self.assertFalse(resume_admission_echo(c,dict(p,originalFailedFlightActionId='another')))
  self.assertFalse(resume_admission_echo(c,dict(p,completedSavedLandingAdmissionUsed=True)))
  self.assertFalse(resume_admission_echo(c,dict(p,additionalVoyagerGameTicks=1)))
  self.assertFalse(resume_admission_echo(c,dict(p,exactEmbeddedIdentityVerified=False)))
  self.assertFalse(resume_admission_echo(c,dict(p,discardedUnstoredProgressGameTicks=1)))
  self.assertFalse(resume_admission_echo(dict(c,recoveryMode='authorize_remote_primary_recovery'),dict(p,remotePrimaryRecoveryAuthorizationUsed=True,completedSavedLandingAdmissionUsed=True)))
 def test_captured_native_failed_landing_nullable_field_uses_its_actual_mode_contract(self):
  p=json.loads((Path(__file__).parent/'fixtures/captured-failed-landing-prepared.json').read_text())
  c=dict(recoveryMode=p['recoveryMode'],failedLandingActionId=p['originalFailedFlightActionId'],sourceTick=3,additionalVoyagerGameTicks=0)
  self.assertIsNone(p['discardedUnstoredProgressGameTicks']);self.assertTrue(resume_admission_echo(c,p))
  p['failedLandingRecoveryAuthorizationUsed']=False;self.assertFalse(resume_admission_echo(c,p))
 def test_successful_native_saved_landing_has_no_failed_action_or_failed_accounting_anchor(self):
  c=dict(recoveryMode='authorize_remote_primary_recovery')
  p=dict(remotePrimaryRecoveryAuthorizationUsed=True,discardedUnstoredProgressGameTicks=0,completedSavedLandingAdmissionUsed=False,
    originalFailedFlightActionId='',savedLandingAccountingAnchorGameTick=None,failedLandingRecoveryAuthorizationUsed=False,successfulFlightWitnessRetiredAtGameTick=10)
  self.assertTrue(resume_admission_echo(c,p));self.assertFalse(resume_admission_echo(c,dict(p,originalFailedFlightActionId='unmatched-failure')))
  self.assertFalse(resume_admission_echo(c,dict(p,savedLandingAccountingAnchorGameTick=3)))
  self.assertFalse(resume_admission_echo(c,dict(p,discardedUnstoredProgressGameTicks=1)))
  self.assertTrue(resume_admission_echo(c,dict(p,completedSavedLandingAdmissionUsed=True,originalFailedFlightActionId='original-failure',successfulFlightWitnessRetiredAtGameTick=None)))
 def test_actual_sdk_metadata_rejects_captured_wrong_tool_before_any_plan_execution(self):
  schemas=json.loads((Path(__file__).parent/'fixtures/captured-sdk-plan-schemas.json').read_text())
  with self.assertRaisesRegex(ValueError,'actual_sdk_unknown_tool'):
   validate_native_calls([dict(kind='read',role='captured-invalid',tool='spherewright_get_power_networks')],schemas)
  validate_native_calls([dict(kind='read',role='real-api',tool='spherewright_get_power_summary')],schemas)
  args=dict(targetX=1.,targetY=200.,targetZ=1.,expectedPlayerStateHash=dict(ref='p.stateHash'))
  validate_native_calls([dict(kind='operation',role='real-move',prepareTool='spherewright_prepare_move',arguments=args)],schemas)
  with self.assertRaisesRegex(ValueError,'actual_sdk_argument_shape'):
   validate_native_calls([dict(kind='operation',role='missing-required',prepareTool='spherewright_prepare_move',arguments={})],schemas)
  with self.assertRaisesRegex(ValueError,'actual_sdk_nonnullable'):
   validate_native_calls([dict(kind='operation',role='null-coordinate',prepareTool='spherewright_prepare_move',arguments=dict(args,targetX=None))],schemas)
 def test_captured_native_idle_observation_never_substitutes_body_zero_for_zero_rts_and_no_order(self):
  sample=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text());p=sample['player']
  self.assertEqual('action_failed',sample['original']['state']);self.assertFalse(sample['original']['succeeded'])
  self.assertTrue(strict_native_player_idle(p));p['nativePhysics']['walkRtsVelocity']['x']=.01;self.assertFalse(strict_native_player_idle(p))
  p['nativePhysics']['walkRtsVelocity']['x']=0;p['nativePhysics']['currentOrderPresent']=True;self.assertFalse(strict_native_player_idle(p))
  p['nativePhysics']['currentOrderPresent']=False;del p['nativePhysics']['driftManualVelocity'];self.assertFalse(strict_native_player_idle(p))
 def test_native_idle_accepts_binary32_zero_magnitude_subnormal_residue(self):
  p=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text())['player']
  for key in ('velocity','walkRtsVelocity','driftRtsVelocity','walkManualVelocity','driftManualVelocity'):
   p['nativePhysics'][key]=dict(x=3e-45,y=-3e-45,z=3e-45)
  self.assertTrue(strict_native_player_idle(p))
  p['nativePhysics']['walkManualVelocity']=dict(x=2e-23,y=2e-23,z=2e-23)
  self.assertTrue(strict_native_player_idle(p))
 def test_native_idle_rejects_nonzero_binary32_magnitude_and_invalid_vectors(self):
  for value in (3e-23,.000001,float('nan'),float('inf'),None,'0',False):
   with self.subTest(value=value):
    p=json.loads((Path(__file__).parent/'fixtures/captured-known-move-stop.json').read_text())['player']
    p['nativePhysics']['walkManualVelocity']['x']=value
    self.assertFalse(strict_native_player_idle(p))
 def test_free_belt_input_binds_actual_native_device_endpoint_and_finite_exact_material_limit(self):
  a=Factory.__new__(Factory);a.refs={'station':9};a.state=lambda:None;a.entity=lambda _:dict(endpointStateHash='native-endpoint')
  a.ctx=dict(sessionId='synthetic',planetId=101)
  a.layout=lambda x:x;calls=[];a.build=lambda role,args,limit:calls.append((args,limit))
  a.step(dict(kind='build-belt-to-device',role='input',starts=[dict(x=1,y=200,z=1)],destination='station',maximumNewBelts=4))
  self.assertEqual('native-endpoint',calls[0][0]['expectedDestinationStateHash']);self.assertEqual(9,calls[0][0]['destinationObjectId'])
  self.assertNotIn('sourceObjectId',calls[0][0]);self.assertEqual(4,calls[0][1])
  self.assertNotIn('maxNewBelts',calls[0][0])
 def test_accepted_unknown_build_holds_material_budget_without_reclassifying_it_as_actual_consumption(self):
  a=Factory.__new__(Factory);a.runtime=type('Evidence',(),dict(config=dict(materialCeilings={'2001':1}),put=lambda *_:None))()
  a.ctx=dict(sessionId='same',planetId=7);a.used={};a.prepare_build=lambda args:(dict(prepared=True,commitAllowedNow=True,commitBlockers=[],itemBudget=[dict(itemId=2001,count=1)],planToken='one'),{})
  a.commit=lambda *_:'accepted-original'
  def unknown(_):raise AcceptedActionFailure('original unknown',dict(state='outcome_unknown'))
  a.successful_original=unknown
  with self.assertRaises(AcceptedActionFailure):a.build('original',dict(buildingItemId=2001),1)
  self.assertEqual({},a.used);self.assertEqual(dict(itemId=2001,count=1),a.material_holds['accepted-original'])
  with self.assertRaisesRegex(RuntimeError,'material_ceiling_exhausted'):a.build('not-a-replay',dict(buildingItemId=2001),1)
 def test_upgrade_consumption_counts_against_ceiling_and_unknown_stays_reserved(self):
  a=Factory.__new__(Factory);records={};a.ctx=dict(sessionId='same',planetId=7);a.refs={};a.used={};a.material_holds={}
  a.runtime=type('Evidence',(),dict(config=dict(materialCeilings={'2012':1}),put=lambda _,name,value:records.update({name:value})))()
  a.schemas={'spherewright_prepare_upgrade':dict(properties=dict(sessionId={},planetId={},targetItemId={}),required=[]),
   'spherewright_commit_upgrade':dict(properties=dict(sessionId={},planetId={},planToken={},idempotencyKey={}))}
  a.call=lambda *_:dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='fresh',itemBudget=[
   dict(itemId=2012,count=1,direction='consume'),dict(itemId=2011,count=1,direction='upgrade-refund')])
  commits=[];a.commit=lambda *args:commits.append(args) or 'original-upgrade'
  a.successful_original=lambda _:dict(succeeded=True,itemDeltas=[dict(itemId=2012,delta=-1),dict(itemId=2011,delta=1)])
  step=dict(role='upgrade',prepareTool='spherewright_prepare_upgrade',arguments=dict(targetItemId=2012))
  a.native_operation_once(step);self.assertEqual({2012:1},a.used);self.assertEqual({},a.material_holds)
  self.assertEqual(1,len(commits));self.assertIn('upgrade-native-success-material-account.private.json',records)
  with self.assertRaisesRegex(RuntimeError,'upgrade_material_ceiling_exhausted'):a.native_operation_once(step)
  self.assertEqual(1,len(commits))
  a.used={};a.successful_original=lambda _:(_ for _ in ()).throw(AcceptedActionFailure('unknown',dict(state='outcome_unknown')))
  with self.assertRaises(AcceptedActionFailure):a.native_operation_once(step)
  self.assertEqual({},a.used);self.assertEqual({'original-upgrade':dict(itemId=2012,count=1)},a.material_holds)
  with self.assertRaisesRegex(RuntimeError,'upgrade_material_ceiling_exhausted'):a.native_operation_once(step)
 def test_readonly_preflight_cannot_fall_through_to_a_game_commit_or_bypass_build_material_accounting(self):
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=7);a.runtime=type('Evidence',(),dict(put=lambda *_:None))()
  a.schemas={'spherewright_prepare_build':dict(properties=dict(sessionId={},planetId={},buildingItemId={}),required=[])}
  a.call=lambda *_:dict(prepared=True,commitAllowedNow=True,commitBlockers=[])
  def forbidden(*_):raise AssertionError('a preflight must not commit')
  a.commit=forbidden;s=dict(role='native-only',prepareTool='spherewright_prepare_build',arguments=dict(buildingItemId=2001))
  self.assertTrue(a.native_operation(s,commit_requested=False)['prepared'])
  with self.assertRaisesRegex(RuntimeError,'operation_family_not_allowed'):a.native_operation(s)
 def test_native_object_candidate_keeps_its_explicit_sdk_yaw_in_the_exact_build_call(self):
  a=Factory.__new__(Factory);a.state=lambda:None;a.layout=lambda x:x;calls=[];a.build=lambda role,args,limit:calls.append(args)
  a.ctx=dict(sessionId='synthetic',planetId=101)
  a.step(dict(kind='build-object',role='oriented-device',itemId=2311,positions=[dict(x=1,y=200,z=1,preferredYaw=90.)]))
  self.assertEqual(90.,calls[0]['preferredYaw']);self.assertEqual(2311,calls[0]['buildingItemId'])
 def test_native_recovery_required_paused_landing_keeps_healthy_session_without_inventing_quarantine(self):
  s=dict(sessionId='same',gameTick=3,localPlanetId=7,gameLoaded=True,ownedBySpherewright=True,writesAllowed=True,writeQuarantineActionId=None,flightCheckpointId='native-current')
  p=dict(position=dict(x=1,y=2,z=3),coreEnergy=33120896,nativeLocalControlEnergy=dict(blockers=['native_paused_not_execution_ready']))
  t=dict(actionId='original',actionKind='interplanetary-flight',state='recovery_required',recoveryRequired=True,flightCheckpointId='native-current',voyagerFlightReadback=dict(bindingVerified=True,nativeExitObserved=True,actualPlanetId=7))
  self.assertTrue(paused_failed_cut(s,s,p,p,'original',t))
  self.assertFalse(paused_failed_cut(s,s,p,p,'original'))
  self.assertFalse(paused_failed_cut(s,dict(s,flightCheckpointId='another'),p,p,'original',t))
  self.assertFalse(paused_failed_cut(s,s,p,p,'original',dict(t,voyagerFlightReadback=dict(bindingVerified=True,nativeExitObserved=False,actualPlanetId=7))))
 def test_frozen_operation_resolves_nested_hash_references_to_json_scalars(self):
  a=Factory.__new__(Factory);a.ctx=dict(sessionId='same',planetId=7)
  a.runtime=type('Evidence',(),dict(put=lambda *_:None))()
  a.schemas={
   'spherewright_get_player_state':dict(properties=dict(sessionId={},planetId={}),required=['sessionId','planetId']),
   'spherewright_prepare_move':dict(properties={k:{} for k in ('sessionId','planetId','targetX','targetY','targetZ','expectedPlayerStateHash')},required=[]),
   'spherewright_commit_move':dict(properties={k:{} for k in ('sessionId','planetId','planToken','idempotencyKey')},required=[])}
  observed=[]
  def call(tool,args):
   observed.append((tool,args));json.dumps(args)
   return dict(stateHash='fresh') if tool=='spherewright_get_player_state' else dict(prepared=True,commitAllowedNow=True,commitBlockers=[],planToken='one')
  a.call=call;a.commit=lambda *_:'original';a.successful_original=lambda _:dict(succeeded=True)
  s=freeze(dict(role='move',prepareTool='spherewright_prepare_move',reads=[dict(name='p',tool='spherewright_get_player_state',arguments={})],arguments=dict(targetX=1,targetY=2,targetZ=3,expectedPlayerStateHash=dict(ref='p.stateHash'))))
  a.native_operation(s);self.assertEqual('fresh',observed[-1][1]['expectedPlayerStateHash'])
 def test_known_failed_move_keeps_healthy_released_writer_but_unknown_cannot_do_so(self):
  a=Factory.__new__(Factory);a.active=None;a.ctx=dict(sessionId='same')
  a.call=lambda *_:dict(gameLoaded=True,ownedBySpherewright=True,writesAllowed=True,sessionId='same')
  a.player=lambda:dict(isAlive=True,isOnPlanet=True,movementState='Drift',speed=1,
   nativePhysics=dict(currentOrderPresent=False,queuedOrderCount=0))
  result=dict(actionId='original',actionKind='move',state='action_failed',terminal=True)
  self.assertTrue(a.can_await_after_known_move(AcceptedActionFailure('known',result)))
  result['state']='outcome_unknown';self.assertFalse(a.can_await_after_known_move(AcceptedActionFailure('unknown',result)))
  result['state']='action_failed';a.player=lambda:dict(isAlive=True,isOnPlanet=True,
   nativePhysics=dict(currentOrderPresent=True,queuedOrderCount=0))
  self.assertFalse(a.can_await_after_known_move(AcceptedActionFailure('order active',result)))
  a.player=lambda:dict(isAlive=True,isOnPlanet=True,nativePhysics={})
  self.assertFalse(a.can_await_after_known_move(AcceptedActionFailure('order unknown',result)))
 def test_actual_detached_runpy_entry_resolves_shared_modules_outside_its_directory(self):
  script=Path(__file__).resolve().parent/'live/run.py'
  with tempfile.TemporaryDirectory() as folder:
   probe=subprocess.run([sys.executable,'-c','import runpy,sys;runpy.run_path(sys.argv[1],run_name="import_only_probe")',str(script)],
     cwd=folder,capture_output=True,text=True,timeout=10)
   self.assertEqual(0,probe.returncode,probe.stderr)
 def test_real_pole_shape_null_is_not_a_disconnected_consumer(self):
  # Exact public DTO branch captured from a real paid pole; identifiers and
  # position omitted. Membership itself still needs the public power graph.
  pole=dict(componentKind='power-node',powerNetworkId=None,recipeId=0)
  miner=dict(componentKind='miner',powerNetworkId=2)
  self.assertTrue(powered_consumers_share_network([pole,miner],2))
  self.assertFalse(powered_consumers_share_network([pole],2))
  self.assertFalse(powered_consumers_share_network([pole,dict(componentKind='miner',powerNetworkId=None)],2))
 def test_private_config_cannot_mutate_a_running_stage(self):
  x=freeze(dict(stages=[dict(item=1)]))
  with self.assertRaises(TypeError):x['stages'][0]['item']=2
 def test_unaccepted_prepare_and_local_postcheck_do_not_trigger_preservation(self):
  a=Live(None)
  self.assertFalse(a.failure_requires_preservation(ToolRefused('spherewright_prepare_build',dict(code='BUILD_LOCATION_INVALID'))))
  self.assertFalse(a.failure_requires_preservation(ValueError('local DTO mismatch')))
 def test_unknown_result_retains_original_action_and_never_submits_cleanup(self):
  a=Live(None);a.active='original';a.c=type('Client',(),dict(deadline=float('inf')))()
  a.runtime=type('Evidence',(),dict(put=lambda *_:None))()
  a.call=lambda *args:dict(terminal=True,state='outcome_unknown',succeeded=False)
  a.wait_original('original');self.assertEqual('original',a.active)
 def test_bounded_slow_poll_keeps_same_real_native_waiting_to_terminal_handle(self):
  from unittest.mock import patch
  a=Live(None);a.active='original';a.c=type('Client',(),dict(deadline=float('inf')))()
  a.runtime=type('Evidence',(),dict(config=dict(actionPollSeconds=2),put=lambda *_:None))()
  # Actual Native handcraft DTO transitions; no all-true admission substitute.
  results=iter([dict(actionId='original',actionKind='handcraft',state='waiting_for_game',terminal=False,succeeded=False),
                dict(actionId='original',actionKind='handcraft',state='completed',terminal=True,succeeded=True)])
  calls=[]
  def call(tool,args):calls.append((tool,args));return next(results)
  a.call=call
  with patch('driver.time.sleep') as sleep:
   result=a.wait_original('original');sleep.assert_called_once_with(2)
  self.assertTrue(result['succeeded']);self.assertIsNone(a.active)
  self.assertEqual([('spherewright_get_action_result',dict(actionId='original'))]*2,calls)
 def test_nonfinite_or_unbounded_poll_interval_refuses_before_rpc(self):
  for interval in (True,0,-1,float('nan'),float('inf'),31,'2'):
   a=Live(None);a.runtime=type('Evidence',(),dict(config=dict(actionPollSeconds=interval)))()
   a.call=lambda *_:self.fail('invalid poll policy must not dispatch')
   with self.assertRaisesRegex(RuntimeError,'bounded_original_action_poll_interval_required'):a.wait_original('original')

if __name__=='__main__':unittest.main()
