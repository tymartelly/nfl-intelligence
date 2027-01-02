
import argparse, math, hashlib, json, os, socket, time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from top_picks.projection_store import revision,snapshot,publish,key,candidate_path,promote_candidate
ROUTES={'QB':('passing_yards','passing_attempts','rushing_yards'),'RB':('rushing_yards','rushing_attempts','receptions'),'WR':('receiving_yards','receptions'),'TE':('receiving_yards','receptions')}
TARGETS=('pts','ast','reb','pra','fg3m','stl','blk','dd','td')
def record(sport,game,player,target,value,name,team,position,start,matchup):
    if value is None or not math.isfinite(float(value)): return None
    return dict(sport=sport,game_id=str(game),player_id=str(player),target=target,projection=float(value),player_name=str(name),team=str(team),position=str(position),start=pd.Timestamp(start).isoformat(),matchup=str(matchup),captured_at=datetime.now(timezone.utc).isoformat())

# NFL PUBLICATION PERFORMANCE CACHE

def enable_nfl_performance_cache():
    import contextual_model_inference as inference
    import contextual_extra_sources as extra
    from functools import wraps
    from collections import OrderedDict
    from copy import deepcopy
    import pandas as pd
    import hashlib
    import pickle
    import atexit

    originals = []
    statistics = {}

    def install(module, name, limit):
        original = getattr(module, name, None)

        if not callable(original):
            return

        cache = OrderedDict()
        stats = {"hits": 0, "misses": 0}
        statistics[name] = stats

        def encode(value):
            if isinstance(value, pd.DataFrame):
                return (
                    "dataframe",
                    hashlib.sha256(
                        pickle.dumps(value, protocol=5)
                    ).hexdigest()
                )

            if isinstance(value, dict):
                return tuple(
                    (str(k), encode(v))
                    for k, v in sorted(
                        value.items(),
                        key=lambda item: str(item[0])
                    )
                )

            if isinstance(value, (tuple, list)):
                return tuple(encode(v) for v in value)

            return pickle.dumps(value, protocol=5)

        @wraps(original)
        def cached(*args, **kwargs):
            key = hashlib.sha256(
                pickle.dumps(
                    (encode(args), encode(kwargs)),
                    protocol=5
                )
            ).hexdigest()

            if key in cache:
                stats["hits"] += 1
                cache.move_to_end(key)
                return deepcopy(cache[key])

            stats["misses"] += 1

            result = original(*args, **kwargs)

            cache[key] = deepcopy(result)

            if len(cache) > limit:
                cache.popitem(last=False)

            return result

        originals.append((module, name, original))
        setattr(module, name, cached)

        print("CACHE ENABLED:", name, flush=True)

    install(
        inference,
        "build_contextual_research_features",
        128
    )

    install(
        inference,
        "build_pregame_features",
        128
    )

    install(
        extra,
        "normalize_depth",
        4
    )

    def report():
        print("=== NFL CACHE PERFORMANCE ===")

        for name, stats in statistics.items():
            print(name, stats)

        for module, name, original in originals:
            setattr(module, name, original)

    atexit.register(report)


def _previous_nfl():
    # Resume from an unfinished candidate when present, otherwise reuse the served snapshot.
    for path in (candidate_path('NFL'), Path('data/top_picks/shared/nfl.json')):
        if path.exists(): return json.loads(path.read_text(encoding='utf-8-sig'))
    return None

def nfl():
    from player_dashboard_games import load_dashboard_games
    from player_dashboard_players import load_dashboard_players
    from player_dashboard_outputs import _contextual_estimate
    from top_picks.nfl_fingerprints import game_fingerprints, revision_from_fingerprints
    enable_nfl_performance_cache()
    games=load_dashboard_games(2026,'Upcoming Matchups')
    fingerprints=game_fingerprints(games)
    source_revision=revision_from_fingerprints(fingerprints)
    # Only games whose fingerprint was recorded after computation are reusable.
    previous=_previous_nfl() or {}
    previous_fingerprints=previous.get('counts',{}).get('game_fingerprints',{})
    reusable={gid for gid,fp in fingerprints.items() if previous_fingerprints.get(gid)==fp}
    values,records={},[]
    done={}
    counts={'attempted':0,'unavailable':0,'games_reused':len(reusable),'games_recomputed':0,'game_fingerprints':done}
    if reusable:
        prefixes=tuple(gid+'|' for gid in reusable)
        values.update({k:v for k,v in previous['values'].items() if k.startswith(prefixes)})
        records.extend(r for r in previous['records'] if str(r['game_id']) in reusable)
        done.update({gid:fingerprints[gid] for gid in reusable})
    for g in games.to_dict('records'):
        if str(g['game_id']) in reusable: continue
        print('NFL game:',g['game_id'],flush=True)
        for pos,targets in ROUTES.items():
            players=load_dashboard_players(2026,g,pos,'Upcoming Matchups')
            for p in players.to_dict('records'):
                if not p.get('selectable',False): continue
                for target in targets:
                    counts['attempted']+=1
                    result,reason=_contextual_estimate(pos,target,g,p)
                    value=result['estimate'] if result is not None else None
                    values[key(g['game_id'],p['player_id'],target)]={'projection':float(value) if value is not None and math.isfinite(float(value)) else None,'reason':reason}
                    r=record('NFL',g['game_id'],p['player_id'],target,value,p['player_display_name'],p['team_normalized'],pos,g['kickoff_utc'],g['matchup_label'])
                    if r: records.append(r)
                    else: counts['unavailable']+=1
                    if counts['attempted']%25==0: print('NFL attempts:',counts['attempted'],'published candidates:',len(records),flush=True)
        done[str(g['game_id'])]=fingerprints[str(g['game_id'])]
        counts['games_recomputed']+=1
        # NFL incremental publication
        publish(
            'NFL', source_revision,
            values, records, counts,
            complete=False, candidate=True
        )
        print(
            'NFL saved:', len(records),
            'projections', flush=True
        )
    counts.update(expected_games=len(games), games_completed=len(done))
    return values,records,counts
    from nba.unified_dashboard import get_schedule,load_preview,fingerprint
    from nba.research_dashboard import team_directory
    from nba.automation.depth_chart_positions import apply_positions
    from nba.automation.availability import get_availability
    from top_picks.nba_shared_calculation import calculate_all
    games,snap=get_schedule(); report,players,probabilities,features=load_preview()
    assert snap['database_sha256'].lower()==report['database_sha256'].lower()
    path=Path(report['directory'])/'projections.csv'
    assert fingerprint(path)==report['file_sha256']['projections']
    points=pd.read_csv(path,dtype={'game_id':str})
    now=pd.Timestamp.now(tz='UTC'); today=now.tz_convert('America/New_York').date()
    games=games[games['status'].eq(1)&games['tipoff'].gt(now)&pd.to_datetime(games['game_date']).dt.date.isin([today,today+pd.Timedelta(days=1)])]
    teams=team_directory().set_index('team_id')['abbreviation']
    values,records={},[]; counts={'attempted':0,'out':0,'fallback':0}
    for g in games.to_dict('records'):
        game=g['game_id']; print('NBA game:',game,flush=True)
        available=players[players['game_id'].eq(game)&players['scheduled_tipoff_utc'].gt(now)].copy()
        available['display_position']=available['estimated_position'].fillna('UNRESOLVED').astype(str)
        available=available.merge(probabilities[['game_id','player_id']].drop_duplicates(),on=['game_id','player_id'],how='inner',validate='one_to_one')
        if available.empty: continue
        available['team_name']=available['team_id'].map(teams)
        available=apply_positions(available,snap['database_sha256'])
        available=available.loc[~(available['_team_conflict']|available['_identity_unverified'])]
        for p in available.to_dict('records'):
            player=int(p['player_id'])
            try: status=get_availability(game,player,p['team_id'])
            except Exception: status='UNKNOWN'
            if status=='OUT': counts['out']+=1; continue
            lines=probabilities[probabilities['game_id'].eq(game)&probabilities['player_id'].eq(player)]
            f=features[features['game_id'].eq(game)&features['player_id'].eq(player)]
            minutes=f.iloc[0].get('projected_minutes_baseline',float('nan')) if len(f) else float('nan')
            result=calculate_all(game,player,lines,minutes,points,TARGETS)
            values[key(game,player)]=result; counts['attempted']+=1
            if result['method']!='Provisional calibrated': counts['fallback']+=1
            for target,value in result['predictions'].items():
                if target in ('dd','td'): continue
                r=record('NBA',game,player,target,value,p['player_name'],p['team_name'],p['display_position'],g['tipoff'],f"{g['away_team']} @ {g['home_team']}")
                if r: records.append(r)
    return values,records,counts

def _content_digest(values,records):
    stable=[{k:v for k,v in r.items() if k!='captured_at'} for r in records]
    return hashlib.sha256(json.dumps([values,stable],sort_keys=True,default=str).encode()).hexdigest()

def _unchanged(sport,rev,values,records):
    path=Path('data/top_picks/shared')/(sport.lower()+'.json')
    if not path.exists(): return False
    old=json.loads(path.read_text(encoding='utf-8-sig'))
    return old.get('revision')==rev and old.get('complete') is True and _content_digest(old['values'],old['records'])==_content_digest(values,records)

def _validate_complete(sport,values,records,counts):
    if len({(r['game_id'],r['player_id'],r['target']) for r in records})!=len(records): raise RuntimeError('Duplicate projection keys')
    if sport=='NFL':
        if counts['games_completed']!=counts['expected_games'] or counts['expected_games']==0: raise RuntimeError('Incomplete NFL candidate; served snapshot kept')
        if not records: raise RuntimeError('NFL candidate has no projections; served snapshot kept')

def _pid_alive(pid):
    # os.kill(pid, 0) would terminate the process on Windows, so query it instead.
    if os.name == 'nt':
        import ctypes
        STILL_ACTIVE, PROCESS_QUERY_LIMITED_INFORMATION = 259, 0x1000
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(kernel32.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == STILL_ACTIVE
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True

def _recover_stale_lock(lock):
    # A lock is reclaimed only when its owner is verifiably gone on this host.
    try: owner=json.loads(lock.read_text(encoding='utf-8'))
    except (OSError, ValueError): return False
    if owner.get('host')!=socket.gethostname(): return False
    if _pid_alive(int(owner.get('pid',-1))): return False
    lock.unlink(missing_ok=True)
    return True

@contextmanager
def _publish_lock(sport):
    # Exclusive lock so concurrent publishers cannot interleave candidate writes or promotion.
    lock=Path('data/top_picks/shared')/(sport.lower()+'.publish.lock')
    lock.parent.mkdir(parents=True,exist_ok=True)
    try: fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        if not _recover_stale_lock(lock): raise SystemExit(f'{sport} publication already running (lock {lock}); served snapshot unchanged')
        fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    os.write(fd,json.dumps({'pid':os.getpid(),'host':socket.gethostname()}).encode()); os.close(fd)
    try: yield
    finally: lock.unlink(missing_ok=True)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('sport',choices=['NFL','NBA']);parser.add_argument('--force',action='store_true');args=parser.parse_args()
    sport=args.sport
    with _publish_lock(sport):
        rev=revision(sport)
        if not args.force and snapshot(sport) is not None:
            print(sport,'shared snapshot already current');return
        values,records,counts=(nfl if sport=='NFL' else nba)()
        _validate_complete(sport,values,records,counts)
        if _unchanged(sport,rev,values,records):
            print(sport,'projection content unchanged; snapshot not rewritten',flush=True)
            if candidate_path(sport).exists(): candidate_path(sport).unlink()
            return
        publish(sport,rev,values,records,counts,complete=True,candidate=True)
        promote_candidate(sport)
        print(sport,'PUBLISHED',len(records),'numeric projections',counts,flush=True)
if __name__=='__main__': main()

