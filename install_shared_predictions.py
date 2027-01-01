from pathlib import Path
import ast, shutil, datetime, sys, subprocess

ROOT=Path.cwd()
BACKUP=ROOT/'data/top_picks/install_backups'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')
changes={}
def read(p): return Path(p).read_text(encoding='utf-8-sig')
def replace_once(s,a,b):
    if s.count(a)!=1: raise RuntimeError('Expected exactly one marker: '+a[:100])
    return s.replace(a,b,1)

store=r'''
import json, os, tempfile, hashlib, math
from pathlib import Path
from datetime import datetime, timezone
from functools import lru_cache
import pandas as pd
ROOT=Path('data/top_picks/shared')
ROOT.mkdir(parents=True,exist_ok=True)
def revision(sport):
    if sport=='NFL':
        from database import CURRENT_DB_PATH
        p=Path(CURRENT_DB_PATH)
        st=p.stat()
        return f'{st.st_size}:{st.st_mtime_ns}'
    paths=[Path('data/nba/reports')/n for n in ('nba13_working_database.json','nba13_preview_latest.json')]
    return hashlib.sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()
def path_for(sport): return ROOT/(sport.lower()+'.json')
def clean(v):
    if isinstance(v,dict): return {str(k):clean(x) for k,x in v.items()}
    if isinstance(v,(list,tuple)): return [clean(x) for x in v]
    if hasattr(v,'item'):
        try: return clean(v.item())
        except Exception: pass
    if isinstance(v,float) and not math.isfinite(v): return None
    return v
@lru_cache(maxsize=4)
def _read(path,stamp):
    return json.loads(Path(path).read_text(encoding='utf-8'))
def snapshot(sport):
    p=path_for(sport)
    if not p.exists(): return None
    data=_read(str(p),p.stat().st_mtime_ns)
    if data['revision']!=revision(sport): return None
    return data
def key(game,player,target=''): return '|'.join(map(str,(game,player,target)))
def lookup(sport,game,player,target=''):
    data=snapshot(sport)
    return None if data is None else data['values'].get(key(game,player,target))
def publish(sport,rev,values,records,counts):
    if revision(sport)!=rev: raise RuntimeError('Source changed during publication; retry.')
    data=clean(dict(sport=sport,revision=rev,published_at=datetime.now(timezone.utc).isoformat(),values=values,records=records,counts=counts))
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=ROOT,delete=False) as f:
        json.dump(data,f,allow_nan=False,default=str); name=f.name
    os.replace(name,path_for(sport))
    _read.cache_clear()
def load_existing_projections():
    rows=[]
    for sport in ('NFL','NBA'):
        data=snapshot(sport)
        if data: rows.extend(data['records'])
    return rows
# Legacy captures deliberately disabled; authoritative snapshots are atomic.
def save_projection(*args,**kwargs): pass
'''
changes['top_picks/projection_store.py']=store
nfl=read('player_dashboard_outputs.py')
start=nfl.index('    result, reason = _contextual_estimate(',nfl.index('def render_statistical_overview('))
end=nfl.index('    average, observations = _season_average(',start)
nfl=nfl[:start]+'''    from top_picks.projection_store import lookup
    import pandas as pd
    if int(game["season"]) == 2026 and pd.Timestamp(game["kickoff_utc"]) > pd.Timestamp.now(tz="UTC"):
        saved = lookup("NFL", game["game_id"], player["player_id"], target)
        prediction = saved.get("projection") if saved else None
        result = saved if prediction is not None else None
        if saved is None:
            st.caption("Shared projection not yet published for current inputs.")
    else:
        result, reason = _contextual_estimate(position, target, game, player)
        prediction = result["estimate"] if result is not None else None

'''+nfl[end:]
changes['player_dashboard_outputs.py']=nfl
nba=read('nba/unified_dashboard.py')
a=nba.index('        method = "Provisional calibrated"',nba.index('def render_unified_predictions'))
b=nba.index('        for target in targets:\n\n            averages[target]',a)
block=nba[a:b]
# Extract exact existing calculation; reuse preloaded point data to avoid reading CSV for every player.
import textwrap
body=textwrap.dedent(block)
pa=body.index('    projection_path = ('); pb=body.index('    point_rows = point_data[',pa)
body=body[:pa]+body[pb:]
body=body.replace('    st.warning(\n        f"Calibration adapter unavailable: {exc}. "\n        "Displaying original archived projections."\n    )','    warning = str(exc)')
helper='''import numpy as np
from nba.prediction_dashboard import COMPONENTS
from nba.calibration.dashboard_adapter import calculate_projection

def calculate_all(game, player, lines, minutes, point_data, targets):
    predictions, hit_probabilities, hit_thresholds = {}, {}, {}
    warning = None
'''+textwrap.indent(body,'    ')+'''    return dict(predictions=predictions, hit_probabilities=hit_probabilities, hit_thresholds=hit_thresholds, method=method, warning=warning)
'''
changes['top_picks/nba_shared_calculation.py']=helper
nba=nba[:a]+'''        from top_picks.projection_store import lookup
        saved = lookup("NBA", game, player)
        if saved is None:
            st.info("Shared projection not yet published for current inputs.")
            return
        predictions = {k: (np.nan if v is None else v) for k,v in saved["predictions"].items()}
        hit_probabilities = saved["hit_probabilities"]
        hit_thresholds = saved["hit_thresholds"]
        method = saved["method"]
        if saved.get("warning"):
            st.warning("Calibration adapter unavailable: " + saved["warning"])

'''+nba[b:]
a=nba.index('    if upcoming and not completed:\n        try:\n            from top_picks.projection_store import save_projection')
b=nba.index('    headshot_url = (',a)
nba=nba[:a]+nba[b:]
changes['nba/unified_dashboard.py']=nba
reader=read('top_picks/snapshot_reader.py')
import re
reader,n=re.subn(r'            if (?:not 0 <= \(now - captured\)\.total_seconds\(\) <= 3600|captured > now):\n                continue','            if captured > now:\n                continue',reader)
assert n==1,'Reader expiration marker not found'
reader=reader.replace('No displayed projections captured yet.','No current shared projections published yet.')
changes['top_picks/snapshot_reader.py']=reader
publisher=r'''
import argparse, math
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from top_picks.projection_store import revision,snapshot,publish,key
ROUTES={'QB':('passing_yards','passing_attempts','rushing_yards'),'RB':('rushing_yards','rushing_attempts','receptions'),'WR':('receiving_yards','receptions'),'TE':('receiving_yards','receptions')}
TARGETS=('pts','ast','reb','pra','fg3m','stl','blk','dd','td')
def record(sport,game,player,target,value,name,team,position,start,matchup):
    if value is None or not math.isfinite(float(value)): return None
    return dict(sport=sport,game_id=str(game),player_id=str(player),target=target,projection=float(value),player_name=str(name),team=str(team),position=str(position),start=pd.Timestamp(start).isoformat(),matchup=str(matchup),captured_at=datetime.now(timezone.utc).isoformat())
def nfl():
    from player_dashboard_games import load_dashboard_games
    from player_dashboard_players import load_dashboard_players
    from player_dashboard_outputs import _contextual_estimate
    values,records={},[]
    counts={'attempted':0,'unavailable':0}
    games=load_dashboard_games(2026,'Upcoming Matchups')
    for g in games.to_dict('records'):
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
    return values,records,counts

def nba():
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

def main():
    parser=argparse.ArgumentParser();parser.add_argument('sport',choices=['NFL','NBA']);parser.add_argument('--force',action='store_true');args=parser.parse_args()
    sport=args.sport; rev=revision(sport)
    if not args.force and snapshot(sport) is not None:
        print(sport,'shared snapshot already current');return
    values,records,counts=(nfl if sport=='NFL' else nba)()
    if len({(r['game_id'],r['player_id'],r['target']) for r in records})!=len(records): raise RuntimeError('Duplicate projection keys')
    publish(sport,rev,values,records,counts)
    print(sport,'PUBLISHED',len(records),'numeric projections',counts,flush=True)
if __name__=='__main__': main()
'''
changes['top_picks/publish_shared.py']=publisher
p='nfl_automation/run_sync.ps1'; s=read(p); changes[p]=replace_once(s,'    Invoke-StatisticalRefresh\n','''    Invoke-StatisticalRefresh
    if (-not $VerificationOnly) {
        Invoke-PythonChecked -Arguments @("-m", "top_picks.publish_shared", "NFL")
    }
''')
p='nba/automation/run_daily_sync.ps1';s=read(p);changes[p]=replace_once(s,'    Write-Host "PASS: Daily synchronization complete."','''    & $Python -m top_picks.publish_shared NBA -\u002dforce
    if ($LASTEXITCODE -ne 0) { throw "Shared NBA publication failed." }
    Write-Host "PASS: Daily synchronization complete."''')
for p,s in changes.items():
    if p.endswith('.py'): ast.parse(s,filename=p)
for p in changes:
    path=Path(p)
    if path.exists():
        dest=BACKUP/p;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,dest)
written=[]
try:
    for p,s in changes.items():
        path=Path(p);path.parent.mkdir(parents=True,exist_ok=True);path.write_text(s,encoding='utf-8');written.append(p)
except Exception:
    for p in written:
        if (BACKUP/p).exists(): shutil.copy2(BACKUP/p,p)
        else: Path(p).unlink(missing_ok=True)
    raise
print('INSTALLATION: PASS (syntax only)')
print('Backups:',BACKUP)
print('Run NBA and NFL publishers before reopening website.')
